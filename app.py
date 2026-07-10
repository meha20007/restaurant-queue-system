import re
from datetime import date

from flask import Flask, jsonify, redirect, render_template, request, url_for

import database as db

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-change-in-production"

PHONE_RE = re.compile(r"^[\d\s+\-()]{7,15}$")


@app.context_processor
def inject_globals():
    return {"active_page": request.endpoint}


def format_token(token):
    if not token:
        return ""
    return f"A-{token[:3]}"


def queue_progress(position, queue_size):
    if not position or queue_size <= 0:
        return 0
    return min(95, max(10, int(100 - ((position - 1) / max(queue_size, 1)) * 60)))


def validate_entry_payload(data, entry_type):
    errors = {}

    name = (data.get("name") or "").strip()
    phone = (data.get("phone") or "").strip()
    email = (data.get("email") or "").strip()
    party_size = data.get("party_size")
    notes = (data.get("notes") or "").strip()
    food_preference = (data.get("food_preference") or "Normal").strip()
    coupon_code = (data.get("coupon_code") or "").strip().upper()
    offer_id = data.get("offer_id")

    if len(name) < 2:
        errors["name"] = "Please enter your full name."
    if not phone or not PHONE_RE.match(phone):
        errors["phone"] = "Please enter a valid phone number."
    try:
        party_size = int(party_size)
        if party_size < 1 or party_size > 20:
            raise ValueError
    except (TypeError, ValueError):
        errors["party_size"] = "Party size must be between 1 and 20."

    scheduled_date = None
    scheduled_time = None

    if entry_type == "reservation":
        scheduled_date = (data.get("scheduled_date") or "").strip()
        scheduled_time = (data.get("scheduled_time") or "").strip()
        if not scheduled_date:
            errors["scheduled_date"] = "Please select a date."
        if not scheduled_time:
            errors["scheduled_time"] = "Please select a time."
        try:
            if scheduled_date and date.fromisoformat(scheduled_date) < date.today():
                errors["scheduled_date"] = "Date cannot be in the past."
        except ValueError:
            errors["scheduled_date"] = "Invalid date."

    if coupon_code:
        valid, result = db.validate_coupon(coupon_code)
        if not valid:
            errors["coupon_code"] = result

    if offer_id:
        try:
            offer_id = int(offer_id)
            if not db.get_offer_by_id(offer_id):
                errors["offer_id"] = "Selected offer is not available."
        except (TypeError, ValueError):
            errors["offer_id"] = "Invalid offer selected."
    else:
        offer_id = None

    return errors, {
        "name": name,
        "phone": phone,
        "email": email,
        "party_size": party_size,
        "notes": notes,
        "food_preference": food_preference,
        "coupon_code": coupon_code,
        "offer_id": offer_id,
        "scheduled_date": scheduled_date,
        "scheduled_time": scheduled_time,
    }


def entry_to_api(entry):
    if not entry:
        return None

    queue = db.get_active_queue()
    queue_size = len(queue)

    offer = None
    if entry.get("offer_id"):
        offer = db.get_offer_by_id(entry["offer_id"])

    payload = {
        "id": entry["id"],
        "token": entry["token"],
        "display_token": format_token(entry["token"]),
        "name": entry["name"],
        "phone": entry["phone"],
        "email": entry.get("email", ""),
        "party_size": entry["party_size"],
        "entry_type": entry["entry_type"],
        "scheduled_date": entry["scheduled_date"],
        "scheduled_time": entry["scheduled_time"],
        "food_preference": entry.get("food_preference", "Normal"),
        "notes": entry["notes"],
        "offer_id": entry.get("offer_id"),
        "coupon_code": entry.get("coupon_code", ""),
        "offer": offer_to_api(offer) if offer else None,
        "status": entry["status"],
        "created_at": entry["created_at"],
        "updated_at": entry["updated_at"],
    }

    pos_info = db.get_entry_queue_position(entry)
    if pos_info:
        payload["position"] = pos_info[0]
        payload["estimated_wait"] = pos_info[1]
        payload["progress"] = queue_progress(pos_info[0], queue_size)
    else:
        payload["position"] = None
        payload["estimated_wait"] = None
        payload["progress"] = 0

    return payload


