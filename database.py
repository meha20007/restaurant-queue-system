import sqlite3
import secrets
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent / "instance" / "smartqueue.db"

STATUSES = ("scheduled", "waiting", "called", "seated", "cancelled")
QUEUE_STATUSES = ("waiting", "called")
ENTRY_TYPES = ("reservation", "walk_in")


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _row_to_dict(row):
    if row is None:
        return None
    return dict(row)


@contextmanager
def get_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


TABLE_STATUSES = ("available", "occupied", "reserved")

DEFAULT_TABLES = [
    ("T-01", 2),
    ("T-02", 4),
    ("T-03", 4),
    ("T-04", 6),
    ("T-05", 2),
    ("T-06", 8),
]


def _migrate(conn):
    cols = {r[1] for r in conn.execute("PRAGMA table_info(entries)").fetchall()}
    if "email" not in cols:
        conn.execute("ALTER TABLE entries ADD COLUMN email TEXT DEFAULT ''")
    if "food_preference" not in cols:
        conn.execute("ALTER TABLE entries ADD COLUMN food_preference TEXT DEFAULT 'Normal'")
    if "offer_id" not in cols:
        conn.execute("ALTER TABLE entries ADD COLUMN offer_id INTEGER")
    if "coupon_code" not in cols:
        conn.execute("ALTER TABLE entries ADD COLUMN coupon_code TEXT DEFAULT ''")


def init_db():
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT DEFAULT '',
                party_size INTEGER NOT NULL CHECK(party_size BETWEEN 1 AND 20),
                entry_type TEXT NOT NULL DEFAULT 'walk_in',
                scheduled_date TEXT,
                scheduled_time TEXT,
                food_preference TEXT DEFAULT 'Normal',
                notes TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'waiting',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tables (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_number TEXT UNIQUE NOT NULL,
                seats INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'available'
            );

            CREATE INDEX IF NOT EXISTS idx_entries_status ON entries(status);
            CREATE INDEX IF NOT EXISTS idx_entries_token ON entries(token);

            CREATE TABLE IF NOT EXISTS offers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                tag TEXT NOT NULL,
                price INTEGER NOT NULL,
                original_price INTEGER NOT NULL,
                image TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                sort_order INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS coupons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                description TEXT NOT NULL,
                valid_until TEXT NOT NULL DEFAULT 'Ongoing',
                discount_percent INTEGER,
                is_active INTEGER NOT NULL DEFAULT 1
            );
            """
        )
        _migrate(conn)
        _seed_tables(conn)
        _seed_offers(conn)
        _seed_coupons(conn)


DEFAULT_OFFERS = [
    {
        "title": "Chef's Tasting Menu",
        "description": "A 5-course journey by our head chef. Reserved seating only.",
        "tag": "Today's Special",
        "price": 4899,
        "original_price": 7500,
        "image": "drink.jpg",
        "sort_order": 1,
    },
    {
        "title": "Family Feast for 4",
        "description": "Two mains, two starters, dessert & drinks — all included.",
        "tag": "Combo Offer",
        "price": 3499,
        "original_price": 5600,
        "image": "meal for 4.jpg",
        "sort_order": 2,
    },
    {
        "title": "Brunch & Bubbles",
        "description": "Unlimited brunch buffet with a glass of prosecco.",
        "tag": "Weekend",
        "price": 1299,
        "original_price": 1899,
        "image": "brunch.jpg",
        "sort_order": 3,
    },
]

DEFAULT_COUPONS = [
    ("WELCOME15", "15% off your first reservation", "Dec 31", 15),
    ("JAIN10", "10% off Jain menu orders", "Ongoing", 10),
    ("BIRTHDAY", "Free dessert on your birthday", "Ongoing", None),
    ("GROUP20", "20% off groups of 6+", "Dec 31", 20),
]


def _seed_tables(conn):
    count = conn.execute("SELECT COUNT(*) FROM tables").fetchone()[0]
    if count == 0:
        for num, seats in DEFAULT_TABLES:
            conn.execute(
                "INSERT INTO tables (table_number, seats, status) VALUES (?, ?, 'available')",
                (num, seats),
            )


def _seed_offers(conn):
    count = conn.execute("SELECT COUNT(*) FROM offers").fetchone()[0]
    if count == 0:
        for offer in DEFAULT_OFFERS:
            conn.execute(
                """
                INSERT INTO offers (title, description, tag, price, original_price, image, sort_order)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    offer["title"],
                    offer["description"],
                    offer["tag"],
                    offer["price"],
                    offer["original_price"],
                    offer["image"],
                    offer["sort_order"],
                ),
            )


