from flask import Flask, request, jsonify
from config import Config
from models import db, User, Marks
from flask_migrate import Migrate
from flask_cors import CORS
import jwt
from datetime import datetime, timedelta
import os


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    migrate = Migrate(app, db)
    # frontend origin
    CORS(app, resources={r"/api/*": {"origins": "http://localhost:3000"}})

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
            "exp": datetime.utcnow() + timedelta(seconds=int(os.getenv("JWT_EXP_SECONDS", 3600)))
        }
        token = jwt.encode(
            payload, os.getenv("JWT_SECRET"), algorithm="HS256")
        return jsonify({"access_token": token, "user": {"id": user.id, "email": user.email, "name": user.name}})

    def token_required(fn):
        from functools import wraps

        @wraps(fn)
        def wrapper(*args, **kwargs):
            print("---- DEBUG START ----")
            # <-- see what headers arrive
            print("Request Headers:", dict(request.headers))

            auth = request.headers.get("Authorization", None)
            if not auth:
                print("No Authorization header found!")
                print("---- DEBUG END ----")
                return jsonify({"msg": "missing Authorization header"}), 401

            print("Authorization Header:", auth)

            parts = auth.split()
            if parts[0].lower() != "bearer" or len(parts) != 2:
                print("Bad Authorization header")
                print("---- DEBUG END ----")
                return jsonify({"msg": "bad auth header"}), 401

            token = parts[1]
            print("Received token:", token)

            try:
                data = jwt.decode(
                    token, app.config["JWT_SECRET"], algorithms=["HS256"]
                )
                print("Decoded JWT Payload:", data)

                user = User.query.get(int(data["sub"]))

                if not user:
                    print("User not found!")
                    print("---- DEBUG END ----")
                    raise Exception("user not found")

                request.user = user
                print("User authenticated:", user.email)
                print("---- DEBUG END ----")

            except jwt.ExpiredSignatureError:
                print("Token expired!")
                return jsonify({"msg": "token expired"}), 401
            except Exception as e:
                print("Token error:", e)
                print("---- DEBUG END ----")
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
    app.run(debug=True)
