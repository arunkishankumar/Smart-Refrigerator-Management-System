from flask import (
    Blueprint,
    render_template,
    Response,
    session,
    redirect,
    url_for,
    jsonify
)

from ai.camera import generate_frames


# ==========================================
# Live Blueprint
# ==========================================

live_bp = Blueprint(
    "live",
    __name__
)


latest_items = []


# ==========================================
# Callback from Camera
# ==========================================

def update_items(items):

    global latest_items

    latest_items = items


# ==========================================
# Live Detection Page
# ==========================================

@live_bp.route("/live_detect")
def live_detect():

    if "currentuser" not in session:

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "live_detect.html"
    )


# ==========================================
# Video Feed
# ==========================================

@live_bp.route("/video_feed")
def video_feed():

    if "currentuser" not in session:

        return redirect(
            url_for("auth.login")
        )

    return Response(

        generate_frames(update_items),

        mimetype="multipart/x-mixed-replace; boundary=frame"

    )


# ==========================================
# Live Items API
# ==========================================

@live_bp.route("/api/live-items")
def live_items():

    if "currentuser" not in session:

        return jsonify({

            "items": []

        })


    return jsonify({

        "items": latest_items

    })