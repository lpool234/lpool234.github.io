document.getElementById("jahr").textContent = new Date().getFullYear();

// Unterstützer*innen-Liste: Live-Filter + Zähler
const sSearch = document.getElementById("s-search");
const sList = document.getElementById("s-list");
const sCount = document.getElementById("s-count");

if (sSearch && sList && sCount) {
  const people = sList.querySelectorAll(".s-person");
  sCount.textContent = people.length;

  sSearch.addEventListener("input", () => {
    const query = sSearch.value.trim().toLowerCase();
    let visible = 0;

    people.forEach((person) => {
      const show = person.textContent.toLowerCase().includes(query);
      person.style.display = show ? "" : "none";
      if (show) visible += 1;
    });

    sCount.textContent = visible;
    sList.querySelectorAll(".s-group").forEach((group) => {
      const anyVisible = Array.from(group.querySelectorAll(".s-person"))
        .some((person) => person.style.display !== "none");
      group.style.display = anyVisible ? "" : "none";
    });
  });
}

// Mobiles Overlay-Menü
const burger = document.getElementById("burger");
const overlay = document.getElementById("menu-overlay");
const menuClose = document.getElementById("menu-close");
if (burger && overlay && menuClose) {
  const setOpen = (open) => {
    overlay.hidden = !open;
    burger.setAttribute("aria-expanded", String(open));
    burger.setAttribute("aria-label", open ? "Menü schliessen" : "Menü öffnen");
    document.body.style.overflow = open ? "hidden" : "";
  };
  burger.addEventListener("click", () => setOpen(overlay.hidden));
  menuClose.addEventListener("click", () => setOpen(false));
  overlay.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => setOpen(false)));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") setOpen(false); });
}

// QR-Code: Klick toggelt Vergrösserung (Touch-Geräte ohne Hover)
const qr = document.querySelector(".spende img.qr");
if (qr) {
  qr.addEventListener("click", () => qr.classList.toggle("zoomed"));
}

// Kopier-Buttons in der Spenden-Tabelle: Zeilentext in die Zwischenablage
for (const btn of document.querySelectorAll(".copy-btn")) {
  btn.addEventListener("click", async () => {
    const text = btn.parentElement.firstChild.textContent.trim();
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      // Fallback für nicht-sichere Kontexte
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
    }
    btn.classList.add("copied");
    setTimeout(() => btn.classList.remove("copied"), 1200);
  });
}

// Test: Pink-Verlauf ab #unterstuetzen einblenden (wie Kandidat*innen-Karten)
const bgPink = document.querySelector(".bg-pink");
function updateScrollBg() {
  if (!bgPink) return;
  const target = document.getElementById("unterstuetzen");
  if (!target) { bgPink.style.opacity = "0"; return; }
  const top = target.getBoundingClientRect().top + window.scrollY;
  const start = top - window.innerHeight * 0.8;
  const end = top - window.innerHeight * 0.2;
  const t = Math.min(1, Math.max(0, (window.scrollY - start) / (end - start)));
  bgPink.style.opacity = String(t);
  // Textfarbe mit dem Hintergrund koppeln: schwarz auf grün, weiss auf pink
  document.body.classList.toggle("on-pink", t >= 0.5);
}
window.addEventListener("scroll", updateScrollBg, { passive: true });
window.addEventListener("resize", updateScrollBg);
window.addEventListener("load", updateScrollBg);
