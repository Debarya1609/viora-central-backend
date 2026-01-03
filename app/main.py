from flask import Flask
from flask_cors import CORS

from app.routes.analysis import analysis_bp
from app.routes.doctor import doctor_bp
from app.routes.actions import actions_bp

def create_app():
    app = Flask(__name__)
    CORS(app)

    app.register_blueprint(analysis_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(actions_bp)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