def offer_to_api(offer):
    if not offer:
        return None
    return {
        "id": offer["id"],
        "title": offer["title"],
        "description": offer["description"],
        "tag": offer["tag"],
        "price": offer["price"],
        "original_price": offer["original_price"],
        "image": offer["image"],
        "image_url": url_for("static", filename=f"images/{offer['image']}"),
    }


def coupon_to_api(coupon):
    if not coupon:
        return None
    return {
        "id": coupon["id"],
        "code": coupon["code"],
        "description": coupon["description"],
        "valid_until": coupon["valid_until"],
        "discount_percent": coupon["discount_percent"],
    }


@app.before_request
def setup():
    db.init_db()


# ── Pages ──────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/reserve", methods=["GET", "POST"])
def reserve():
    if request.method == "POST":
        entry_type = request.form.get("entry_type", "reservation")
        if entry_type not in db.ENTRY_TYPES:
            entry_type = "reservation"

        errors, cleaned = validate_entry_payload(request.form, entry_type)
        if errors:
            return render_template(
                "reserve.html",
                errors=errors,
                form=request.form,
                entry_type=entry_type,
                offers=db.get_all_offers(),
                selected_offer=db.get_offer_by_id(request.form.get("offer_id")),
            )

        entry = db.create_entry(
            name=cleaned["name"],
            phone=cleaned["phone"],
            party_size=cleaned["party_size"],
            entry_type=entry_type,
            scheduled_date=cleaned["scheduled_date"],
            scheduled_time=cleaned["scheduled_time"],
            notes=cleaned["notes"],
            email=cleaned["email"],
            food_preference=cleaned["food_preference"],
            offer_id=cleaned["offer_id"],
            coupon_code=cleaned["coupon_code"],
        )
        return redirect(url_for("status", token=entry["token"]))

    offer_id = request.args.get("offer", type=int)
    selected_offer = db.get_offer_by_id(offer_id) if offer_id else None
    form = {}
    if selected_offer:
        form = {"offer_id": str(selected_offer["id"]), "notes": f"Booking offer: {selected_offer['title']}"}

    return render_template(
        "reserve.html",
        errors={},
        form=form,
        entry_type="reservation",
        offers=db.get_all_offers(),
        selected_offer=selected_offer,
    )


@app.route("/queue", methods=["GET", "POST"])
def queue():
    if request.method == "POST":
        token = (request.form.get("token") or "").strip()
        if token.upper().startswith("A-"):
            token = token[2:]
        if token:
            entry = db.get_entry_by_token(token)
            if entry:
                return redirect(url_for("status", token=entry["token"]))
            return render_template("queue.html", token_error=True)
    return render_template("queue.html", token_error=False)


@app.route("/status/<token>")
def status(token):
    entry = db.get_entry_by_token(token)
    if not entry:
        return render_template("status.html", entry=None, token=token)
    api_entry = entry_to_api(entry)
    return render_template("status.html", entry=api_entry, token=token)


@app.route("/offers")
def offers():
    return render_template(
        "offers.html",
        offers=db.get_all_offers(),
        coupons=db.get_all_coupons(),
    )


@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/staff")
def staff():
    table_stats = db.get_table_stats()
    stats = db.get_stats()
    return render_template(
        "staff.html",
        queue=db.get_active_queue(),
        reservations=db.get_todays_reservations(),
        tables=db.get_all_tables(),
        stats={
            **stats,
            "available_tables": table_stats["available"],
            "occupied_tables": table_stats["occupied"],
            "todays_reservations": len(db.get_todays_reservations()),
        },
    )