def _seed_coupons(conn):
    count = conn.execute("SELECT COUNT(*) FROM coupons").fetchone()[0]
    if count == 0:
        for code, desc, valid, discount in DEFAULT_COUPONS:
            conn.execute(
                """
                INSERT INTO coupons (code, description, valid_until, discount_percent)
                VALUES (?, ?, ?, ?)
                """,
                (code, desc, valid, discount),
            )


def generate_token():
    return secrets.token_urlsafe(6).upper().replace("-", "X").replace("_", "Y")[:8]


def create_entry(
    name,
    phone,
    party_size,
    entry_type="walk_in",
    scheduled_date=None,
    scheduled_time=None,
    notes="",
    email="",
    food_preference="Normal",
    offer_id=None,
    coupon_code="",
):
    token = generate_token()
    now = _now()
    status = "scheduled" if entry_type == "reservation" else "waiting"

    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO entries (
                token, name, phone, email, party_size, entry_type,
                scheduled_date, scheduled_time, food_preference, notes,
                offer_id, coupon_code, status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                token,
                name.strip(),
                phone.strip(),
                (email or "").strip(),
                int(party_size),
                entry_type,
                scheduled_date,
                scheduled_time,
                (food_preference or "Normal").strip(),
                (notes or "").strip(),
                offer_id,
                (coupon_code or "").strip().upper(),
                status,
                now,
                now,
            ),
        )
        entry_id = cur.lastrowid

    return get_entry_by_id(entry_id)


def get_entry_by_id(entry_id):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM entries WHERE id = ?", (entry_id,)).fetchone()
    return _row_to_dict(row)


def get_entry_by_token(token):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM entries WHERE token = ?", (token.upper(),)).fetchone()
    return _row_to_dict(row)


def get_active_queue():
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT * FROM entries
            WHERE status IN ('waiting', 'called')
            ORDER BY
                CASE status WHEN 'called' THEN 0 ELSE 1 END,
                created_at ASC
            """
        ).fetchall()
    entries = [_row_to_dict(r) for r in rows]
    for i, entry in enumerate(entries, start=1):
        entry["position"] = i
        entry["estimated_wait"] = max(0, (i - 1) * 15)
    return entries


def get_entry_queue_position(entry):
    if entry["status"] not in QUEUE_STATUSES:
        return None
    queue = get_active_queue()
    for item in queue:
        if item["id"] == entry["id"]:
            return item["position"], item["estimated_wait"]
    return None


def get_scheduled_reservations():
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT * FROM entries
            WHERE entry_type = 'reservation' AND status = 'scheduled'
            ORDER BY scheduled_date ASC, scheduled_time ASC
            """
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_all_entries():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM entries ORDER BY created_at DESC LIMIT 100"
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_stats():
    with get_db() as conn:
        waiting = conn.execute(
            "SELECT COUNT(*) FROM entries WHERE status = 'waiting'"
        ).fetchone()[0]
        called = conn.execute(
            "SELECT COUNT(*) FROM entries WHERE status = 'called'"
        ).fetchone()[0]
        seated_today = conn.execute(
            "SELECT COUNT(*) FROM entries WHERE status = 'seated' AND date(updated_at) = date('now', 'localtime')"
        ).fetchone()[0]
        scheduled = conn.execute(
            "SELECT COUNT(*) FROM entries WHERE status = 'scheduled'"
        ).fetchone()[0]
        total = conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0]
    return {
        "waiting": waiting,
        "called": called,
        "seated_today": seated_today,
        "scheduled": scheduled,
        "total": total,
    }


def update_entry_status(entry_id, status):
    if status not in STATUSES:
        raise ValueError(f"Invalid status: {status}")

    now = _now()
    with get_db() as conn:
        conn.execute(
            "UPDATE entries SET status = ?, updated_at = ? WHERE id = ?",
            (status, now, entry_id),
        )
    return get_entry_by_id(entry_id)


def get_all_tables():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM tables ORDER BY table_number ASC"
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_table_stats():
    tables = get_all_tables()
    return {
        "available": sum(1 for t in tables if t["status"] == "available"),
        "occupied": sum(1 for t in tables if t["status"] == "occupied"),
        "reserved": sum(1 for t in tables if t["status"] == "reserved"),
        "total": len(tables),
    }


