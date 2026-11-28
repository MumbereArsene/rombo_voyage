document.addEventListener("DOMContentLoaded", () => {
  // Seat selection + live total
  document.querySelectorAll("[data-seat-form]").forEach((form) => {
    const hidden = form.querySelector("[name='seats']");
    const unit = Number(form.dataset.unitPrice || 0);
    const totalEl = document.querySelector("[data-total-price]");
    const countEl = document.querySelector("[data-seat-count]");
    const labelEl = document.querySelector("[data-price-label]");
    const selected = new Set((hidden?.value || "").split(",").filter(Boolean));

    const syncPanel = () => {
      const n = selected.size;
      if (countEl) countEl.textContent = String(n);
      if (totalEl) totalEl.textContent = String(n > 0 ? unit * n : unit);
      if (labelEl) labelEl.textContent = n > 1 ? "total" : n === 1 ? "total" : "/ place";
    };

    form.querySelectorAll(".seat.available").forEach((el) => {
      if (selected.has(el.dataset.seat)) el.classList.add("selected");
      el.addEventListener("click", () => {
        const num = el.dataset.seat;
        if (selected.has(num)) {
          selected.delete(num);
          el.classList.remove("selected");
        } else {
          selected.add(num);
          el.classList.add("selected");
        }
        if (hidden) hidden.value = Array.from(selected).join(",");
        syncPanel();
      });
    });
    syncPanel();
  });

  // Booking widget: swap + round trip
  document.querySelectorAll("[data-booking-widget]").forEach((widget) => {
    const origin = widget.querySelector("[data-origin]");
    const destination = widget.querySelector("[data-destination]");
    const returnWrap = widget.querySelector("[data-return-wrap]");
    const returnInput = widget.querySelector("#bw-return");
    const tripSelect = widget.querySelector("[data-trip-type-select]");

    const syncReturn = () => {
      const round =
        tripSelect?.value === "round_trip" ||
        widget.querySelector('[data-trip-type][value="round_trip"]')?.checked;
      if (returnWrap) returnWrap.hidden = !round;
      if (returnInput) returnInput.required = !!round;
      widget.querySelectorAll("[data-trip-type]").forEach((radio) => {
        radio.checked = radio.value === (round ? "round_trip" : "one_way");
      });
    };

    widget.querySelector("[data-swap]")?.addEventListener("click", () => {
      const a = origin.value;
      origin.value = destination.value;
      destination.value = a;
    });

    tripSelect?.addEventListener("change", syncReturn);
    widget.querySelectorAll("[data-trip-type]").forEach((radio) => {
      radio.addEventListener("change", syncReturn);
    });
    syncReturn();
  });

  // Mobile filters drawer
  const panel = document.querySelector("[data-filters-panel]");
  const backdrop = document.querySelector("[data-filters-backdrop]");
  const toggle = document.querySelector("[data-filters-toggle]");
  const closeFilters = () => {
    panel?.classList.remove("is-open");
    backdrop?.classList.remove("is-open");
    if (backdrop) backdrop.hidden = true;
  };
  toggle?.addEventListener("click", () => {
    panel?.classList.add("is-open");
    if (backdrop) {
      backdrop.hidden = false;
      backdrop.classList.add("is-open");
    }
  });
  backdrop?.addEventListener("click", closeFilters);
});
