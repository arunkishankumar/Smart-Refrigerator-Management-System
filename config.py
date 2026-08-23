import os


class Config:

    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    # =====================================
    # Database
    # =====================================

    DATABASE_DIR = os.path.join(
        BASE_DIR,
        "database"
    )

    USERS_DB = os.path.join(
        DATABASE_DIR,
        "users.db"
    )

    REFRIGERATOR_DB = os.path.join(
        DATABASE_DIR,
        "refrigerator.db"
    )

    # =====================================
    # Upload Folder
    # =====================================

    UPLOAD_FOLDER = os.path.join(
        BASE_DIR,
        "uploads"
    )

    ALLOWED_EXTENSIONS = {
        "png",
        "jpg",
        "jpeg"
    }

    # =====================================
    # YOLO Files
    # =====================================

    YOLO_DIR = os.path.join(
        BASE_DIR,
        "yolov3"
    )

    YOLO_WEIGHTS = os.path.join(
        YOLO_DIR,
        "yolov3.weights"
    )

    YOLO_CONFIG = os.path.join(
        YOLO_DIR,
        "yolov3.cfg"
    )

    COCO_NAMES = os.path.join(
        YOLO_DIR,
        "coco.names"
    )

    # =====================================
    # Flask Secret Key
    # =====================================

    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "temporary-dev-key"
    )