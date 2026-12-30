const DEFAULT_IMAGE = "images/default.png";
const PORTRAIT_IMAGE = "images/default.png";

// Wahl-Organ -> Abschnitts-Titel (muss zu tools/build_kandidaten.py passen)
const ELECTION_SLOGANS = {
  "lucerne_executive": "In den Regierungsrat",
  "lucerne_city_legislative": "Für Luzern Stadt in den Kantonsrat",
  "lucerne_country_legislative": "Für Luzern Land in den Kantonsrat",
  "lucerne_sursee_legislative": "Für Sursee in den Kantonsrat"
};
// Anzeigereihenfolge der Wahl-Gruppen
const ELECTION_ORDER = ["lucerne_executive", "lucerne_city_legislative", "lucerne_country_legislative", "lucerne_sursee_legislative"];

// v2: Die Cutouts aus den Wahlzeitung-Sammelbildern sind der Hauptinhalt.
// Pro Wahl-Organ das zum Bezirk passende Cutout-Raster aus output/ zeigen
// (Regierungsrat behält die einzelne Karte von Maline).
const ELECTION_DISTRICT = {
  "lucerne_city_legislative": "LuzernStadt",
  "lucerne_country_legislative": "LuzernLand",
  "lucerne_sursee_legislative": "Sursee"
};

// JSON-Inhalte sind selbst generiert, aber escaper schaden nicht (z.B. & in Namen).
function escapeHtml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function fetchJson(url) {
  return fetch(url, { cache: "no-store" }).then((res) => {
    if (!res.ok) throw new Error(`HTTP ${res.status} für ${url}`);
    return res.json();
  });
}

/* Stern-Burst für das Hover-Popup (12 Zacken) */
function starBurstPoints(spikes, outerR, innerR) {
  const pts = [];
  for (let i = 0; i < spikes * 2; i++) {
    const r = i % 2 === 0 ? outerR : innerR;
    const a = (Math.PI * i) / spikes - Math.PI / 2;
    pts.push((90 + r * Math.cos(a)).toFixed(1) + "," + (90 + r * Math.sin(a)).toFixed(1));
  }
  return pts.join(" ");
}

/* ---------- Tab 1: Kandidat*innen, gruppiert nach Wahl-Organ ---------- */

