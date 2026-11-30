"""
GameVerse Python API
- Reads the shared GameVerse MySQL database used by the PHP backend.
- Supports Python API registration/login with signed bearer tokens.
- Provides catalogue, search, category filtering and TF-IDF recommendations.
"""
from __future__ import annotations

import math
import os
import re
from collections import Counter
from pathlib import Path

import bcrypt
import pymysql
from flask import Flask, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

app = Flask(__name__)
DATA_FILE = Path(__file__).with_name("games.json")
TOKEN_SECRET = os.getenv("GAMEVERSE_TOKEN_SECRET", "CHANGE_THIS_GAMEVERSE_SECRET_BEFORE_DEPLOYMENT")
TOKEN_MAX_AGE = int(os.getenv("GAMEVERSE_TOKEN_MAX_AGE", "604800"))  # 7 days

serializer = URLSafeTimedSerializer(TOKEN_SECRET, salt="gameverse-python-api")


def db_connection():
    """Connect to the same MySQL database configured in backend/php/config.php."""
    return pymysql.connect(
        host=os.getenv("GAMEVERSE_DB_HOST", "127.0.0.1"),
        port=int(os.getenv("GAMEVERSE_DB_PORT", "3306")),
        user=os.getenv("GAMEVERSE_DB_USER", "root"),
        password=os.getenv("GAMEVERSE_DB_PASSWORD", ""),
        database=os.getenv("GAMEVERSE_DB_NAME", "gameverse"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        connect_timeout=5,
    )


def load_games():
    return __import__("json").loads(DATA_FILE.read_text(encoding="utf-8"))


def api_error(message, status=400):
    return jsonify({"success": False, "message": message}), status


def create_token(user):
    return serializer.dumps({"user_id": int(user["id"]), "email": user["email"]})


def bearer_user():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None, api_error("A valid bearer token is required.", 401)
    token = header[7:].strip()
    try:
        payload = serializer.loads(token, max_age=TOKEN_MAX_AGE)
    except SignatureExpired:
        return None, api_error("Your session has expired. Please log in again.", 401)
    except BadSignature:
        return None, api_error("Invalid authentication token.", 401)

    try:
        with db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, name, email, created_at FROM users WHERE id=%s AND email=%s",
                    (payload.get("user_id"), payload.get("email")),
                )
                user = cursor.fetchone()
        if not user:
            return None, api_error("Account not found.", 401)
        if user.get("created_at"):
            user["created_at"] = user["created_at"].isoformat()
        return user, None
    except Exception:
        app.logger.exception("Could not validate Python API user")
        return None, api_error("Database connection failed.", 503)


def tokenize(text):
    return re.findall(r"[a-z0-9]+", str(text).lower())


def tfidf_recommendations(games, target_game, limit):
    """Small, dependency-light TF-IDF/cosine-similarity recommender."""
    documents = [
        tokenize(" ".join([
            game.get("name", ""),
            game.get("category", ""),
            game.get("short_description", ""),
            game.get("description", ""),
        ]))
        for game in games
    ]
    document_frequency = Counter()
    for words in documents:
        document_frequency.update(set(words))
    total_docs = max(len(documents), 1)
    vectors = []
    for words in documents:
        counts = Counter(words)
        length = max(len(words), 1)
        vector = {
            word: (count / length) * (math.log((1 + total_docs) / (1 + document_frequency[word])) + 1)
            for word, count in counts.items()
        }
        vectors.append(vector)

    target_index = next((i for i, game in enumerate(games) if str(game.get("id")) == str(target_game)), None)
    if target_index is None:
        return None

    target_vector = vectors[target_index]
    target_norm = math.sqrt(sum(value * value for value in target_vector.values())) or 1.0
    scored = []
    for index, game in enumerate(games):
        if index == target_index:
            continue
        candidate = vectors[index]
        candidate_norm = math.sqrt(sum(value * value for value in candidate.values())) or 1.0
        dot = sum(value * candidate.get(word, 0.0) for word, value in target_vector.items())
        similarity = dot / (target_norm * candidate_norm)
        # Small rating tie-breaker; similarity remains the main ranking signal.
        rating = float(game.get("rating", 0) or 0)
        score = similarity * 0.9 + (rating / 5.0) * 0.1
        scored.append((score, similarity, game))
    scored.sort(key=lambda row: row[0], reverse=True)
    return [
        {**game, "similarity": round(similarity, 4),
         "recommendation_reason": "Recommended because its game details are similar to your selected game."}
        for _, similarity, game in scored[:limit]
    ]


