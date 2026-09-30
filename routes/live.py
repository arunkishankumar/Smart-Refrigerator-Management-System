from flask import (
    Blueprint,
    render_template,
    Response,
    session,
    redirect,
    url_for,
    jsonify
)
import time

from ai.camera import generate_frames
from services.inventory_service import add_item_to_inventory


live_bp = Blueprint("live", __name__)

latest_items = []


# =========================================================
# PRODUCT CONFIGURATION
# =========================================================

PRODUCT_MAP = {
    "apple": 201,
    "orange": 202,
    "banana": 705
}

SHELF_MAP = {
    "apple": 5,
    "orange": 4,
    "banana": 4
}


# =========================================================
# TRACKING CONFIGURATION
# =========================================================

STABLE_TIME = 1.0

# Object has to be absent for this time
# before we consider it removed.
LOST_TIME = 3.0

IOU_THRESHOLD = 0.10

CENTER_DISTANCE_THRESHOLD = 180


# =========================================================
# GLOBAL TRACKING STATE
# =========================================================

live_tracks = []

next_track_id = 1


# =========================================================
# INVENTORY SESSION STATE
#
# IMPORTANT:
# Once a product is added, it remains "active"
# until that product disappears from the camera.
#
# This is an additional duplicate-protection layer.
# =========================================================

active_inventory_objects = set()


# =========================================================
# IOU
# =========================================================

def calculate_iou(box1, box2):

    x1, y1, w1, h1 = box1
    x2, y2, w2, h2 = box2

    left = max(x1, x2)
    top = max(y1, y2)

    right = min(
        x1 + w1,
        x2 + w2
    )

    bottom = min(
        y1 + h1,
        y2 + h2
    )

    intersection_width = max(
        0,
        right - left
    )

    intersection_height = max(
        0,
        bottom - top
    )

    intersection = (
        intersection_width *
        intersection_height
    )

    area1 = w1 * h1
    area2 = w2 * h2

    union = (
        area1 +
        area2 -
        intersection
    )

    if union <= 0:
        return 0

    return intersection / union


# =========================================================
# CENTER DISTANCE
# =========================================================

def calculate_center_distance(box1, box2):

    x1, y1, w1, h1 = box1
    x2, y2, w2, h2 = box2

    center1_x = x1 + (w1 / 2)
    center1_y = y1 + (h1 / 2)

    center2_x = x2 + (w2 / 2)
    center2_y = y2 + (h2 / 2)

    dx = center1_x - center2_x
    dy = center1_y - center2_y

    return (dx * dx + dy * dy) ** 0.5


# =========================================================
# RESET TRACKING
# =========================================================

def reset_tracking():

    global live_tracks
    global next_track_id
    global active_inventory_objects

    live_tracks = []

    next_track_id = 1

    active_inventory_objects = set()

    print("LIVE TRACKING RESET")


# =========================================================
# UPDATE ITEMS
# =========================================================

