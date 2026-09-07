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

        # ======================================
        # Quantity View
        # ======================================

        if type_ == "0":

            cur.execute("""
                SELECT
                    products.productname,
                    current_contents.quantity
                FROM current_contents
                JOIN products
                    ON current_contents.itemid = products.productid
                WHERE current_contents.userid = ?
                ORDER BY products.productname
            """, (userid,))

            rows = cur.fetchall()

        # ======================================
        # Expiry View
        # ======================================

        elif type_ == "1":

            today = datetime.now().date()
            expiry_limit = today + timedelta(days=2)

            cur.execute("""
                SELECT DISTINCT
                    products.productname
                FROM current_contents
                JOIN products
                    ON current_contents.itemid = products.productid
                WHERE current_contents.userid = ?
                AND current_contents.expirydate >= ?
                AND current_contents.expirydate <= ?
                ORDER BY current_contents.expirydate
            """, (
                userid,
                today,
                expiry_limit
            ))

            rows = cur.fetchall()

        con.close()

    return render_template(
        "shopping_list.html",
        form=form,
        rows=rows,
        type_=type_
    )