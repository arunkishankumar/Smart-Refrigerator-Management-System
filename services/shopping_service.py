import sqlite3

from datetime import datetime, timedelta

from config import Config


# =====================================================
# Update Shopping List
# =====================================================

def update_shopping_list(userid):

    try:

        with sqlite3.connect(Config.REFRIGERATOR_DB) as con:

            cur = con.cursor()

            # -----------------------------------------
            # Remove Previous Expiring Entries
            # -----------------------------------------

            cur.execute("""

                DELETE FROM shoppinglist

                WHERE userid=?
                AND why=1

            """, (userid,))

            # -----------------------------------------
            # Find Expiring Items
            # -----------------------------------------

            expiry_date = (
                datetime.now().date()
                + timedelta(days=2)
            )

            cur.execute("""

                SELECT itemid

                FROM current_contents

                WHERE userid=?
                AND expirydate<=?

            """, (

                userid,
                expiry_date

            ))

            items = cur.fetchall()

            # -----------------------------------------
            # Insert Into Shopping List
            # -----------------------------------------

            for item in items:

                cur.execute("""

                    INSERT INTO shoppinglist(

                        userid,
                        itemid,
                        why

                    )

                    VALUES(?,?,?)

                """, (

                    userid,
                    item[0],
                    1

                ))

            con.commit()

            return 0

    except Exception as e:

        print("Shopping Service Error :", e)

        return 1