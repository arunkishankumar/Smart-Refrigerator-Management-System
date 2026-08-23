import cv2
import numpy as np
import os


# =====================================================
# YOLO File Paths
# =====================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


WEIGHTS_PATH = os.path.join(
    BASE_DIR,
    "yolov3",
    "yolov3.weights"
)

CONFIG_PATH = os.path.join(
    BASE_DIR,
    "yolov3",
    "yolov3.cfg"
)

NAMES_PATH = os.path.join(
    BASE_DIR,
    "yolov3",
    "coco.names"
)


# =====================================================
# Load Class Names
# =====================================================

with open(NAMES_PATH, "r") as f:

    classes = [
        line.strip()
        for line in f.readlines()
    ]


# =====================================================
# Only Fruit Classes
# =====================================================

TARGET_CLASSES = [
    "apple",
    "orange",
    "banana"
]


# =====================================================
# Load YOLO Model
# =====================================================

net = cv2.dnn.readNet(
    WEIGHTS_PATH,
    CONFIG_PATH
)


# =====================================================
# Detection Function
# =====================================================

def detect_items(
        image,
        conf_threshold=0.5,
        nms_threshold=0.4
):

    height, width = image.shape[:2]


    blob = cv2.dnn.blobFromImage(
        image,
        scalefactor=1 / 255.0,
        size=(416, 416),
        swapRB=True,
        crop=False
    )


    net.setInput(blob)


    layer_names = net.getLayerNames()

    output_layers = [
        layer_names[i - 1]
        for i in net.getUnconnectedOutLayers()
    ]


    outputs = net.forward(output_layers)


    boxes = []
    confidences = []
    class_ids = []


    # =================================================
    # Extract Detections
    # =================================================

    for output in outputs:

        for detection in output:


            scores = detection[5:]

            class_id = np.argmax(scores)

            confidence = scores[class_id]


            object_name = classes[class_id]


            # Ignore non-fruit objects
            if object_name not in TARGET_CLASSES:
                continue


            if confidence > conf_threshold:


                center_x = int(
                    detection[0] * width
                )

                center_y = int(
                    detection[1] * height
                )

                w = int(
                    detection[2] * width
                )

                h = int(
                    detection[3] * height
                )


                x = int(
                    center_x - w / 2
                )

                y = int(
                    center_y - h / 2
                )


                boxes.append(
                    [
                        x,
                        y,
                        w,
                        h
                    ]
                )


                confidences.append(
                    float(confidence)
                )


                class_ids.append(
                    class_id
                )



    # =================================================
    # Non Maximum Suppression
    # =================================================

    indexes = cv2.dnn.NMSBoxes(
        boxes,
        confidences,
        conf_threshold,
        nms_threshold
    )


    detections = []


    if len(indexes) > 0:


        for i in indexes.flatten():

            detections.append(

                {

                    "name": classes[class_ids[i]],

                    "confidence": round(
                        confidences[i],
                        3
                    ),

                    "box": boxes[i]

                }

            )


    return detections