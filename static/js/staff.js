async function patchStatus(entryId, status) {
  const res = await fetch(`/api/entries/${entryId}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    alert(data.error || "Action failed.");
    return false;
  }
  return true;
}

async function checkIn(entryId) {
  const res = await fetch(`/api/entries/${entryId}/check-in`, { method: "POST" });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    alert(data.error || "Check-in failed.");
    return false;
  }
  return true;
}

async function updateTable(tableId, status) {
  const res = await fetch(`/api/tables/${tableId}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  return res.ok;
}

function handleActionClick(e) {
  const btn = e.target.closest("[data-action]");
  if (!btn) return;
  const row = btn.closest("[data-id]");
  if (!row) return;

  const entryId = row.dataset.id;
  const action = btn.dataset.action;

  const run = async () => {
    let ok = false;
    if (action === "check-in") ok = await checkIn(entryId);
    else ok = await patchStatus(entryId, action);
    if (ok) location.reload();
  };

  const labels = {
    called: "Call this guest?",
    seated: "Mark as seated?",
    cancelled: "Cancel this entry?",
    "check-in": "Check in and add to queue?",
  };
  if (confirm(labels[action] || "Continue?")) run();
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("staffQueue")?.addEventListener("click", handleActionClick);
  document.getElementById("staffReservations")?.addEventListener("click", handleActionClick);

  document.getElementById("callNextBtn")?.addEventListener("click", async () => {
    const res = await fetch("/api/queue/call-next", { method: "POST" });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      alert(data.error || "No one waiting.");
      return;
    }
    location.reload();
  });

  document.getElementById("tableGrid")?.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-status]");
    if (!btn) return;
    const card = btn.closest("[data-table-id]");
    const tableId = card.dataset.tableId;
    const status = btn.dataset.status;
    if (await updateTable(tableId, status)) location.reload();
  });
});