def update_items(items, userid):

    global latest_items
    global live_tracks
    global next_track_id
    global active_inventory_objects

    latest_items = items

    if not userid:
        return

    current_time = time.time()


    # =====================================================
    # Only valid fruit detections
    # =====================================================

    detections = []

    for item in items:

        name = item.get("name")
        box = item.get("box")

        if name in PRODUCT_MAP and box:

            detections.append({
                "name": name,
                "box": box
            })


    # =====================================================
    # MATCH DETECTIONS WITH EXISTING TRACKS
    # =====================================================

    matched_track_ids = set()
    matched_detection_indexes = set()


    for detection_index, detection in enumerate(detections):

        name = detection["name"]
        box = detection["box"]

        best_track = None
        best_score = float("inf")


        for track in live_tracks:

            if track["id"] in matched_track_ids:
                continue

            if track["name"] != name:
                continue


            iou = calculate_iou(
                track["box"],
                box
            )

            distance = calculate_center_distance(
                track["box"],
                box
            )


            # Same object if either:
            # - bounding boxes overlap
            # - centers are reasonably close

            if (
                iou >= IOU_THRESHOLD
                or
                distance <= CENTER_DISTANCE_THRESHOLD
            ):

                score = distance - (
                    iou * 100
                )

                if score < best_score:

                    best_score = score
                    best_track = track


        # =================================================
        # EXISTING TRACK FOUND
        # =================================================

        if best_track:

            best_track["box"] = box

            best_track["last_seen"] = current_time

            matched_track_ids.add(
                best_track["id"]
            )

            matched_detection_indexes.add(
                detection_index
            )


    # =====================================================
    # CREATE NEW TRACKS
    # =====================================================

    for detection_index, detection in enumerate(detections):

        if detection_index in matched_detection_indexes:
            continue

        name = detection["name"]
        box = detection["box"]


        new_track = {

            "id": next_track_id,

            "name": name,

            "box": box,

            "first_seen": current_time,

            "last_seen": current_time,

            "inventory_added": False
        }


        live_tracks.append(
            new_track
        )


        print(
            "NEW TRACK:",
            new_track["id"],
            "|",
            name
        )


        next_track_id += 1


    # =====================================================
    # ADD STABLE OBJECT TO INVENTORY
    # =====================================================

    for track in live_tracks:

        name = track["name"]


        # -------------------------------------------------
        # CRITICAL DUPLICATE PROTECTION
        #
        # If this product is already active in the camera,
        # NEVER add another quantity.
        # -------------------------------------------------

        if name in active_inventory_objects:

            track["inventory_added"] = True

            continue


        # Already added by this track

        if track["inventory_added"]:
            continue


        stable_for = (
            current_time -
            track["first_seen"]
        )


        if stable_for < STABLE_TIME:
            continue


        product_id = PRODUCT_MAP[name]

        shelf_id = SHELF_MAP[name]


        # -------------------------------------------------
        # DATABASE UPDATE
        # -------------------------------------------------

        status = add_item_to_inventory(

            userid,

            product_id,

            shelf_id,

            1

        )


        print(
            "LIVE INVENTORY:",
            name,
            "| ProductID=",
            product_id,
            "| Quantity=1",
            "| Status=",
            status
        )


        # -------------------------------------------------
        # SUCCESS
        # -------------------------------------------------

        if status == 0:

            track["inventory_added"] = True

            active_inventory_objects.add(
                name
            )


        else:

            print(
                "LIVE INVENTORY UPDATE FAILED:",
                name,
                "| Status=",
                status
            )


    # =====================================================
    # REMOVE LOST TRACKS
    # =====================================================

    remaining_tracks = []

    currently_visible_products = set()


    for track in live_tracks:

        time_since_seen = (
            current_time -
            track["last_seen"]
        )


        if time_since_seen <= LOST_TIME:

            remaining_tracks.append(
                track
            )

            currently_visible_products.add(
                track["name"]
            )

        else:

            print(
                "OBJECT REMOVED:",
                track["name"],
                "| Track=",
                track["id"]
            )


    live_tracks = remaining_tracks


    # =====================================================
    # RELEASE DUPLICATE LOCK
    #
    # Once a product is completely gone from camera,
    # it can be added again when it appears later.
    # =====================================================

    products_to_release = (
        active_inventory_objects -
        currently_visible_products
    )


    for product in products_to_release:

        print(
            "READY FOR NEW DETECTION:",
            product
        )

        active_inventory_objects.remove(
            product
        )


# =========================================================
# LIVE DETECTION PAGE
# =========================================================

@live_bp.route("/live_detect")
def live_detect():

    if "currentuser" not in session:

        return redirect(
            url_for("auth.login")
        )


    reset_tracking()


    return render_template(
        "live_detect.html"
    )


# =========================================================
# VIDEO FEED
# =========================================================

@live_bp.route("/video_feed")
def video_feed():

    if "currentuser" not in session:

        return redirect(
            url_for("auth.login")
        )


    userid = session.get(
        "currentuser"
    )


    def callback(items):

        update_items(
            items,
            userid
        )


    return Response(

        generate_frames(callback),

        mimetype=(
            "multipart/x-mixed-replace; "
            "boundary=frame"
        )

    )


# =========================================================
# LIVE ITEMS API
# =========================================================

@live_bp.route("/api/live-items")
def live_items():

    if "currentuser" not in session:

        return jsonify({
            "items": []
        })


    return jsonify({
        "items": latest_items
    })