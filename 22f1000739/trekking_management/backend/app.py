from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from extensions import db, jwt

app = Flask(__name__)
app.config.from_object(Config)

# init extensions
db.init_app(app)
jwt.init_app(app)

# Vue dev server runs on a different port than Flask, so CORS must be
# enabled. supports_credentials + explicit origin is needed if we ever
# switch to cookies, but since we use JWT in the Authorization header
# we just need to allow the frontend origin.
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ---- register blueprints ----
from routes.auth import auth_bp
app.register_blueprint(auth_bp, url_prefix="/api/auth")

from routes.admin import admin_bp
app.register_blueprint(admin_bp, url_prefix="/api/admin")

from routes.staff import staff_bp
app.register_blueprint(staff_bp, url_prefix="/api/staff")

from routes.trekker import trekker_bp
app.register_blueprint(trekker_bp, url_prefix="/api/trekker")

# Celery/Redis wiring gets added here in later phases.


@app.route("/api/health", methods=["GET"])
def health():
    """Simple route to confirm the backend is running."""
    return jsonify({"status": "ok", "message": "Trekking Management API is running"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
