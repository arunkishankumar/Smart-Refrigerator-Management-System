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
from forms import ShoppingListForm


# ==========================================
# Shopping Blueprint
# ==========================================

shopping_bp = Blueprint(
    "shopping",
    __name__
)


# ==========================================
# Shopping List
# ==========================================

@shopping_bp.route("/shopping-list", methods=["GET", "POST"])
def shopping_list():

    userid = session.get("currentuser")

    if not userid:
        return redirect(url_for("auth.login"))

    form = ShoppingListForm()

    rows = []
    type_ = None

    if form.validate_on_submit():

        type_ = form.x.data

        con = sqlite3.connect(Config.REFRIGERATOR_DB)
        cur = con.cursor()

        # -----------------------------------
        # Removed / Shopping Items
        # -----------------------------------

        if type_ == "0":

            cur.execute("""
                SELECT DISTINCT products.productname
                FROM shoppinglist
                JOIN products
                ON shoppinglist.itemid = products.productid
                WHERE shoppinglist.userid = ?
            """, (userid,))

            rows = cur.fetchall()

        # -----------------------------------
        # Expiring Items
        # -----------------------------------

        elif type_ == "1":

            expiry = datetime.now().date() + timedelta(days=2)

            cur.execute("""
                SELECT DISTINCT products.productname
                FROM current_contents
                JOIN products
                ON current_contents.itemid = products.productid
                WHERE current_contents.userid = ?
                AND current_contents.expirydate <= ?
            """, (userid, expiry))

            rows = cur.fetchall()

        con.close()

    return render_template(
        "shopping_list.html",
        form=form,
        rows=rows,
        type_=type_
    )