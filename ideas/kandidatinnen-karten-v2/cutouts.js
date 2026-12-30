// v2: Rendert die Cutouts aus output/ (Manifest von tools/cutout_wahlzeitung.py)
fetch("output/manifest.json", { cache: "no-store" })
  .then((res) => res.json())
  .then((manifest) => {
    const root = document.getElementById("cutout-groups");
    if (!root) return;
    for (const [bezirk, files] of Object.entries(manifest)) {
      const group = document.createElement("div");
      group.className = "cutout-group";
      const h3 = document.createElement("h3");
      h3.textContent = bezirk;
      group.appendChild(h3);
      const grid = document.createElement("div");
      grid.className = "cutout-grid";
      for (const file of files) {
        const img = document.createElement("img");
        img.src = "output/" + bezirk + "/" + file;
        img.alt = bezirk + " " + file;
        img.loading = "lazy";
        grid.appendChild(img);
      }
      group.appendChild(grid);
      root.appendChild(group);
    }
  })
  .catch(() => {});
