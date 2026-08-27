import cv2
import time

from models.detect_v3 import detect_items


# ======================================================
# Camera (Lazy Loading)
# ======================================================

camera = None


# ======================================================
# Detection Cache
# ======================================================

last_detection = 0
last_detections = []


# ======================================================
# Get Camera
# ======================================================

def get_camera():

    global camera

    if camera is None or not camera.isOpened():

        camera = cv2.VideoCapture(
            0,
            cv2.CAP_DSHOW
        )

        camera.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            640
        )

        camera.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            480
        )

    return camera


# ======================================================
# Generate Frames
# ======================================================

def generate_frames(callback=None):

    global last_detection
    global last_detections

    cam = get_camera()

    try:

        while True:

            # ==========================================
            # Check Camera
            # ==========================================

            if not cam.isOpened():
                break

            # ==========================================
            # Read Frame
            # ==========================================

            success, frame = cam.read()

            if not success:
                continue

            current_time = time.time()

            # ==========================================
            # YOLO Detection Every 1 Second
            # ==========================================

            if current_time - last_detection >= 1:

                last_detections = detect_items(
                    frame
                )

                last_detection = current_time

                # ======================================
                # Optional Callback
                # ======================================

                if callback:

                    callback(
                        last_detections
                    )

            # ==========================================
            # Keep Previous Detections
            # ==========================================

            detections = last_detections

            # ==========================================
            # Draw Bounding Boxes
            # ==========================================

            for item in detections:

                x, y, w, h = item["box"]

                name = item["name"]

                confidence = item["confidence"]

                # --------------------------------------
                # Bounding Box
                # --------------------------------------

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                # --------------------------------------
                # Label
                # --------------------------------------

                cv2.putText(
                    frame,
                    f"{name} {confidence * 100:.1f}%",
                    (x, max(y - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

            # ==========================================
            # Convert Frame to JPEG
            # ==========================================

            ret, buffer = cv2.imencode(
                ".jpg",
                frame
            )

            if not ret:
                continue

            frame_bytes = buffer.tobytes()

            # ==========================================
            # MJPEG Stream
            # ==========================================

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + frame_bytes
                + b"\r\n"
            )

    except GeneratorExit:

        # ==============================================
        # Browser disconnected from video stream
        # ==============================================

        pass

    finally:

        # ==============================================
        # Always Release Camera
        # ==============================================

        release_camera()


# ======================================================
# Camera Status
# ======================================================

def camera_status():

    return (
        camera is not None
        and camera.isOpened()
    )


# ======================================================
# Restart Camera
# ======================================================

def restart_camera():

    release_camera()

    get_camera()


# ======================================================
# Release Camera
# ======================================================

def release_camera():

    global camera
    global last_detection
    global last_detections

    # ==============================================
    # Release Camera
    # ==============================================

    if camera is not None:

        if camera.isOpened():

            camera.release()

        camera = None

    # ==============================================
    # Reset Detection Cache
    # ==============================================

    last_detection = 0

    last_detections = []

    # ==============================================
    # Close OpenCV Windows
    # ==============================================

    cv2.destroyAllWindows()