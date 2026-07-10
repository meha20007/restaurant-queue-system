/**
 * Live queue board — polls /api/queue every 10 seconds.
 */

const POLL_INTERVAL = 10000;

function statusLabel(status) {
  const labels = {
    waiting: "Waiting",
    called: "Table Ready — Please Come!",
    scheduled: "Scheduled",
    seated: "Seated",
    cancelled: "Cancelled",
  };
  return labels[status] || status;
}

function renderQueue(data) {
  const stats = data.stats || {};
  const queue = data.queue || [];

  const setStat = (id, val) => {
    const el = document.getElementById(id);
    if (el) el.textContent = val ?? "0";
  };

  setStat("statWaiting", stats.waiting);
  setStat("statCalled", stats.called);
  setStat("statSeated", stats.seated_today);
  setStat("statScheduled", stats.scheduled);

  const list = document.getElementById("queueList");
  if (!list) return;

  if (!queue.length) {
    list.innerHTML = `
      <div class="queue-empty">
        <p>No one is waiting right now.</p>
        <p style="margin-top: 0.5rem;">Be the first — <a href="/reserve">join the queue</a>.</p>
      </div>`;
    return;
  }

  list.innerHTML = queue
    .map(
      (item) => `
    <article class="queue-item ${item.status === "called" ? "is-called" : ""}">
      <div class="queue-position">${item.position}</div>
      <div class="queue-item-info">
        <h3>Party of ${item.party_size}</h3>
        <p>Token ${item.token} · ~${item.estimated_wait} min wait</p>
      </div>
      <span class="status-badge ${item.status}">${statusLabel(item.status)}</span>
    </article>`
    )
    .join("");
}

async function fetchQueue() {
  try {
    const res = await fetch("/api/queue");
    if (!res.ok) throw new Error("Failed to load queue");
    const data = await res.json();
    renderQueue(data);
  } catch {
    const list = document.getElementById("queueList");
    if (list) {
      list.innerHTML = `<div class="queue-empty">Could not load queue. Retrying...</div>`;
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  fetchQueue();
  setInterval(fetchQueue, POLL_INTERVAL);
});
