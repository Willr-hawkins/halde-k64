/*
  Dashboard niceties (everything also works without JavaScript):
  - colour fields: the picker and the hex text box stay in step, and the
    finish preview repaints as you type
  - sliders: show their value as you drag
  - after moving an item up or down, keep focus on the button you pressed
*/

const HEX = /^#[0-9a-f]{6}$/i;

// Colour picker <-> hex text box, and the live preview
for (const picker of document.querySelectorAll("[data-colour-picker]")) {
  const text = document.querySelector(`[name="${picker.dataset.colourPicker}"]`);
  if (!text) continue;

  const paint = (value) => {
    if (!HEX.test(value)) return;
    const role = text.dataset.colourField;
    if (role === "body") {
      document.querySelectorAll("[data-poster-body], [data-preview-body]").forEach((shape) => shape.setAttribute("fill", value));
    } else if (role === "logo") {
      document.querySelectorAll("[data-preview-logo]").forEach((shape) => shape.setAttribute("fill", value));
    }
  };

  picker.addEventListener("input", () => {
    text.value = picker.value.toUpperCase();
    paint(picker.value);
  });
  text.addEventListener("input", () => {
    const value = text.value.trim();
    if (HEX.test(value)) picker.value = value.toLowerCase();
    paint(value);
  });
  paint(text.value);
}

// Slider values
for (const output of document.querySelectorAll("[data-range-output]")) {
  const input = document.getElementById(output.htmlFor.value);
  if (!input) continue;
  const show = () => (output.value = Number(input.value).toFixed(2));
  input.addEventListener("input", show);
  show();
}

// Keep focus on the move button after the list is redrawn
document.body.addEventListener("htmx:afterSettle", (event) => {
  if (event.detail.target?.id !== "manage-items") return;
  const direction = event.detail.target.querySelector("[data-moved-direction]")?.dataset.movedDirection;
  const button =
    event.detail.target.querySelector(`[data-focus][data-direction="${direction}"]:not(:disabled)`) ??
    event.detail.target.querySelector("[data-focus]:not(:disabled)");
  button?.focus();
});