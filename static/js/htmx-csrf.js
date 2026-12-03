/*
  Adds Django's CSRF token to every HTMX request.

  The token is read from <meta name="csrf-token"> in base.html, so no
  Django template tags ever appear in JavaScript.
*/

document.addEventListener("htmx:configRequest", (event) => {
    const meta = document.querySelector('meta[name="csrf-token"]');
  
    if (meta) {
      event.detail.headers["X-CSRFToken"] = meta.content;
    }
  });