@app.route("/admin")
def admin():
    return render_template(
        "admin.html",
        entries=db.get_all_entries(),
        stats=db.get_stats(),
        analytics=db.get_admin_analytics(),
        activities=db.get_recent_activities(),
    )


# ── API ────────────────────────────────────────────────────────────────────

@app.route("/api/queue")
def api_queue():
    queue = db.get_active_queue()
    return jsonify({"queue": [entry_to_api(e) for e in queue], "stats": db.get_stats()})


@app.route("/api/entries/<token>")
def api_entry(token):
    entry = db.get_entry_by_token(token)
    if not entry:
        return jsonify({"error": "Entry not found"}), 404
    return jsonify(entry_to_api(entry))


@app.route("/api/entries", methods=["POST"])
def api_create_entry():
    data = request.get_json(silent=True) or {}
    entry_type = data.get("entry_type", "walk_in")
    if entry_type not in db.ENTRY_TYPES:
        return jsonify({"error": "Invalid entry type"}), 400

    errors, cleaned = validate_entry_payload(data, entry_type)
    if errors:
        return jsonify({"errors": errors}), 400

    entry = db.create_entry(
        name=cleaned["name"],
        phone=cleaned["phone"],
        party_size=cleaned["party_size"],
        entry_type=entry_type,
        scheduled_date=cleaned["scheduled_date"],
        scheduled_time=cleaned["scheduled_time"],
        notes=cleaned["notes"],
        email=cleaned["email"],
        food_preference=cleaned["food_preference"],
        offer_id=cleaned["offer_id"],
        coupon_code=cleaned["coupon_code"],
    )
    return jsonify(entry_to_api(entry)), 201


@app.route("/api/offers")
def api_offers():
    offers = db.get_all_offers()
    return jsonify({"offers": [offer_to_api(o) for o in offers]})


@app.route("/api/offers/<int:offer_id>")
def api_offer(offer_id):
    offer = db.get_offer_by_id(offer_id)
    if not offer:
        return jsonify({"error": "Offer not found"}), 404
    return jsonify(offer_to_api(offer))


@app.route("/api/coupons")
def api_coupons():
    coupons = db.get_all_coupons()
    return jsonify({"coupons": [coupon_to_api(c) for c in coupons]})


@app.route("/api/coupons/validate", methods=["POST"])
def api_validate_coupon():
    data = request.get_json(silent=True) or {}
    code = (data.get("code") or "").strip()
    if not code:
        return jsonify({"valid": False, "error": "Coupon code is required."}), 400
    valid, result = db.validate_coupon(code)
    if not valid:
        return jsonify({"valid": False, "error": result}), 400
    return jsonify({"valid": True, "coupon": coupon_to_api(result)})


@app.route("/api/entries/<int:entry_id>/status", methods=["PATCH"])
def api_update_status(entry_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status")
    if status not in db.STATUSES:
        return jsonify({"error": "Invalid status"}), 400

    entry = db.get_entry_by_id(entry_id)
    if not entry:
        return jsonify({"error": "Entry not found"}), 404

    updated = db.update_entry_status(entry_id, status)
    return jsonify(entry_to_api(updated))


@app.route("/api/entries/<int:entry_id>/check-in", methods=["POST"])
def api_check_in(entry_id):
    try:
        entry = db.check_in_reservation(entry_id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if not entry:
        return jsonify({"error": "Entry not found"}), 404
    return jsonify(entry_to_api(entry))


@app.route("/api/queue/call-next", methods=["POST"])
def api_call_next():
    entry = db.call_next_customer()
    if not entry:
        return jsonify({"error": "No one waiting"}), 404
    return jsonify(entry_to_api(entry))


@app.route("/api/tables/<int:table_id>/status", methods=["PATCH"])
def api_table_status(table_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status")
    try:
        table = db.update_table_status(table_id, status)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    if not table:
        return jsonify({"error": "Table not found"}), 404
    return jsonify(table)


if __name__ == "__main__":
    app.run(debug=True)
