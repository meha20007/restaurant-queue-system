document.querySelectorAll(".copy-btn").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const code = btn.dataset.code;
    try {
      await navigator.clipboard.writeText(code);
      btn.textContent = "Copied!";
      setTimeout(() => (btn.textContent = "Copy"), 1500);

      const res = await fetch("/api/coupons/validate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
      });
      const data = await res.json();
      if (data.valid) {
        sessionStorage.setItem("smartqueue_coupon", code);
      }
    } catch (_) {
      btn.textContent = "Copy failed";
      setTimeout(() => (btn.textContent = "Copy"), 1500);
    }
  });
});
