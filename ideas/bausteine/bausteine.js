// Karten werden aus dieser Liste gerendert (ein Eintrag pro WebP in images/).
const ELEMENTS = [
  { src: "images/260918_Pixel_LuzernLand_white.webp", label: "Pixel LuzernLand (white)" },
  { src: "images/261025_Karte_LuzernStadt_White.webp", label: "261025 Karte LuzernStadt White" },
  { src: "images/261025_Karte_Sursee_White.webp", label: "261025 Karte Sursee White" },
  { src: "images/261204_LuzernKarte.webp", label: "261204 LuzernKarte" },
  { src: "images/261226_Herz_green.webp", label: "Herz (green)" },
  { src: "images/261226_Herz_pink.webp", label: "Herz (pink)" },
  { src: "images/261226_IG_Post_green.webp", label: "IG Post (green)" },
  { src: "images/261226_IG_Post_pink.webp", label: "IG Post (pink)" },
  { src: "images/261226_IG_Reel_green.webp", label: "IG Reel (green)" },
  { src: "images/261226_IG_Reel_pink.webp", label: "IG Reel (pink)" },
  { src: "images/261226_IG_square_green.webp", label: "IG square (green)" },
  { src: "images/261226_IG_square_pink.webp", label: "IG square (pink)" },
  { src: "images/261226_IN%20DEN%20KANTONSRAT_green.webp", label: "IN DEN KANTONSRAT (green)" },
  { src: "images/261226_IN%20DEN%20KANTONSRAT_pink.webp", label: "IN DEN KANTONSRAT (pink)" },
  { src: "images/261226_IN%20DEN%20REGIERUNGSRAT_green.webp", label: "IN DEN REGIERUNGSRAT (green)" },
  { src: "images/261226_IN%20DEN%20REGIERUNGSRAT_pink.webp", label: "IN DEN REGIERUNGSRAT (pink)" },
  { src: "images/261226_JETZT%20WÄHLEN!_green.webp", label: "JETZT WÄHLEN! (green)" },
  { src: "images/261226_JETZT%20WÄHLEN!_pink.webp", label: "JETZT WÄHLEN! (pink)" },
  { src: "images/261226_JETZT%20WÄHLEN_green.webp", label: "JETZT WÄHLEN (green)" },
  { src: "images/261226_JETZT%20WÄHLEN_pink.webp", label: "JETZT WÄHLEN (pink)" },
  { src: "images/261226_JUNGE%20GRÜNE%20WÄHLEN!_green.webp", label: "JUNGE GRÜNE WÄHLEN! (green)" },
  { src: "images/261226_JUNGE%20GRÜNE%20WÄHLEN!_pink.webp", label: "JUNGE GRÜNE WÄHLEN! (pink)" },
  { src: "images/261226_Liste13_green.webp", label: "Liste13 (green)" },
  { src: "images/261226_Liste13_pink.webp", label: "Liste13 (pink)" },
  { src: "images/261227_Wahlzeitung_LuzernLand_K%C3%B6pfeNamen.webp", label: "Wahlzeitung LuzernLand KöpfeNamen" },
  { src: "images/261227_Wahlzeitung_LuzernLand_K%C3%B6pfeNamen2.webp", label: "Wahlzeitung LuzernLand KöpfeNamen2" },
  { src: "images/261227_Wahlzeitung_LuzernStadt_K%C3%B6pfeNamen.webp", label: "Wahlzeitung LuzernStadt KöpfeNamen" },
  { src: "images/261227_Wahlzeitung_LuzernStadt_K%C3%B6pfeNamen2.webp", label: "Wahlzeitung LuzernStadt KöpfeNamen2" },
  { src: "images/261227_Wahlzeitung_Sursee_K%C3%B6pfeNamen.webp", label: "Wahlzeitung Sursee KöpfeNamen" },
  { src: "images/261227_Wahlzeitung_Sursee_K%C3%B6pfeNamen2.webp", label: "Wahlzeitung Sursee KöpfeNamen2" }
];

const grid = document.getElementById("grid");
for (const el of ELEMENTS) {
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
}
