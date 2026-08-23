import shutil

import datetime

today = datetime.datetime.now().strftime(

    "%Y%m%d_%H%M"

)

shutil.copy(

    "database/refrigerator.db",

    f"database/backup/refrigerator_{today}.db"

)