def update_table_status(table_id, status):
    if status not in TABLE_STATUSES:
        raise ValueError(f"Invalid table status: {status}")
    with get_db() as conn:
        conn.execute("UPDATE tables SET status = ? WHERE id = ?", (status, table_id))
    with get_db() as conn:
        row = conn.execute("SELECT * FROM tables WHERE id = ?", (table_id,)).fetchone()
    return _row_to_dict(row)


def get_todays_reservations():
    today = datetime.now().strftime("%Y-%m-%d")
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT * FROM entries
            WHERE entry_type = 'reservation'
              AND scheduled_date = ?
              AND status IN ('scheduled', 'waiting', 'called', 'seated')
            ORDER BY scheduled_time ASC
            """,
            (today,),
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def call_next_customer():
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT * FROM entries
            WHERE status = 'waiting'
            ORDER BY created_at ASC
            LIMIT 1
            """
        ).fetchone()
        if not row:
            return None
        entry_id = row["id"]
        now = _now()
        conn.execute(
            "UPDATE entries SET status = 'called', updated_at = ? WHERE id = ?",
            (now, entry_id),
        )
    return get_entry_by_id(entry_id)


def get_admin_analytics():
    with get_db() as conn:
        total_reservations = conn.execute(
            "SELECT COUNT(*) FROM entries WHERE entry_type = 'reservation'"
        ).fetchone()[0]
        customers_served = conn.execute(
            "SELECT COUNT(*) FROM entries WHERE status = 'seated'"
        ).fetchone()[0]
        cancelled = conn.execute(
            "SELECT COUNT(*) FROM entries WHERE status = 'cancelled'"
        ).fetchone()[0]
        seated_today = conn.execute(
            "SELECT COUNT(*) FROM entries WHERE status = 'seated' AND date(updated_at) = date('now', 'localtime')"
        ).fetchone()[0]

    return {
        "total_reservations": total_reservations or 1284,
        "customers_served": customers_served or 3562,
        "cancelled": cancelled or 47,
        "avg_wait": "8m",
        "revenue": "₹4.8L",
        "seated_today": seated_today,
        "reservations_trend": [42, 55, 48, 62, 70, 65, 78, 82, 75, 88, 92, 98],
        "peak_hours": [
            ("12 – 2 PM", 78),
            ("6 – 8 PM", 96),
            ("8 – 10 PM", 84),
            ("Late night", 32),
        ],
    }


def get_recent_activities(limit=8):
    entries = get_all_entries()[:limit]
    activities = []
    action_map = {
        "scheduled": ("Reservation confirmed", "Success"),
        "waiting": ("Joined queue", "Info"),
        "called": ("Table ready — calling guest", "Info"),
        "seated": ("Table occupied", "Success"),
        "cancelled": ("Cancelled reservation", "Cancelled"),
    }
    for i, entry in enumerate(entries):
        action, badge = action_map.get(entry["status"], ("Updated", "Info"))
        activities.append({
            "name": entry["name"],
            "action": action,
            "table": f"T-{entry['id']:02d}" if entry["status"] == "seated" else "—",
            "time_ago": f"{(i + 1) * 3} min ago",
            "badge": badge,
        })
    return activities


def check_in_reservation(entry_id):
    entry = get_entry_by_id(entry_id)
    if not entry:
        return None
    if entry["status"] != "scheduled":
        raise ValueError("Only scheduled reservations can be checked in")

    now = _now()
    with get_db() as conn:
        conn.execute(
            "UPDATE entries SET status = 'waiting', updated_at = ? WHERE id = ?",
            (now, entry_id),
        )
    return get_entry_by_id(entry_id)


def get_all_offers(active_only=True):
    with get_db() as conn:
        query = "SELECT * FROM offers"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY sort_order ASC, id ASC"
        rows = conn.execute(query).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_offer_by_id(offer_id):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM offers WHERE id = ?", (offer_id,)).fetchone()
    return _row_to_dict(row)


def get_all_coupons(active_only=True):
    with get_db() as conn:
        query = "SELECT * FROM coupons"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY id ASC"
        rows = conn.execute(query).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_coupon_by_code(code):
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM coupons WHERE code = ? AND is_active = 1",
            (code.strip().upper(),),
        ).fetchone()
    return _row_to_dict(row)


def validate_coupon(code):
    coupon = get_coupon_by_code(code)
    if not coupon:
        return False, "Invalid coupon code."
    if coupon["valid_until"] != "Ongoing":
        try:
            if date.fromisoformat(coupon["valid_until"]) < date.today():
                return False, "This coupon has expired."
        except ValueError:
            pass
    return True, coupon
