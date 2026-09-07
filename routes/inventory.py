from flask import (
    Blueprint,
    render_template,
    session,
    redirect,
    url_for
)

import sqlite3

from datetime import datetime, timedelta

from config import Config

from forms import (

    LogoutForm,

    UpdateForm,

    RemoveForm,

    ViewForm

)

from services.inventory_service import (
    add_item_to_inventory,
    remove_item_from_inventory
)
# =====================================================
# Inventory Blueprint
# =====================================================

inventory_bp = Blueprint(

    "inventory",

    __name__

)
@inventory_bp.route("/home", methods=["GET", "POST"])
def home():

    userid = session.get("currentuser")

    if not userid:
        return redirect(
            url_for("auth.login")
        )


    form = LogoutForm()


    if form.validate_on_submit():

        session.clear()

        return redirect(
            url_for("auth.login")
        )


    con = sqlite3.connect(
        Config.REFRIGERATOR_DB
    )

    cur = con.cursor()


    # Total Products

    cur.execute(
        "SELECT COUNT(*) FROM products"
    )

    total_products = cur.fetchone()[0]



    # Categories

    cur.execute(
        "SELECT COUNT(*) FROM category"
    )

    total_categories = cur.fetchone()[0]



    # Shelves

    cur.execute(
        "SELECT COUNT(*) FROM shelf"
    )

    total_shelves = cur.fetchone()[0]



    # Inventory

    cur.execute(
        """
        SELECT COUNT(*)
        FROM current_contents
        WHERE userid=?
        """,
        (userid,)
    )

    inventory_items = cur.fetchone()[0]



    # Shopping List

    cur.execute(
        """
        SELECT COUNT(*)
        FROM shoppinglist
        WHERE userid=?
        """,
        (userid,)
    )

    shopping_items = cur.fetchone()[0]



    # Expiring Items

    today = datetime.now().date()
    expiry_date = today + timedelta(days=2)

    cur.execute("""
    SELECT COUNT(*)
    FROM current_contents
    WHERE userid=?
    AND expirydate>=?
    AND expirydate<=?
""", (
    userid,
    today,
    expiry_date
))

    expiring_soon = cur.fetchone()[0]
    print("TODAY:", today)
    print("EXPIRY LIMIT:", expiry_date)
    print("EXPIRING SOON:", expiring_soon)


    current_date = datetime.now().strftime(
        "%d %B %Y"
    )

    current_time = datetime.now().strftime(
        "%I:%M:%S %p"
    )



    ai_status = "Active"

    database_status = "Connected"

    camera_status = "Ready"

    server_status = "Running"



    # Temporary until detection module connected

    last_detected = "No Detection"



    return render_template(

    "index.html",

    user=userid,

    form=form,

    total_products=total_products,

    total_categories=total_categories,

    total_shelves=total_shelves,

    inventory_items=inventory_items,

    shopping_items=shopping_items,

    expiring=expiring_soon,

    current_date=current_date,

    current_time=current_time,

    ai_status=ai_status,

    database_status=database_status,

    camera_status=camera_status,

    server_status=server_status,

    last_detected=last_detected

)
@inventory_bp.route("/view-content", methods=["GET", "POST"])
def view_content():

    userid = session.get("currentuser")

    if not userid:
        return redirect(url_for("auth.login"))

    form = ViewForm()

    rows = []

    if form.validate_on_submit():

        con = sqlite3.connect(Config.REFRIGERATOR_DB)

        cur = con.cursor()

        choice = form.what_to_display.data

        if choice == "1":

            cur.execute("""

                SELECT

                    productname,

                    categoryname,

                    location,

                    quantity,

                    expirydate

                FROM current_contents

                JOIN products

                    ON current_contents.itemid=products.productid

                JOIN shelf

                    ON current_contents.shelfid=shelf.shelfid

                JOIN category

                    ON category.categoryid=products.categoryid

                WHERE userid=?

            """,(userid,))

        elif choice == "2":

            cur.execute("""

                SELECT

                    location,

                    productname,

                    categoryname,

                    quantity,

                    expirydate

                FROM current_contents

                JOIN products

                    ON current_contents.itemid=products.productid

                JOIN shelf

                    ON current_contents.shelfid=shelf.shelfid

                JOIN category

                    ON category.categoryid=products.categoryid

                WHERE userid=?

                ORDER BY location

            """,(userid,))

        elif choice == "3":

            cur.execute("""

                SELECT

                    categoryname,

                    productname,

                    location,

                    quantity,

                    expirydate

                FROM current_contents

                JOIN products

                    ON current_contents.itemid=products.productid

                JOIN shelf

                    ON current_contents.shelfid=shelf.shelfid

                JOIN category

                    ON category.categoryid=products.categoryid

                WHERE userid=?

                ORDER BY categoryname

            """,(userid,))

        else:

            cur.execute("""

                SELECT

                    expirydate,

                    productname,

                    categoryname,

                    location,

                    quantity

                FROM current_contents

                JOIN products

                    ON current_contents.itemid=products.productid

                JOIN shelf

                    ON current_contents.shelfid=shelf.shelfid

                JOIN category

                    ON category.categoryid=products.categoryid

                WHERE userid=?

                ORDER BY expirydate

            """,(userid,))

        rows = cur.fetchall()

        con.close()

    return render_template(

        "view_content.html",

        form=form,

        rows=rows,

        table=form.what_to_display.data

    )
@inventory_bp.route("/update", methods=["GET","POST"])
def update():

    userid = session.get("currentuser")

    if not userid:
        return redirect(url_for("auth.login"))

    form = UpdateForm()

    message = ""

    if form.validate_on_submit():

        status = add_item_to_inventory(

            userid,

            form.productname.data,

            form.location.data,

            form.quantity.data

        )

        if status == 0:

            message = "Successfully Added"

        elif status == 2:

            message = "Temperature Mismatch"

        else:

            message = "Unable to Add Item"

    return render_template(

        "update.html",

        form=form,

        message=message

    )
@inventory_bp.route("/remove", methods=["GET","POST"])
def remove():

    userid = session.get("currentuser")

    if not userid:
        return redirect(url_for("auth.login"))

    form = RemoveForm()

    message = ""

    if form.validate_on_submit():

        status = remove_item_from_inventory(
            userid,
            form.productname.data,
            form.quantity.data
        )

        if status == 0:
            message = "Successfully Removed"

        elif status == 1:
            message = "Item Not Found"

        elif status == 2:
            message = "Insufficient Quantity"

        else:
            message = "Unable to Remove Item"

    return render_template(
        "remove.html",
        form=form,
        message=message
    )