Promise.all([fetchJson("data/kandidaten.json"), fetchJson("output/manifest.json").catch(() => ({}))])
  .then(([data, manifest]) => {
    const root = document.getElementById("election-sections");
    const groups = Object.create(null);
    for (const election of ELECTION_ORDER) groups[election] = [];
    for (const k of data.candidates) {
      const g = groups[k.candidateFor];
      if (g) {
        g.push(k);
      } else {
        // Nicht verstummen lassen: ein Tippfehler in candidateFor würde sonst unauffällig ins Default-Gruppe rutschen.
        console.warn("Unbekanntes Wahl-Organ «" + k.candidateFor + "» bei " + k.name +
          " – landet vorläufig bei lucerne_country_legislative.");
        groups.lucerne_country_legislative.push(k);
      }
    }

    for (const election of ELECTION_ORDER) {
      const members = groups[election];
      // v2: Sammelbild-Abschnitte auch ohne zugeordnete Kandidat*innen zeigen
      if (members.length === 0 && !ELECTION_DISTRICT[election]) continue;

      const section = document.createElement("section");
      section.className = "election-section election-" + election;

      const heading = document.createElement("h2");
      heading.className = "election-heading";
      const span = document.createElement("span");
      // Überschrift in der Farbe der Personen, wenn die ganze Gruppe dieselbe hat
      // (z. B. Regierungsrat mit einer hervorgehobenen Person -> Pink statt Grün)
      if (members.every((k) => k.highlighted)) {
        heading.style.color = "#e6007e";
      }
      span.textContent = ELECTION_SLOGANS[election] || election;
      // data-text für die schwarze Kontur-Ebene (CSS ::before mit attr(data-text))
      span.setAttribute("data-text", ELECTION_SLOGANS[election] || election);
      heading.appendChild(span);
      section.appendChild(heading);

      // v2: Cutout-Raster des Bezirks als Hauptinhalt (statt Einzelkarten/Sammelbild)
      const district = ELECTION_DISTRICT[election];
      const cutouts = district && manifest[district];
      if (cutouts && cutouts.length) {
        const grid = document.createElement("div");
        grid.className = "cutout-grid";
        for (const file of cutouts) {
          const img = document.createElement("img");
          img.src = "output/" + district + "/" + file;
          img.alt = ELECTION_SLOGANS[election] || election;
          grid.appendChild(img);
        }
        section.appendChild(grid);
        root.appendChild(section);
        continue;
      }

      const cards = document.createElement("div");
      cards.className = "cards";
      const burst = starBurstPoints(12, 88, 62); // identisch für alle Karten, darum einmal berechnen

      for (const k of members) {
        const color = k.highlighted ? "#e6007e" : "#8bc34a";
        const card = document.createElement("div");
        card.className = "card";
        if (k.popup) card.tabIndex = 0;
        // Pro Wort ein span, mit data-text für die schwarze Kontur-Ebene (CSS ::before)
        const nameSpans = k.name.split(" ").map((w) => {
          const e = escapeHtml(w);
          return '<span data-text="' + e + '">' + e + "</span>";
        }).join("");
        card.innerHTML =
          '<img class="portrait" src="' + PORTRAIT_IMAGE + '" alt="Portrait ' + escapeHtml(k.name) + '"' +
          ' onerror="this.onerror=null;this.src=\'' + DEFAULT_IMAGE + '\'">' +
          (k.popup
            ? '<div class="popup">' +
              '<svg viewBox="0 0 180 180" focusable="false">' +
              '<polygon points="' + burst + '" /></svg>' +
              '<span>' + escapeHtml(k.popup) + "</span></div>"
            : "") +
          '<h3 class="candidate-name"' + (k.highlighted ? ' style="color:' + color + '"' : "") + ">" + nameSpans + "</h3>" +
          (k.description ? '<p class="subtitle">' + escapeHtml(k.description) + "</p>" : "");
        cards.appendChild(card);
      }

      section.appendChild(cards);
      root.appendChild(section);
    }
    updateBackground();
  })
  .catch(() => {
    const root = document.getElementById("election-sections");
    root.textContent = "Kandidat*innen konnten nicht geladen werden.";
  });

