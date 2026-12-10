/*
  Loads the lab only if the browser can run it. Imports nothing from Three.js,
  so a missing WebGL or a failed download shows the fallback instead.
*/

import { hasWebGL } from "./support.js";

const container = document.querySelector("[data-lab-stage]");
const fallback = document.querySelector("[data-lab-fallback]");

function showFallback() {
  container.hidden = true;
  fallback.hidden = false;
}

if (!hasWebGL({ allowSoftware: true })) {
  showFallback();
} else {
  import("./lab.js")
    .then(({ startLab }) => startLab(container))
    .catch((error) => {
      console.error("3D failed to load:", error);
      showFallback();
    });
}