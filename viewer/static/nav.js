// Trip pages: phone day strip, phone menu, and the place-details panel.
(() => {
  // Bring the current day (or today) into view in the phone day strip.
  const strip = document.querySelector(".index .days");
  if (strip && strip.scrollWidth > strip.clientWidth) {
    const target = strip.querySelector(".row.on") || strip.querySelector(".row.today");
    if (target) {
      const item = target.closest("li");
      strip.scrollLeft = item.offsetLeft - (strip.clientWidth - item.offsetWidth) / 2;
    }
  }

  // Phone menu (overview + plan documents) behind the menu button.
  const menuBtn = document.getElementById("menubtn");
  const menu = document.getElementById("tripmenu");
  const setMenu = (open) => {
    if (!menu) return;
    menu.hidden = !open;
    menuBtn.setAttribute("aria-expanded", String(open));
    document.body.classList.toggle("menu-open", open);
  };
  menuBtn && menuBtn.addEventListener("click", () => setMenu(menu.hidden));
  document.addEventListener("click", (e) => {
    if (menu && !menu.hidden && !menu.contains(e.target) && !menuBtn.contains(e.target)) setMenu(false);
  });

  // Place panel: opened by #place=<id>, so Back closes it and the link can be shared.
  const panel = document.getElementById("placepanel");
  const body = document.getElementById("pp-body");
  let openedHere = false;
  let lastFocus = null;

  async function openPlace(id) {
    const r = await fetch(panel.dataset.url.replace("__ID__", encodeURIComponent(id)));
    if (!r.ok) { closePlace(); return; }
    body.innerHTML = await r.text();
    body.scrollTop = 0;
    if (panel.hidden) lastFocus = document.activeElement;
    panel.hidden = false;
    document.body.classList.add("place-open");
    panel.querySelector(".pp-close").focus({ preventScroll: true });
  }
  function closePlace() {
    if (!panel || panel.hidden) return;
    panel.hidden = true;
    document.body.classList.remove("place-open");
    lastFocus && lastFocus.focus && lastFocus.focus({ preventScroll: true });
  }
  function sync() {
    const m = location.hash.match(/^#place=([\w-]+)$/);
    if (m) openPlace(m[1]); else closePlace();
  }
  function dismiss() {
    if (openedHere) { openedHere = false; history.back(); return; }
    history.replaceState(null, "", location.pathname + location.search);
    closePlace();
  }
  if (panel) {
    document.addEventListener("click", (e) => {
      const name = e.target.closest(".pname[data-place]");
      if (name) { openedHere = true; location.hash = "place=" + name.dataset.place; return; }
      const link = e.target.closest('a[href^="#place="]');
      if (link) { openedHere = true; return; }
      const show = e.target.closest(".pshow");
      if (show && window.showStop) {
        const id = show.dataset.stop;
        dismiss();
        setTimeout(() => window.showStop(id), 80);
      }
    });
    panel.querySelector(".pp-close").addEventListener("click", dismiss);
    window.addEventListener("hashchange", sync);
    sync();
  }
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    if (panel && !panel.hidden) dismiss();
    else if (menu && !menu.hidden) { setMenu(false); menuBtn.focus(); }
  });
})();
