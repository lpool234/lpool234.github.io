// Register every idea here. The folder must contain an index.html.
// hidden: true lässt die Karte aus der Galerie weg, die Seite bleibt per URL erreichbar.
const IDEAS = [
  {
    hidden: true,
    href: "kanton-karte/index.html",
    section: "jungegruene",
    title: "Kanton-Karte",
    description: "Interaktive Karte «Junge Grüne in deinem Kanton»: Kanton antippen und die Gemeinde-Karte wird automatisch generiert."
  },
  {
    href: "kandidatinnen-karten/index.html",
    section: "jungegruene",
    title: "Kandidat*innen-Karten",
    description: "Karten-Layout für Kandidat*innen: Portrait, Name und Kurzvorstellung im Pink-Look."
  },
  {
    href: "kandidatinnen-karten-v2/index.html",
    section: "jungegruene",
    title: "Kandidat*innen-Karten v2",
    description: "Wie Kandidat*innen-Karten, aber mit den neuen Kontur-PNGs aus «6 Bausteine» (inkl. Sursee). Gleiche Daten, wird später vereinheitlicht."
  },
  {
    href: "fab-maline/index.html",
    section: "jungegruene",
    title: "FAB: Maline Zimmermann",
    description: "Floating Action Button mit Foto: Ein Tipp öffnet Fakten und Themen (natives Popover, ohne JavaScript)."
  },
  {
    href: "lu-header-footer/index.html",
    section: "jungegruene",
    title: "Design einer möglichen Integration in Webseite"
  },
  {
    href: "bausteine/index.html",
    section: "jungegruene",
    title: "Bausteine",
    description: "Kartenübersicht aller Design-Elemente aus «6 Bausteine» (als WebP)."
  },
  {
    href: "limesurvey/index.html",
    section: "jungegruene",
    title: "LimeSurvey Test-Clients",
    description: "Test-Clients für das JgLuPledgeApi-Plugin: Umfrage-Daten per API abrufen (JSON/XLS)."
  },
  {
    href: "../index.html",
    section: "malinezimmermann.ch",
    title: "Maline Zimmermann",
    description: "Kandidat*innen-Seite (Root der Site): Themen, Über mich, Unterstützen und Kontakt."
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
