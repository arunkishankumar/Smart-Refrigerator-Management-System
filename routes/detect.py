from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for
)

import os
import cv2
import time

from collections import Counter

from config import Config
from models.detect_v3 import detect_items
from services.inventory_service import add_item_to_inventory


# =====================================================
# Blueprint
# =====================================================

detect_bp = Blueprint(
    "detect",
    __name__
)


# =====================================================
# Latest Detection Cache
# =====================================================

latest_items = []


# =====================================================
# Product Mapping
# =====================================================

PRODUCT_MAP = {

    "Apple": 201,

    "Orange": 202,

    "Banana": 203

}


# =====================================================
# Detect Image
# =====================================================

@detect_bp.route("/detect", methods=["GET", "POST"])
def detect():

    currentuser = session.get("currentuser")

    if not currentuser:

        return redirect(
            url_for("auth.login")
        )

    message = ""

    detections = []

    result_image = None

    total_objects = 0

    average_confidence = 0

    processing_time = 0


    if request.method == "POST":

        file = request.files.get("image")

        if file is None or file.filename == "":

            message = "Please select an image."

        else:

            os.makedirs(
                Config.UPLOAD_FOLDER,
                exist_ok=True
            )

            filepath = os.path.join(
                Config.UPLOAD_FOLDER,
                file.filename
            )

            file.save(filepath)

            frame = cv2.imread(filepath)

            if frame is None:

                message = "Unable to read uploaded image."

            else:

                # =====================================
                # YOLO Detection
                # =====================================

                start = time.time()

                detections = detect_items(frame)

                end = time.time()

                processing_time = round(
                    end - start,
                    3
                )

                total_objects = len(detections)

                if total_objects > 0:

                    average_confidence = round(

                        sum(
                            item["confidence"]
                            for item in detections
                        ) / total_objects,

                        2

                    )

                latest_items.clear()

                latest_items.extend(detections)

                # =====================================
                # Count Objects
                # =====================================

                counter = Counter()

                for item in detections:

                    counter[item["name"]] += 1
                                    # =====================================
                # Update Inventory
                # =====================================

                for item_name, qty in counter.items():

                    if item_name not in PRODUCT_MAP:
                        continue

                    productid = PRODUCT_MAP[item_name]

                    status = add_item_to_inventory(

                        currentuser,

                        productid,

                        1,

                        qty

                    )

                    print(

                        f"{item_name} | "

                        f"ProductID={productid} | "

                        f"Quantity={qty} | "

                        f"Status={status}"

                    )


                # =====================================
                # Draw Bounding Boxes
                # =====================================

                for item in detections:

                    x, y, w, h = item["box"]

                    confidence = item["confidence"]

                    label = (

                        f'{item["name"]} '

                        f'{confidence * 100:.1f}%'

                    )

                    cv2.rectangle(

                        frame,

                        (x, y),

                        (x + w, y + h),

                        (0, 255, 0),

                        2

                    )

                    cv2.putText(

                        frame,

                        label,

                        (x, y - 10),

                        cv2.FONT_HERSHEY_SIMPLEX,

                        0.7,

                        (0, 255, 0),

                        2

                    )


                # =====================================
                # Save Detection Result Image
                # =====================================

                static_result_dir = os.path.join(

                    "static",

                    "results"

                )

                os.makedirs(

                    static_result_dir,

                    exist_ok=True

                )

                result_image = "result.jpg"

                result_path = os.path.join(

                    static_result_dir,

                    result_image

                )

                cv2.imwrite(

                    result_path,

                    frame

                )


                # =====================================
                # Success Message
                # =====================================

                if detections:

                    message = "Detection completed successfully."

                else:

                    message = "No supported objects detected."
    return render_template(

        "detect.html",

        message=message,

        detections=detections,

        result_image=result_image,

        total_objects=total_objects,

        average_confidence=average_confidence,

        processing_time=processing_time

    )