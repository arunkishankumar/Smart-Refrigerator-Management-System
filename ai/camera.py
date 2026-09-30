import cv2
import time
import threading

from models.detect_v3 import detect_items


# ======================================================
# Camera
# ======================================================

camera = None

camera_lock = threading.Lock()
detection_lock = threading.Lock()


# ======================================================
# Detection State
# ======================================================

last_detections = []

detection_thread = None
detection_running = False

last_detection = 0

DETECTION_INTERVAL = 0.30
DETECTION_HOLD_TIME = 1.0


# ======================================================
# Get Camera
# ======================================================

def get_camera():

    global camera

    with camera_lock:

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

            camera.set(
                cv2.CAP_PROP_BUFFERSIZE,
                1
            )

    return camera


# ======================================================
# Detection Thread
# ======================================================

def detection_worker():

    global last_detections
    global last_detection
    global detection_running

    detection_running = True

    while detection_running:

        cam = camera

        if cam is None or not cam.isOpened():

            time.sleep(0.1)

            continue

        success, frame = cam.read()

        if not success:

            time.sleep(0.05)

            continue

        current_time = time.time()

        if (
            current_time - last_detection
            >= DETECTION_INTERVAL
        ):

            detections = detect_items(frame)

            with detection_lock:

                if detections:

                    last_detections = detections

                    last_detection = current_time

                else:

                    # Keep previous detection briefly
                    if (
                        current_time - last_detection
                        > DETECTION_HOLD_TIME
                    ):

                        last_detections = []

        time.sleep(0.01)


# ======================================================
# Start Detection Thread
# ======================================================

def start_detection():

    global detection_thread
    global detection_running

    if (
        detection_thread is None
        or not detection_thread.is_alive()
    ):

        detection_running = True

        detection_thread = threading.Thread(
            target=detection_worker,
            daemon=True
        )

        detection_thread.start()


# ======================================================
# Generate Frames
# ======================================================

def generate_frames(callback=None):

    global last_detections

    cam = get_camera()

    start_detection()

    try:

        while True:

            # ==========================================
            # Read Camera Frame
            # ==========================================

            success, frame = cam.read()

            if not success:

                time.sleep(0.01)

                continue

            # ==========================================
            # Get Latest Detection
            # ==========================================

            with detection_lock:

                detections = list(
                    last_detections
                )

            # ==========================================
            # Callback
            # ==========================================

            if callback:

                callback(
                    detections
                )

            # ==========================================
            # Draw Bounding Boxes
            # ==========================================

            for item in detections:

                x, y, w, h = item["box"]

                name = item["name"]

                confidence = item["confidence"]

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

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
            # JPEG
            # ==========================================

            ret, buffer = cv2.imencode(
                ".jpg",
                frame
            )

            if not ret:

                continue

            frame_bytes = buffer.tobytes()

            # ==========================================
            # MJPEG
            # ==========================================

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + frame_bytes
                + b"\r\n"
            )

    except GeneratorExit:

        pass

    finally:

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
    global detection_running
    global detection_thread
    global last_detections
    global last_detection

    detection_running = False

    detection_thread = None

    if camera is not None:

        if camera.isOpened():

            camera.release()

        camera = None

    with detection_lock:

        last_detections = []

    last_detection = 0

    cv2.destroyAllWindows()