# GameVerse

GameVerse is a local web project built with HTML, CSS, JavaScript, PHP, MySQL and a small Python/Flask API.

## Run the website (Windows + XAMPP)

1. Extract this folder into `C:\xampp\htdocs\GameVerse_Hybrid`.
2. Open XAMPP Control Panel and start **Apache** and **MySQL**.
3. Open `http://localhost/phpmyadmin`.
4. Import `database/schema.sql` (it creates/selects the `gameverse` database and its tables).
5. Open `http://localhost/GameVerse_Hybrid/`.

Use the site through the `http://localhost/...` address, not by double-clicking HTML files. PHP forms and sessions do not work when pages are opened as `file://`.

### Database settings

The default local settings are in `backend/php/config.php`:
- Host: `127.0.0.1`
- Database: `gameverse`
- User: `root`
- Password: blank

If your XAMPP MySQL root account has a password, update `DB_PASS` in that file.

## Pages and working interactions

- Home: navigation and the Explore Games / Join Tournament calls to action.
- About: navigation and responsive team carousel (when the Swiper CDN is available).
- Games: curated 40-game catalogue, game details modal, and Play Now links. The full curated catalogue is displayed locally; it does not get replaced by the smaller sample API dataset.
- Shop: category filters and a browser-local demo cart with quantity controls. Checkout/payment are not implemented.
- Contact: form submissions are saved to MySQL through `backend/php/contact.php`.
- Tournaments: tournament registration form saves registrations to MySQL through `backend/php/tournament.php`.
- Login: account registration, login and logout use PHP sessions and `password_hash()` / `password_verify()`.

## Optional Python API

The Flask API is separate from the website's PHP/MySQL features. The 40-game page works without it.

Open PowerShell:

```powershell
cd C:\xampp\htdocs\GameVerse_Hybrid\backend\python
py -m pip install -r requirements.txt
py app.py
```

Then test:
- `http://127.0.0.1:5000/api/health`
- `http://127.0.0.1:5000/api/games`
- `http://127.0.0.1:5000/api/games?q=valorant`
- `http://127.0.0.1:5000/api/recommendations?limit=3`

## Important scope notes

This is a functional local-development MVP, not a production-ready commerce platform. The shop cart is stored in the visitor's browser; it does not create orders or process payments. Tournament dates/prize amounts are sample content and should be updated before presenting the site publicly. The project uses external CDNs and some remotely hosted game artwork, so those visual elements need an internet connection.

Before public deployment, configure HTTPS, CSRF protection, rate limiting, secure session cookies, stricter validation, and a real payment provider. Use test data while developing.
