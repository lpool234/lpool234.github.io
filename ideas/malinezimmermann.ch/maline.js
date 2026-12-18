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
