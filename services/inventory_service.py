import sqlite3

from datetime import datetime, timedelta

from config import Config


# =====================================================
# Add Item To Inventory
# =====================================================

def add_item_to_inventory(
    userid,
    productid,
    shelfid,
    quantity
):

    try:

        with sqlite3.connect(Config.REFRIGERATOR_DB) as con:

            cur = con.cursor()

            # -----------------------------------------
            # Product Details
            # -----------------------------------------

            cur.execute("""

                SELECT
                    templow,
                    temphigh,
                    expiryperiod

                FROM products

                WHERE productid=?

            """, (productid,))

            product = cur.fetchone()

            if product is None:
                return 3

            low, high, expiry = product

            # -----------------------------------------
            # Shelf Details
            # -----------------------------------------

            cur.execute("""

                SELECT
                    templo,
                    temphi

                FROM shelf

                WHERE shelfid=?

            """, (shelfid,))

            shelf = cur.fetchone()

            if shelf is None:
                return 3

            shelf_low, shelf_high = shelf

            # -----------------------------------------
            # Temperature Validation
            # -----------------------------------------

            if low > shelf_high or high < shelf_low:
                return 2

            # -----------------------------------------
            # Existing Item
            # -----------------------------------------

            cur.execute("""

                SELECT quantity

                FROM current_contents

                WHERE userid=?
                AND itemid=?

            """, (userid, productid))

            row = cur.fetchone()

            if row:

                new_quantity = row[0] + quantity

                cur.execute("""

                    UPDATE current_contents

                    SET quantity=?

                    WHERE userid=?
                    AND itemid=?

                """, (

                    new_quantity,
                    userid,
                    productid

                ))

            else:

                expiry_date = (
                    datetime.now().date() +
                    timedelta(days=int(expiry))
                )

                cur.execute("""

                    INSERT INTO current_contents(

                        userid,
                        itemid,
                        shelfid,
                        quantity,
                        expirydate

                    )

                    VALUES(?,?,?,?,?)

                """, (

                    userid,
                    productid,
                    shelfid,
                    quantity,
                    expiry_date

                ))

            # -----------------------------------------
            # Remove From Shopping List
            # -----------------------------------------

            cur.execute("""

                DELETE FROM shoppinglist

                WHERE userid=?
                AND itemid=?
                AND why=0

            """, (

                userid,
                productid

            ))

            con.commit()

            return 0

    except Exception as e:

        print("Inventory Service Error :", e)

        return 1

# =====================================================
# Remove Item From Inventory
# =====================================================

def remove_item_from_inventory(
    userid,
    productid,
    quantity
):

    try:

        with sqlite3.connect(Config.REFRIGERATOR_DB) as con:

            cur = con.cursor()

            # -----------------------------------------
            # Find Current Inventory Item
            # -----------------------------------------

            cur.execute("""
                SELECT quantity
                FROM current_contents
                WHERE userid=?
                AND itemid=?
            """, (
                userid,
                productid
            ))

            row = cur.fetchone()

            # Item not found
            if row is None:
                return 1

            current_quantity = row[0]

            # -----------------------------------------
            # Check Available Quantity
            # -----------------------------------------

            if quantity > current_quantity:
                return 2

            # -----------------------------------------
            # Remove Entire Item
            # -----------------------------------------

            if quantity == current_quantity:

                cur.execute("""
                    DELETE FROM current_contents
                    WHERE userid=?
                    AND itemid=?
                """, (
                    userid,
                    productid
                ))

            # -----------------------------------------
            # Reduce Quantity
            # -----------------------------------------

            else:

                new_quantity = current_quantity - quantity

                cur.execute("""
                    UPDATE current_contents
                    SET quantity=?
                    WHERE userid=?
                    AND itemid=?
                """, (
                    new_quantity,
                    userid,
                    productid
                ))

            con.commit()

            return 0

    except Exception as e:

        print("Inventory Remove Error :", e)

        return 3