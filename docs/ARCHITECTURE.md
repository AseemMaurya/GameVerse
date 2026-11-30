# Architecture

```text
Browser
  |-- Existing HTML/CSS/JavaScript pages
  |
  |-- PHP endpoints (same-origin, XAMPP Apache)
  |     |-- auth.php: registration, login, session, logout
  |     |-- contact.php: persist contact form messages
  |     |-- tournament.php: persist submitted tournament entries
  |     |
  |     `-- MySQL (users, contact_messages, tournament_registrations, orders)
  |
  `-- Python Flask API (127.0.0.1:5000)
        |-- GET /api/games
        |-- GET /api/recommendations
        `-- JSON catalogue data
```

PHP owns account/session and form persistence. Flask owns read-only catalogue querying and simple recommendation ordering. The two services are intentionally separate; they do not share session state.