/* ---------- Tab 2: Karte Luzern (einmalig von der API geholt, persistiert in assets) ---------- */
// Laden, damit die Karte auch nach einem späteren Anzeigen des Tabs gefüllt ist.
if (document.getElementById("panel-karte")) {

fetchJson("assets/gemeinden-lu.json")
  .then((data) => {
    const SVG_NS = "http://www.w3.org/2000/svg";
    const map = document.getElementById("lu-map");
    const status = document.getElementById("lu-status");
    map.setAttribute("viewBox", "0 0 780 " + data.height);
    let selected = null;

    function ringsOf(d) {
      return d.split("Z").map(part => part.trim()).filter(Boolean).map(part => {
        const nums = part.match(/-?\d+(?:\.\d+)?/g).map(Number);
        const pts = [];
        for (let i = 0; i + 1 < nums.length; i += 2) pts.push([nums[i], nums[i + 1]]);
        return pts;
      });
    }

    function ringArea(pts) {
      let a = 0;
      for (let i = 0; i < pts.length; i++) {
        const [x1, y1] = pts[i], [x2, y2] = pts[(i + 1) % pts.length];
        a += x1 * y2 - x2 * y1;
      }
      return Math.abs(a / 2);
    }

    function centroid(pts) {
      let a = 0, cx = 0, cy = 0;
      for (let i = 0; i < pts.length; i++) {
        const [x1, y1] = pts[i], [x2, y2] = pts[(i + 1) % pts.length];
        const cross = x1 * y2 - x2 * y1;
        a += cross;
        cx += (x1 + x2) * cross;
        cy += (y1 + y2) * cross;
      }
      a /= 2;
      return a === 0 ? pts[0] : [cx / (6 * a), cy / (6 * a)];
    }

    function labelPoint(d) {
      // Schwerpunkt des grössten Rings (Hauptfläche der Gemeinde)
      let best = null, bestArea = -1;
      for (const r of ringsOf(d)) {
        const area = ringArea(r);
        if (area > bestArea) { bestArea = area; best = r; }
      }
      return centroid(best);
    }

    for (const f of data.features) {
      // Schwarze Kontur: untere Ebene, nur am Aussenrand sichtbar
      const outline = document.createElementNS(SVG_NS, "path");
      outline.setAttribute("d", f.d);
      outline.setAttribute("class", "outline");
      map.appendChild(outline);
    }

    for (const f of data.features) {
      const p = document.createElementNS(SVG_NS, "path");
      p.setAttribute("d", f.d);
      p.setAttribute("class", "gemeinde");
      p.setAttribute("aria-label", "Gemeinde " + f.name);
      const title = document.createElementNS(SVG_NS, "title");
      title.textContent = f.name;
      p.appendChild(title);

      const pos = labelPoint(f.d);
      const t = document.createElementNS(SVG_NS, "text");
      t.setAttribute("x", pos[0].toFixed(1));
      t.setAttribute("y", pos[1].toFixed(1));
      t.setAttribute("class", "gemeinde-label");
      t.textContent = f.name;

      const grow = (on) => {
        t.classList.toggle("big", on);
        if (on) map.appendChild(t); // Label nach vorne holen, damit es nicht unter Nachbargemeinden verschwindet
      };
      p.addEventListener("mouseenter", () => grow(true));
      p.addEventListener("mouseleave", () => grow(false));
      t.addEventListener("mouseenter", () => grow(true));
      t.addEventListener("mouseleave", () => grow(false));
      p.addEventListener("click", () => {
        if (selected) selected.classList.remove("selected");
        selected = p;
        p.classList.add("selected");
        status.textContent = f.name + (f.bfs ? " (BFS " + f.bfs + ")" : "");
      });
      map.appendChild(p);
      map.appendChild(t);
    }
    status.textContent = data.features.length + " Gemeinden · Kanton Luzern · swissBOUNDARIES3D © swisstopo";
  })
  .catch(() => {
    document.getElementById("lu-status").textContent =
      "Karte konnte nicht geladen werden (assets/gemeinden-lu.json fehlt – tools/fetch_lu_gemeinden.py ausführen).";
  });

}

/* ---------- Hintergrund: Grün bei der Exekutive, Pink bei den Legislative-Blöcken ---------- */

const bgPink = document.querySelector(".bg-pink");

function updateBackground() {
  const second = document.querySelectorAll(".election-section")[1];
  if (!second) { bgPink.style.opacity = "0"; return; }
  // Übergangszone: von kurz vor dem zweiten Abschnitt bis zu dessen Anfang
  const top = second.getBoundingClientRect().top + window.scrollY;
  const start = top - window.innerHeight * 0.8;
  const end = top - window.innerHeight * 0.2;
  const t = Math.min(1, Math.max(0, (window.scrollY - start) / (end - start)));
  bgPink.style.opacity = String(t);
}
window.addEventListener("scroll", updateBackground, { passive: true });
window.addEventListener("resize", updateBackground);
window.addEventListener("load", updateBackground);

/* ---------- Tab-Umschaltung ---------- */
const tabs = [
  { button: document.getElementById("tab-kandidaten"), panel: document.getElementById("panel-kandidaten") },
  { button: document.getElementById("tab-karte"), panel: document.getElementById("panel-karte") }
];
for (const tab of tabs) {
  if (!tab.button || !tab.panel) continue;
  tab.button.addEventListener("click", () => {
    for (const t of tabs) {
      if (!t.button || !t.panel) continue;
      const active = t.button === tab.button;
      t.button.classList.toggle("active", active);
      t.button.setAttribute("aria-selected", String(active));
      t.panel.hidden = !active;
    }
  });
}