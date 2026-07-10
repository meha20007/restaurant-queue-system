document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("reserveForm");
  if (!form) return;

  const fields = {
    name: document.getElementById("name"),
    phone: document.getElementById("phone"),
    email: document.getElementById("email"),
    party_size: document.getElementById("party_size"),
    scheduled_date: document.getElementById("scheduled_date"),
    scheduled_time: document.getElementById("scheduled_time"),
    food_preference: document.getElementById("food_preference"),
    offer_id: document.getElementById("offer_id"),
    coupon_code: document.getElementById("coupon_code"),
    notes: document.getElementById("notes"),
  };

  const sums = {
    name: document.getElementById("sumName"),
    phone: document.getElementById("sumPhone"),
    email: document.getElementById("sumEmail"),
    guests: document.getElementById("sumGuests"),
    date: document.getElementById("sumDate"),
    time: document.getElementById("sumTime"),
    pref: document.getElementById("sumPref"),
    offer: document.getElementById("sumOffer"),
    coupon: document.getElementById("sumCoupon"),
    notes: document.getElementById("sumNotes"),
    wait: document.getElementById("sumWait"),
  };

  const reservationRadio = document.getElementById("typeReservation");
  const walkInRadio = document.getElementById("typeWalkIn");
  const scheduleFields = document.getElementById("scheduleFields");
  const submitBtn = document.getElementById("submitBtn");

  if (fields.scheduled_date && !fields.scheduled_date.value) {
    fields.scheduled_date.min = new Date().toISOString().split("T")[0];
  }

  const dash = (v) => (v && String(v).trim() ? v : "—");

  const updateSummary = () => {
    sums.name.textContent = dash(fields.name?.value);
    sums.phone.textContent = dash(fields.phone?.value);
    sums.email.textContent = dash(fields.email?.value);
    sums.guests.textContent = fields.party_size?.value || "2";
    sums.date.textContent = dash(fields.scheduled_date?.value);
    sums.time.textContent = dash(fields.scheduled_time?.value);
    sums.pref.textContent = fields.food_preference?.value || "Normal";
    const offerOpt = fields.offer_id?.selectedOptions[0];
    sums.offer.textContent = offerOpt?.value ? offerOpt.textContent.trim() : "—";
    sums.coupon.textContent = dash(fields.coupon_code?.value);
    sums.notes.textContent = fields.notes?.value?.trim() || "None";
    sums.wait.textContent = walkInRadio?.checked
      ? "Joining queue now — estimated wait ~15 min"
      : "Estimated wait on arrival: ~15 min";
  };

  const toggleSchedule = () => {
    const isReservation = reservationRadio.checked;
    scheduleFields.classList.toggle("is-visible", isReservation);
    submitBtn.textContent = isReservation ? "Confirm Reservation" : "Join Queue Now";
    fields.scheduled_date.required = isReservation;
    fields.scheduled_time.required = isReservation;
    updateSummary();
  };

  Object.values(fields).forEach((el) => el?.addEventListener("input", updateSummary));
  reservationRadio?.addEventListener("change", toggleSchedule);
  walkInRadio?.addEventListener("change", toggleSchedule);

  toggleSchedule();
  updateSummary();

  const savedCoupon = sessionStorage.getItem("smartqueue_coupon");
  if (savedCoupon && fields.coupon_code && !fields.coupon_code.value) {
    fields.coupon_code.value = savedCoupon;
    updateSummary();
  }
});
