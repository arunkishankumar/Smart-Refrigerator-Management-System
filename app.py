from flask import (
    Flask,
    render_template,
    send_from_directory
)

import os

from config import Config

from routes.auth import auth_bp
from routes.inventory import inventory_bp
from routes.shopping import shopping_bp
from routes.settings import settings_bp
from routes.detect import detect_bp
from routes.live import live_bp
from routes.api import api_bp


# ==========================================
# Flask App
# ==========================================

app = Flask(__name__)


# ==========================================
# Secret Key
# ==========================================

app.secret_key = os.environ.get(

    "SECRET_KEY",

    "temporary-dev-key"

)


# ==========================================
# Upload Folder Route
# ==========================================

@app.route("/uploads/<filename>")
def uploaded_file(filename):

    return send_from_directory(

        Config.UPLOAD_FOLDER,

        filename

    )


# ==========================================
# Register Blueprints
# ==========================================

app.register_blueprint(auth_bp)

app.register_blueprint(inventory_bp)

app.register_blueprint(shopping_bp)

app.register_blueprint(settings_bp)

app.register_blueprint(detect_bp)

app.register_blueprint(live_bp)

app.register_blueprint(api_bp)


# ==========================================
# Error Handlers
# ==========================================

@app.errorhandler(404)
def not_found(error):

    return render_template(

        "404.html"

    ), 404


@app.errorhandler(500)
def internal_error(error):

    return render_template(

        "500.html"

    ), 500


# ==========================================
# Run Application
# ==========================================

if __name__ == "__main__":

    os.makedirs(

        Config.UPLOAD_FOLDER,

        exist_ok=True

    )

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=True,

        threaded=True,

        use_reloader=False

    )