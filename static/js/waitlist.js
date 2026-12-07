/*
  Waitlist signup niceties on top of HTMX (the form also works without JavaScript):
  - pre-selects the finish picked in the hero (now or earlier in this visit),
    unless the visitor has already chosen one in the form
  - after HTMX swaps in the result or the errors, moves focus there so
    keyboard and screen reader users hear what happened
*/

const STORAGE_KEY = "k64-finish";

function rememberedFinish() {
  try {
    return sessionStorage.getItem(STORAGE_KEY);
  } catch {
    return null;
  }
}

function preselectFinish(slug) {
  if (!slug) return;
  for (const block of document.querySelectorAll("[data-waitlist]")) {
    const chosen = block.querySelector("[data-finish-choice]:checked");
    if (chosen?.dataset.finishChoice && !chosen.hasAttribute("data-preselected")) continue;

    const match = block.querySelector(`[data-finish-choice="${CSS.escape(slug)}"]`);
    if (!match) continue;
    match.checked = true;
    match.setAttribute("data-preselected", "");
  }
}

// Mark a finish as the visitor's own choice once they click it in the form
document.addEventListener("change", (event) => {
  if (event.target.matches?.("[data-finish-choice]")) {
    document.querySelectorAll("[data-preselected]").forEach((input) => input.removeAttribute("data-preselected"));
  }
});

preselectFinish(rememberedFinish());

// Picking a finish in the hero follows through to the form
document.addEventListener("k64:finish", (event) => preselectFinish(event.detail.slug));

// After a signup attempt: focus the result, or the first field with an error
document.body.addEventListener("htmx:afterSettle", () => {
  const target =
    document.querySelector("[data-waitlist-result]") ??
    document.querySelector('[data-waitlist] [aria-invalid="true"]');
  target?.focus();
});