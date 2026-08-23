from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    session
)

import sqlite3

from forms import LoginForm
from config import Config


# =====================================================
# Auth Blueprint
# =====================================================

auth_bp = Blueprint(
    "auth",
    __name__
)


# =====================================================
# Login
# =====================================================

@auth_bp.route("/", methods=["GET", "POST"])
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    # Already Logged In
    if session.get("currentuser"):
        return redirect(
            url_for("inventory.home")
        )

    form = LoginForm()

    if form.validate_on_submit():

        username = form.username.data.strip()
        password = form.password.data

        try:

            con = sqlite3.connect(Config.USERS_DB)
            cur = con.cursor()

            cur.execute(
                """
                SELECT userid
                FROM user
                WHERE userid = ?
                AND password = ?
                """,
                (
                    username,
                    password
                )
            )

            user = cur.fetchone()

            con.close()

            if user:

                # Save Logged User
                session["currentuser"] = user[0]

                return redirect(
                    url_for("inventory.home")
                )

            else:

                return render_template(
                    "login.html",
                    form=form,
                    error="Invalid Username or Password"
                )

        except Exception as e:

            print("Login Error:", e)

            return render_template(
                "login.html",
                form=form,
                error="Database Error"
            )

    return render_template(
        "login.html",
        form=form
    )


# =====================================================
# Logout
# =====================================================

@auth_bp.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("auth.login")
    )