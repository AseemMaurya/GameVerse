# GameVerse Python backend

## What is included

- `GET /api/health` — Flask service health.
- `GET /api/db/health` — verifies the shared `gameverse` MySQL database.
- `GET /api/games` — returns the game catalogue; supports `?q=` and `?category=`.
- `POST /api/auth/register` — creates an account in the same `users` table used by PHP.
- `POST /api/auth/login` — verifies existing PHP/Python bcrypt password hashes and returns a signed bearer token.
- `GET /api/auth/me` — returns the account belonging to a valid bearer token.
- `POST /api/auth/logout` — tells the client to discard its stateless token.
- `GET /api/recommendations` — returns top-rated games by default; pass `?game_id=1` to get TF-IDF content-similarity recommendations.

## Setup on XAMPP (Windows)

1. Start **Apache** and **MySQL** in XAMPP.
2. Confirm the `gameverse` database and its `users` table exist (the PHP login already uses these).
3. Open a terminal in `backend/python`.
4. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

5. Set a private token secret before using Python authentication outside a local demo:

   ```powershell
   $env:GAMEVERSE_TOKEN_SECRET = "replace-with-a-long-random-secret"
   ```

6. Start the API:

   ```powershell
   py app.py
   ```

The default MySQL settings match `backend/php/config.php`: host `127.0.0.1`, database `gameverse`, user `root`, blank password. If your XAMPP MySQL settings differ, set `GAMEVERSE_DB_HOST`, `GAMEVERSE_DB_PORT`, `GAMEVERSE_DB_NAME`, `GAMEVERSE_DB_USER`, and `GAMEVERSE_DB_PASSWORD`.

## Test URLs

- http://127.0.0.1:5000/api/health
- http://127.0.0.1:5000/api/db/health
- http://127.0.0.1:5000/api/games
- http://127.0.0.1:5000/api/recommendations
- http://127.0.0.1:5000/api/recommendations?game_id=1&limit=5

## Python authentication examples

Register:

```http
POST /api/auth/register
Content-Type: application/json

{"name":"Demo User","email":"demo@example.com","password":"demo-pass-123"}
```

Login:

```http
POST /api/auth/login
Content-Type: application/json

{"email":"demo@example.com","password":"demo-pass-123"}
```

Use the returned `token` as `Authorization: Bearer YOUR_TOKEN` for `GET /api/auth/me`.
The token is signed and expires after seven days by default. Logout is stateless: discard the token on the client.

## Recommendation approach

The recommender builds TF-IDF vectors from each game's name, category, short description and description, then ranks other games by cosine similarity. Game rating is only a small tie-breaker. This is a content-based recommendation prototype, not a trained neural network or a model trained on user behaviour.

## Navbar account indicator

The six static pages load `assets/js/auth-navbar.js`. It asks the existing PHP endpoint `backend/php/auth.php?action=me` for the current PHP session, then replaces the Login link with an initial avatar and account dropdown. This preserves the already-working PHP session login and logout flow on the website.