@app.after_request
def add_cors_headers(response):
    origin = request.headers.get("Origin", "")
    allowed = {"http://localhost", "http://127.0.0.1", "http://localhost:80", "http://127.0.0.1:80"}
    if origin in allowed:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.route("/api/<path:_path>", methods=["OPTIONS"])
def options(_path):
    return ("", 204)


@app.get("/api/health")
def health():
    return jsonify({"success": True, "service": "GameVerse Python API"})


@app.get("/api/db/health")
def database_health():
    try:
        with db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) AS user_count FROM users")
                result = cursor.fetchone()
        return jsonify({"success": True, "database": "connected", "user_count": result["user_count"]})
    except Exception:
        app.logger.exception("Database health check failed")
        return api_error("Could not connect to the GameVerse MySQL database. Check XAMPP MySQL and database settings.", 503)


@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not name or len(name) > 100:
        return api_error("Enter a name (maximum 100 characters).", 422)
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 190:
        return api_error("Enter a valid email address.", 422)
    if len(password) < 8:
        return api_error("Password must contain at least 8 characters.", 422)

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    try:
        with db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                    (name, email, password_hash),
                )
                user_id = cursor.lastrowid
        user = {"id": user_id, "name": name, "email": email}
        return jsonify({"success": True, "message": "Account created successfully.", "user": user,
                        "token": create_token(user)}), 201
    except pymysql.err.IntegrityError:
        return api_error("An account with this email already exists.", 409)
    except Exception:
        app.logger.exception("Python API registration failed")
        return api_error("Registration failed. Check the MySQL connection and users table.", 503)


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    if not email or not password:
        return api_error("Enter your email and password.", 422)
    try:
        with db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id, name, email, password_hash FROM users WHERE email=%s", (email,))
                user = cursor.fetchone()
        if not user:
            return api_error("Invalid email or password.", 401)
        stored_hash = user["password_hash"].encode("utf-8")
        # PHP's password_hash() commonly uses the $2y$ bcrypt prefix.
        if stored_hash.startswith(b"$2y$"):
            stored_hash = b"$2b$" + stored_hash[4:]
        if not bcrypt.checkpw(password.encode("utf-8"), stored_hash):
            return api_error("Invalid email or password.", 401)
        public_user = {"id": int(user["id"]), "name": user["name"], "email": user["email"]}
        return jsonify({"success": True, "message": "Login successful.", "user": public_user,
                        "token": create_token(public_user)})
    except Exception:
        app.logger.exception("Python API login failed")
        return api_error("Login service is unavailable. Check MySQL and the users table.", 503)


@app.get("/api/auth/me")
def current_user():
    user, error = bearer_user()
    if error:
        return error
    return jsonify({"success": True, "user": user})


@app.post("/api/auth/logout")
def logout():
    # Tokens are stateless; clients discard the token on logout.
    return jsonify({"success": True, "message": "Logged out. Please discard your token."})


@app.get("/api/games")
def games():
    items = load_games()
    query = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "").strip().lower()
    if query:
        items = [g for g in items if query in g.get("name", "").lower()
                 or query in g.get("description", "").lower()]
    if category:
        items = [g for g in items if category == g.get("category", "").lower()]
    return jsonify({"success": True, "count": len(items), "games": items})


@app.get("/api/recommendations")
def recommendations():
    items = load_games()
    limit = min(max(request.args.get("limit", default=5, type=int), 1), 10)
    game_id = request.args.get("game_id", "").strip()
    if game_id:
        results = tfidf_recommendations(items, game_id, limit)
        if results is None:
            return api_error("The requested game_id was not found.", 404)
        return jsonify({"success": True, "method": "TF-IDF content-based similarity",
                        "based_on_game_id": game_id, "count": len(results), "recommendations": results})
    items.sort(key=lambda game: float(game.get("rating", 0) or 0), reverse=True)
    return jsonify({"success": True, "method": "Top-rated games (default)",
                    "count": min(limit, len(items)), "recommendations": items[:limit]})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
