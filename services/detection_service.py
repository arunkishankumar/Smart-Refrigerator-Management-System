import sqlite3
from config import Config


def save_detection(userid, item_name, confidence):

    con = sqlite3.connect(Config.REFRIGERATOR_DB)
    cur = con.cursor()

    cur.execute("""
        INSERT INTO detection_history
        (userid, item_name, confidence)
        VALUES (?, ?, ?)
    """, (userid, item_name, confidence))

    con.commit()
    con.close()


def get_last_detections(userid, limit=10):

    con = sqlite3.connect(Config.REFRIGERATOR_DB)
    cur = con.cursor()

    cur.execute("""
        SELECT item_name,
               confidence,
               detected_at
        FROM detection_history
        WHERE userid=?
        ORDER BY id DESC
        LIMIT ?
    """, (userid, limit))

    rows = cur.fetchall()

    con.close()

    return rows