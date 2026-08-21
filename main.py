from flask import Flask
from flask_cors import CORS
from ClientDetails import client_bp
from SystemDetails import system_bp

app = Flask(__name__)

# Allow all origins so the front-end (file:// or any dev server) can connect
CORS(app)

# Register modules under distinct route prefixes
# ClientDetails routes: GET/POST /clients/  |  PUT/DELETE /clients/<id>
app.register_blueprint(client_bp, url_prefix="/clients")

# SystemDetails routes: GET /systems/  (extend as needed)
app.register_blueprint(system_bp, url_prefix="/systems")

if __name__ == "__main__":
    # Run this file only — both blueprints served through port 5000
    app.run(host="0.0.0.0", port=5000, debug=True)