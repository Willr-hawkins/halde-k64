/*
  Moving between pages. Runs in the <head> so it's listening before the page
  is first shown.

  1. View transitions: the CSS turns them on; this only stops an element from
     morphing when it's off-screen on either page (for example the specs
     heading when you leave from the top of the launch page), so nothing flies
     in from outside the window.
  2. Smooth scrolling: switched on only once the page has landed, so arriving
     at /#specs jumps straight there, while the nav links still glide.
*/

function onlyMorphWhatIsVisible() {
  for (const element of document.querySelectorAll("[data-vt]")) {
    const rect = element.getBoundingClientRect();
    const visible = rect.bottom > 0 && rect.top < window.innerHeight;
    element.style.viewTransitionName = visible ? "" : "none";
  }
}

window.addEventListener("pageswap", (event) => {
  if (event.viewTransition) onlyMorphWhatIsVisible();
});

window.addEventListener("pagereveal", (event) => {
  if (event.viewTransition) onlyMorphWhatIsVisible();
});

window.addEventListener("load", () => {
  requestAnimationFrame(() => document.documentElement.setAttribute("data-smooth-scroll", ""));
});