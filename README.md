# Folk Art Platform

A full-stack Django application that connects folk artists with art enthusiasts worldwide. Users can browse, purchase, and upload traditional artworks, while artists manage their portfolios and track orders—all on one platform.

---

## Features

| Area | Highlights |
|------|------------|
| **Public** | Home, Discover, Gallery search & filter |
| **Artists** | Upload artwork with image processing, Export-compliance checklist, In-browser Art Creator |
| **E-Commerce** | Cart, quantity updates, dummy checkout flow, order history |
| **Accounts** | Registration, login/logout, profile pages |
| **Admin** | Django Admin for artwork, orders, comments |
| **AI Extras** | (Optional) Artwork recommendations via `artists/recommendations.py` |

---

## Tech Stack

* Django 5.x + Python 3.10  
* Bootstrap 5 (vanilla JS)  
* SQLite (Dev) / PostgreSQL (Prod)  
* Whitenoise for static files  
* Gunicorn (production WSGI)

---

## Local Setup

```bash
# 1. Clone and create virtualenv
$ git clone https://github.com/<your-username>/folk_art_platform.git
$ cd folk_art_platform
$ python -m venv venv && source venv/Scripts/activate  # Windows PowerShell

# 2. Install dependencies
$ pip install -r requirements.txt

# 3. Create .env (optional) and apply migrations
$ python manage.py migrate

# 4. Create superuser (for admin)
$ python manage.py createsuperuser

# 5. Run
$ python manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

---

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `DJANGO_SECRET_KEY` | Secret key for production |
| `DJANGO_DEBUG` | `True/False` |
| `DATABASE_URL` | PostgreSQL URL (Render sets automatically) |
| `RENDER_EXTERNAL_HOSTNAME` | Auto-injected on Render |

---

## Deployment on Render

1. Push this repo to GitHub.  
2. On **render.com** → **New → Web Service**.  
3. Choose the repository and set:
   * **Build Command**: `pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput`
   * **Start Command**: `gunicorn folk_art_platform.wsgi:application --log-file -`
4. Add env vars shown above.  
5. (Optional) Create a **PostgreSQL** service; Render injects `DATABASE_URL`.  
6. Deploy—your app is live at `https://<service-name>.onrender.com`.

> **Tip:** Commit a `render.yaml` blueprint to version-control Render settings.

---

## Running Tests

```bash
python manage.py test artists
```

---

## Credits & License

Built by Varun Bhat. Artwork images belong to their respective creators.  
Code released under the MIT License.