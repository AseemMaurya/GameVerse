# GameVerse

GameVerse is a gaming website built using HTML, CSS, JavaScript, PHP, MySQL and Python Flask. It features a curated game catalogue, user authentication, tournament registration, contact forms and a demo shopping experience.

## Technologies Used

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** PHP, Python Flask
- **Database:** MySQL
- **Local Development:** XAMPP
- **Version Control:** Git and GitHub

## Features

- **Home:** Navigation and Explore Games / Join Tournament links.
- **About:** About page with a responsive team carousel.
- **Games:** Curated catalogue of 40 games, game details modal and Play Now links.
- **Shop:** Product category filters and browser-local demo cart with quantity controls.
- **Contact:** Contact form submissions stored in MySQL.
- **Tournaments:** Tournament registration stored in MySQL.
- **User Authentication:** Registration, login and logout using PHP sessions and secure password hashing.
- **Python API:** Flask endpoints for game listings, search and recommendations.

## Project Setup (Windows + XAMPP)

1. Install and open XAMPP.
2. Copy or clone the project folder into `C:\xampp\htdocs\`.
3. Start **Apache** and **MySQL** from the XAMPP Control Panel.
4. Open `http://localhost/phpmyadmin`.
5. Import `database/schema.sql` to create the `gameverse` database and its tables.
6. Open the website at:

   `http://localhost/GameVerse-GitHub/`

Use the localhost URL rather than opening HTML files directly. PHP forms and sessions require a PHP server.

### Database Configuration

Database settings are located in `backend/php/config.php`.

Default local configuration:

- Host: `127.0.0.1`
- Database: `gameverse`
- Username: `root`
- Password: blank

If your local MySQL configuration uses a password, update `DB_PASS` accordingly.

## Optional Python Flask API

The Python API operates separately from the PHP/MySQL website.

Open PowerShell or the VS Code terminal and run:

```powershell
cd C:\xampp\htdocs\GameVerse-GitHub\backend\python
py -m pip install -r requirements.txt
py app.py
```

Test the API using:

- `http://127.0.0.1:5000/api/health`
- `http://127.0.0.1:5000/api/games`
- `http://127.0.0.1:5000/api/games?q=valorant`
- `http://127.0.0.1:5000/api/recommendations?limit=3`

## Current Project Scope

GameVerse is a functional local-development MVP, not a production-ready commerce platform.

- The shop cart is stored in the visitor's browser.
- Checkout and payment processing are not implemented.
- Tournament dates and prize amounts are sample content.
- Some visual elements use external CDNs and remotely hosted artwork and require an internet connection.

## Future Improvements

Potential improvements include:

- Correcting and polishing website artwork and visual consistency.
- Implementing real checkout and payment processing.
- Adding production-grade CSRF protection, rate limiting and stricter input validation.
- Configuring HTTPS and secure session cookies.
- Improving deployment and hosting support.
