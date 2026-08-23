from flask import (
    Blueprint,
    render_template,
    session,
    redirect,
    url_for
)

import sqlite3

from config import Config


# ==========================================
# Settings Blueprint
# ==========================================

settings_bp = Blueprint(
    "settings",
    __name__
)


# ==========================================
# Refrigerator Settings
# ==========================================

@settings_bp.route("/refrigerator-settings")
def refrigerator_settings():

    userid = session.get("currentuser")

    if not userid:
        return redirect(
            url_for("auth.login")
        )

    con = sqlite3.connect(
        Config.REFRIGERATOR_DB
    )

    cur = con.cursor()

    cur.execute("""
        SELECT
            location,
            templo,
            temphi
        FROM shelf
        ORDER BY shelfid
    """)

    rows = cur.fetchall()

    con.close()

    return render_template(
        "refrigerator_settings.html",
        rows=rows
    )