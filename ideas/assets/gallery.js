// Register every idea here. The folder must contain an index.html.
// hidden: true lässt die Karte aus der Galerie weg, die Seite bleibt per URL erreichbar.
const IDEAS = [
  {
    hidden: true,
    href: "ideas/kanton-karte/index.html",
    section: "jungegruene",
    title: "Kanton-Karte",
    description: "Interaktive Karte «Junge Grüne in deinem Kanton»: Kanton antippen und die Gemeinde-Karte wird automatisch generiert."
  },
  {
    href: "ideas/kandidatinnen-karten/index.html",
    section: "jungegruene",
    title: "Kandidat*innen-Karten",
    description: "Karten-Layout für Kandidat*innen: Portrait, Name und Kurzvorstellung im Pink-Look."
  },
  {
    href: "ideas/fab-maline/index.html",
    section: "jungegruene",
    title: "FAB: Maline Zimmermann",
    description: "Floating Action Button mit Foto: Ein Tipp öffnet Fakten und Themen (natives Popover, ohne JavaScript)."
  },
  {
    href: "ideas/lu-header-footer/index.html",
    section: "jungegruene",
    title: "Design einer möglichen Integration in Webseite"
  },
  {
    href: "ideas/bausteine/index.html",
    section: "jungegruene",
    title: "Bausteine",
    description: "Kartenübersicht aller Design-Elemente aus «6 Bausteine» (als WebP)."
  },
  {
    href: "ideas/malinezimmermann.ch/index.html",
    section: "malinezimmermann.ch",
    title: "Maline Zimmermann",
    description: "Kandidat*innen-Seite: Themen, Über mich, Unterstützen und Kontakt."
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
