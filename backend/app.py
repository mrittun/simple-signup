from flask import Flask, request, jsonify
from config import Config
from models import db, User, Marks
from flask_migrate import Migrate
from flask_cors import CORS
import jwt
from datetime import datetime, timedelta, UTC
import os


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    migrate = Migrate(app, db)
    # Define allowed origins based on environment
    if os.getenv('FLASK_ENV') == 'production':
        # In production, only allow the deployed frontend domain
        allowed_origins = "https://www.sanjoykumardas.ca"
    else:
        # In development, allow the React dev server
        allowed_origins = "http://localhost:3000"

    # Initialize CORS with the correct origin(s)
    CORS(app, resources={r"/api/*": {"origins": allowed_origins}})

    @app.route("/api/signup", methods=["POST"])
    def signup():
        data = request.json or {}
        email = data.get("email")
        password = data.get("password")
        name = data.get("name")

        if not email or not password:
            return jsonify({"msg": "email and password required"}), 400

        if User.query.filter_by(email=email).first():
            return jsonify({"msg": "user already exists"}), 409

        user = User(email=email, name=name)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        return jsonify({"msg": "user created"}), 201

    @app.route("/api/login", methods=["POST"])
    def login():
        data = request.json or {}
        email = data.get("email")
        password = data.get("password")
        if not email or not password:
            return jsonify({"msg": "email and password required"}), 400

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            return jsonify({"msg": "bad credentials"}), 401

        payload = {
            "sub": str(user.id),
            "exp": datetime.now(UTC) + timedelta(seconds=int(os.getenv("JWT_EXP_SECONDS", 3600)))
        }

        token = jwt.encode(
            payload, os.getenv("JWT_SECRET"), algorithm="HS256")
        return jsonify({"access_token": token, "user": {"id": user.id, "email": user.email, "name": user.name}})

    def token_required(fn):
        from functools import wraps

        @wraps(fn)
        def wrapper(*args, **kwargs):
            auth = request.headers.get("Authorization", None)
            if not auth:
                return jsonify({"msg": "missing Authorization header"}), 401

            parts = auth.split()
            if parts[0].lower() != "bearer" or len(parts) != 2:
                return jsonify({"msg": "bad auth header"}), 401

            token = parts[1]
            try:
                data = jwt.decode(
                    token, app.config["JWT_SECRET"], algorithms=["HS256"]
                )
                user = db.session.get(User, int(data["sub"]))

                if not user:
                    raise Exception("user not found")

                request.user = user

            except jwt.ExpiredSignatureError:
                return jsonify({"msg": "token expired"}), 401
            except Exception as e:
                return jsonify({"msg": "invalid token", "error": str(e)}), 401

            return fn(*args, **kwargs)
        return wrapper

    @app.route("/api/welcome", methods=["GET"])
    @token_required
    def welcome():
        user = request.user
        return jsonify({"msg": f"Welcome {user.name or user.email}!", "user": {"id": user.id, "email": user.email, "name": user.name}})

    return app


if __name__ == "__main__":
    app = create_app()

    # Check if the environment is NOT production (or just local)
    # This allows you to run 'python app.py' locally with debug features
    if os.getenv('FLASK_ENV') != 'production':
        # ONLY run the development server with debug=True when working locally
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        # In production, a WSGI server (like Gunicorn) will be used to run the app.
        # This block is typically skipped in production deployments.
        # If you were forced to run the app directly, you would use:
        # app.run(debug=False, host='0.0.0.0', port=5000)
        # But this is NOT the recommended deployment method.
        pass
