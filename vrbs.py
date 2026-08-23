import sqlite3
from config import Config


class AppVariables:

    productlist = []
    locationlist = []

    con = sqlite3.connect(Config.REFRIGERATOR_DB)

    try:
        cur = con.cursor()

        # Product List
        cur.execute("SELECT productid, productname FROM products")
        productlist = [(str(pid), pname) for pid, pname in cur.fetchall()]

        # Shelf List
        cur.execute("SELECT shelfid, location FROM shelf")
        locationlist = [(str(sid), loc) for sid, loc in cur.fetchall()]

    finally:
        con.close()