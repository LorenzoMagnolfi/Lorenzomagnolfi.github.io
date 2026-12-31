// The static HTML includes every paper and summary. Links also work without JS.
(() => {
  const home = document.querySelector("[data-research-path]");
  if (home) {
    const oldSections = ["#working-papers", "#published-papers", "#work-in-progress", "#software"];
    function followOldLink() {
      if (oldSections.includes(location.hash)) {
        location.replace(home.dataset.researchPath + location.hash);
      }
    }
    followOldLink();
    window.addEventListener("hashchange", followOldLink);
  }

  for (const button of document.querySelectorAll(".row-tools button")) {
    const summary = document.getElementById(button.getAttribute("aria-controls"));
    if (!summary) continue;
    summary.hidden = true;
    button.hidden = false;
    button.addEventListener("click", () => {
      summary.hidden = !summary.hidden;
      button.setAttribute("aria-expanded", String(!summary.hidden));
    });
  }

  const navigation = document.querySelector(".categories");
  if (!navigation) return;
  const links = Array.from(navigation.querySelectorAll("a"));

  function selectSection() {
    const active = links.find((link) => link.hash === location.hash) || links[0];
    for (const link of links) {
      const section = document.getElementById(link.hash.slice(1));
      section.hidden = link !== active;
      section.querySelector("h2").classList.add("sr-only");
      if (link === active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  }

  for (const link of links) {
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0)
        return;
      event.preventDefault();
      if (link.hash !== location.hash) history.pushState(null, "", link.hash);
      selectSection();
    });
  }
  selectSection();
  window.addEventListener("popstate", selectSection);
  window.addEventListener("hashchange", selectSection);
})();
