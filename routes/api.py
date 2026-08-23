from flask import (
    Blueprint,
    jsonify,
    request,
    session
)

import sqlite3
import cv2
import numpy as np

from datetime import datetime, timedelta

from config import Config
from models.detect_v3 import detect_items


# =====================================================
# API Blueprint
# =====================================================

api_bp = Blueprint(
    "api",
    __name__,
    url_prefix="/api"
)


# =====================================================
# Latest Detection Cache
# =====================================================

latest_items = []


# =====================================================
# Dashboard API
# =====================================================

@api_bp.route("/dashboard")
def dashboard():

    currentuser = session.get("currentuser")

    if not currentuser:
        return jsonify({
            "error": "Login required"
        }), 401


    inventory = 0
    shopping = 0
    expiring = 0


    try:

        con = sqlite3.connect(
            Config.REFRIGERATOR_DB
        )

        cur = con.cursor()


        # Inventory Quantity

        cur.execute("""
            SELECT COALESCE(SUM(quantity),0)
            FROM current_contents
            WHERE userid=?
        """, (currentuser,))


        inventory = cur.fetchone()[0]


        # Shopping List Count

        cur.execute("""
            SELECT COUNT(*)
            FROM shoppinglist
            WHERE userid=?
        """, (currentuser,))


        shopping = cur.fetchone()[0]



        # Expiring Items

        expiry = (
            datetime.now().date()
            +
            timedelta(days=2)
        )


        cur.execute("""
            SELECT COUNT(*)
            FROM current_contents
            WHERE userid=?
            AND expirydate<=?
        """,
        (
            currentuser,
            expiry
        ))


        expiring = cur.fetchone()[0]


        con.close()



    except Exception as e:

        print(
            "Dashboard Error:",
            e
        )



    return jsonify({

        "inventory": inventory,

        "shopping": shopping,

        "expiring": expiring,

        "last_detected": latest_items

    })



# =====================================================
# Inventory API
# =====================================================

@api_bp.route("/inventory")
def inventory():


    currentuser = session.get("currentuser")


    if not currentuser:

        return jsonify({
            "error": "Login required"
        }), 401



    con = sqlite3.connect(
        Config.REFRIGERATOR_DB
    )


    cur = con.cursor()



    cur.execute("""

        SELECT

            products.productname,

            current_contents.quantity,

            current_contents.expirydate,

            shelf.location


        FROM current_contents


        JOIN products

        ON current_contents.itemid = products.productid


        JOIN shelf

        ON current_contents.shelfid = shelf.shelfid


        WHERE userid=?

    """,
    (
        currentuser,
    ))



    rows = cur.fetchall()


    con.close()



    items = []



    for row in rows:


        items.append({

            "productname": row[0],

            "quantity": row[1],

            "expirydate": str(row[2]),

            "location": row[3]

        })



    return jsonify({

        "items": items,

        "count": len(items)

    })



# =====================================================
# Image Detection API
# =====================================================

@api_bp.route("/detect", methods=["POST"])
def detect():


    global latest_items



    currentuser = session.get("currentuser")



    if not currentuser:

        return jsonify({

            "error": "Login required"

        }), 401




    file = request.files.get("image")



    if file is None or file.filename == "":


        return jsonify({

            "error": "No image uploaded"

        }), 400





    image = cv2.imdecode(


        np.frombuffer(

            file.read(),

            np.uint8

        ),


        cv2.IMREAD_COLOR

    )




    if image is None:


        return jsonify({

            "error": "Invalid image"

        }), 400





    # ==========================================
    # YOLOv3 Detection
    # ==========================================


    detections = detect_items(
        image
    )




    # Save latest detection


    latest_items.clear()


    latest_items.extend(
        detections
    )




    return jsonify({

        "detections": detections,

        "count": len(detections)

    })





# =====================================================
# Health API
# =====================================================

@api_bp.route("/health")
def health():


    currentuser = session.get("currentuser")



    if not currentuser:

        return jsonify({

            "error": "Login required"

        }), 401





    return jsonify({


        "status": "OK",


        "current_user": currentuser,


        "last_detected": latest_items


    })