// Register every idea here. The folder must contain an index.html.
// hidden: true lässt die Karte aus der Galerie weg, die Seite bleibt per URL erreichbar.
//
// Ausgelagerte Ideen (eigene Repos):
// - lokal (serve.py mappt die Schwestern-Repos auf /malinezimmermann.ch/ und /jglu27.ch/) → relative Links
// - auf GitHub Pages → absolute Projekt-URLs der jeweiligen Repos
const ON_GITHUB_PAGES = location.hostname === "lpool234.github.io";
const MALINE_BASE = ON_GITHUB_PAGES
  ? "https://lpool234.github.io/malinezimmermann.ch/"
  : "malinezimmermann.ch/";
const JGLU27_BASE = ON_GITHUB_PAGES
  ? "https://lpool234.github.io/jglu27.ch/"
  : "jglu27.ch/";

const IDEAS = [
  {
    href: JGLU27_BASE + "lu-header-footer/wahlen.html",
    section: "jungegruene",
    title: "Wahlen-Seite (lu-header-footer)",
    description: "Design einer möglichen Integration in die Webseite: Wahlen-Seite mit Regierungsrat/Kantonsrat-Karten (Repo jglu27.ch)."
  },
  {
    href: JGLU27_BASE + "kandidatinnen-karten/index.html",
    section: "jungegruene",
    title: "Kandidat*innen-Karten",
    description: "Karten-Layout für Kandidat*innen: Portrait, Name und Kurzvorstellung im Pink-Look (Repo jglu27.ch)."
  },
  {
    href: JGLU27_BASE + "kandidatinnen-karten-v2/index.html",
    section: "jungegruene",
    title: "Kandidat*innen-Karten v2",
    description: "Wie Kandidat*innen-Karten, aber mit den neuen Kontur-Cutouts pro Bezirk (Repo jglu27.ch)."
  },
  {
    hidden: true,
    href: "ideas/kanton-karte/index.html",
    section: "jungegruene",
    title: "Kanton-Karte",
    description: "Interaktive Karte «Junge Grüne in deinem Kanton»: Kanton antippen und die Gemeinde-Karte wird automatisch generiert."
  },
  {
    href: "ideas/fab-maline/index.html",
    section: "jungegruene",
    title: "FAB: Maline Zimmermann",
    description: "Floating Action Button mit Foto: Ein Tipp öffnet Fakten und Themen (natives Popover, ohne JavaScript)."
  },
  {
    href: "ideas/bausteine/index.html",
    section: "jungegruene",
    title: "Bausteine",
    description: "Kartenübersicht aller Design-Elemente aus «6 Bausteine» (als WebP)."
  },
  {
    href: "ideas/limesurvey/index.html",
    section: "jungegruene",
    title: "LimeSurvey Test-Clients",
    description: "Test-Clients für das JgLuPledgeApi-Plugin: Umfrage-Daten per API abrufen (JSON/XLS)."
  },
  {
    href: MALINE_BASE,
    section: "malinezimmermann.ch",
    title: "Maline Zimmermann",
    description: "Kandidat*innen-Seite: Themen, Über mich, Unterstützen und Kontakt (eigenes Repo malinezimmermann.ch)."
  }
];

for (const idea of IDEAS) {
  if (idea.hidden) continue;
  const grid = document.getElementById("grid-" + idea.section) ||
    document.getElementById("grid-jungegruene");
  const card = document.createElement("a");
  card.className = "card";
  card.href = idea.href;
  const title = document.createElement("h3");
  title.textContent = idea.title;
  card.appendChild(title);
  if (idea.description) {
    const description = document.createElement("p");
    description.textContent = idea.description;
    card.appendChild(description);
  }
  grid.appendChild(card);
}
