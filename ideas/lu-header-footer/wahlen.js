const toggles = document.querySelectorAll(".nav-toggle");
const flyouts = document.querySelectorAll(".flyout");

function closeFlyouts() {
  flyouts.forEach((flyout) => {
    flyout.hidden = true;
  });
  toggles.forEach((toggle) => {
    toggle.setAttribute("aria-expanded", "false");
  });
}

toggles.forEach((toggle) => {
  toggle.addEventListener("click", () => {
    const panel = document.getElementById(toggle.getAttribute("aria-controls"));
    const wasOpen = !panel.hidden;
    closeFlyouts();
    if (!wasOpen) {
      panel.hidden = false;
      toggle.setAttribute("aria-expanded", "true");
    }
  });
});

document.addEventListener("click", (event) => {
  if (event.target.closest(".flyout") || event.target.closest(".nav-toggle")) return;
  closeFlyouts();
});

document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  const openToggle = document.querySelector('.nav-toggle[aria-expanded="true"]');
  closeFlyouts();
  if (openToggle) openToggle.focus();
});

const wahlenContent = document.getElementById("wahlen-content");
const kantonsratLink = document.getElementById("kantonsrat-link");
const kandidatenView = document.getElementById("kandidaten-view");

kantonsratLink.addEventListener("click", (event) => {
  event.preventDefault();
  if (!kandidatenView.getAttribute("src")) {
    kandidatenView.setAttribute("src", kandidatenView.getAttribute("data-src"));
  }
  wahlenContent.hidden = true;
  kandidatenView.hidden = false;
  kandidatenView.focus();
  window.scrollTo(0, 0);
});
