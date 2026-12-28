// Karten werden aus dieser Liste gerendert (ein Eintrag pro WebP in images/).
const ELEMENTS = [
{js_entries}
];

const grid = document.getElementById("grid");
for (const el of ELEMENTS) {{
  const card = document.createElement("article");
  card.className = "card";
  const thumb = document.createElement("div");
  thumb.className = "thumb";
  const img = document.createElement("img");
  img.src = el.src;
  img.alt = el.label;
  img.loading = "lazy";
  thumb.appendChild(img);
  const h2 = document.createElement("h2");
  h2.textContent = el.label;
  card.appendChild(thumb);
  card.appendChild(h2);
  grid.appendChild(card);
}}
