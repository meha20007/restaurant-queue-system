# SmartQueue — Restaurant Queue & Reservation System

A full-stack restaurant queue and reservation web app built with **Flask**, **SQLite**, and **vanilla JavaScript**. No third-party API keys required — everything runs locally.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-3.1-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

## Features

- **Homepage** — Modern landing page with specials and testimonials
- **Reserve** — Book a table or join the walk-in queue
- **Queue Status** — Live queue board + personal token tracking
- **Offers** — Deals and coupon codes (stored in database)
- **Staff Dashboard** — Manage tables, call guests, check in reservations
- **Admin Panel** — Analytics overview and recent activity
- **REST API** — Queue, entries, tables, offers, and coupons

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Flask (Python) |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript (Jinja2 templates) |
| Auth | None (demo project — staff/admin pages are open) |

## Project Structure

```
Restauraant-Queue-System/
├── app.py              # Flask routes & API
├── database.py         # SQLite models & helpers
├── requirements.txt    # Python dependencies
├── instance/           # SQLite DB (auto-created, not in git)
├── static/
│   ├── css/            # Stylesheets
│   ├── js/             # Client scripts
│   └── images/         # Food & hero images
└── templates/          # HTML pages
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/meha20007/restaurant-queue-system.git
cd restaurant-queue-system
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the app

```bash
python app.py
```

### 5. Open in browser

Visit **http://127.0.0.1:5000**

The SQLite database is created automatically on first run with sample tables, offers, and coupons.

## Pages

| URL | Description |
|-----|-------------|
| `/` | Homepage |
| `/reserve` | Reservation / join queue form |
| `/queue` | Token lookup + live queue board |
| `/status/<token>` | Personal queue tracking |
| `/offers` | Deals and coupon codes |
| `/staff` | Staff dashboard |
| `/admin` | Admin analytics |
| `/login` | Login placeholder (coming soon) |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/queue` | Live queue + stats |
| `POST` | `/api/entries` | Create reservation / walk-in |
| `GET` | `/api/entries/<token>` | Get entry by token |
| `PATCH` | `/api/entries/<id>/status` | Update entry status |
| `POST` | `/api/entries/<id>/check-in` | Check in reservation |
| `POST` | `/api/queue/call-next` | Call next waiting guest |
| `PATCH` | `/api/tables/<id>/status` | Update table status |
| `GET` | `/api/offers` | List offers |
| `GET` | `/api/coupons` | List coupons |
| `POST` | `/api/coupons/validate` | Validate coupon code |

## Try the Full Flow

1. Go to **Reserve** → fill the form → submit
2. Copy your **tracking token** from the status page
3. Open **Queue Status** → see yourself on the live board
4. Go to **Staff** → click **Call** → then **Seat**
5. Browse **Offers** → click **Book** on a deal

## Screenshots

_Add screenshots of your homepage, reserve page, and staff dashboard here after deploying or running locally._

## Future Improvements

- [ ] Staff / admin login (Flask-Login + SQLite)
- [ ] Deploy to Render or Railway
- [ ] Email notifications (optional, self-hosted SMTP)

## Author

**Meha** — [GitHub](https://github.com/meha20007)

## License

MIT — free to use for learning and portfolio projects.
