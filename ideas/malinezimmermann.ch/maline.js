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
