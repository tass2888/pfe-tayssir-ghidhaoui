/* ==========================================================================
   PFE defence deck — navigation, overview, speaker notes, print helpers
   ========================================================================== */

(function () {
  "use strict";

  const slides = Array.from(document.querySelectorAll(".slide"));
  const total = slides.length;
  const stage = document.getElementById("stage");
  const progressBar = document.getElementById("progressBar");
  const hudCount = document.getElementById("hudCount");
  const hudSection = document.getElementById("hudSection");
  const btnPrev = document.getElementById("btnPrev");
  const btnNext = document.getElementById("btnNext");
  const btnOverview = document.getElementById("btnOverview");
  const btnNotes = document.getElementById("btnNotes");
  const btnFull = document.getElementById("btnFull");
  const overlay = document.getElementById("overlay");
  const overviewGrid = document.getElementById("overviewGrid");
  const btnCloseOverview = document.getElementById("btnCloseOverview");
  const notesDrawer = document.getElementById("notesDrawer");
  const notesTitle = document.getElementById("notesTitle");
  const notesBody = document.getElementById("notesBody");
  const btnCloseNotes = document.getElementById("btnCloseNotes");
  const STORAGE_KEY = "pfe-html-checklist-v1";

  let current = 0;
  let lastFocus = null;

  /* ---------------------------------------------------------------- scale */

  function fitStage() {
    const availableWidth = window.innerWidth - 48;
    const availableHeight = window.innerHeight - 92;
    const scale = Math.min(availableWidth / 1280, availableHeight / 720, 2.4);
    document.documentElement.style.setProperty("--scale", Math.max(scale, 0.2).toFixed(4));
  }

  /* ------------------------------------------------------------ navigation */

  function pad(number) {
    return String(number).padStart(2, "0");
  }

  function slideNotes(index) {
    const node = slides[index].querySelector(".slide-notes");
    return node ? node.innerHTML : "<p>No speaker notes for this slide.</p>";
  }

  function updateHud() {
    hudCount.textContent = pad(current + 1) + " / " + pad(total);
    hudSection.textContent = slides[current].dataset.section || "";
    progressBar.style.width = ((current + 1) / total) * 100 + "%";
    btnPrev.disabled = current === 0;
    btnNext.disabled = current === total - 1;

    const notes = slides[current].querySelector(".slide-notes");
    notesTitle.textContent = slides[current].dataset.title || "Slide " + (current + 1);
    notesBody.innerHTML = notes ? notes.innerHTML : "<p>No speaker notes for this slide.</p>";

    Array.from(overviewGrid.children).forEach(function (thumb, index) {
      thumb.classList.toggle("is-current", index === current);
      thumb.setAttribute("aria-current", index === current ? "true" : "false");
    });
  }

  function goTo(index, options) {
    const opts = options || {};
    const next = Math.max(0, Math.min(total - 1, index));
    if (next === current && !opts.force) {
      updateHud();
      return;
    }

    slides.forEach(function (slide, i) {
      const active = i === next;
      slide.classList.toggle("is-active", active);
      slide.classList.toggle("is-prev", i < next);
      slide.setAttribute("aria-hidden", active ? "false" : "true");
    });

    current = next;
    updateHud();

    if (opts.updateHash !== false) {
      try {
        history.replaceState(null, "", "#slide-" + (current + 1));
      } catch (error) {
        /* Some file:// contexts block history updates; navigation still works. */
      }
    }
  }

  function nextSlide() { goTo(current + 1); }
  function prevSlide() { goTo(current - 1); }

  /* -------------------------------------------------------------- overview */

  function buildOverview() {
    slides.forEach(function (slide, index) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "thumb";
      button.setAttribute("aria-label", "Go to slide " + (index + 1) + ": " + (slide.dataset.title || ""));

      const num = document.createElement("span");
      num.className = "thumb__num";
      num.textContent = pad(index + 1);

      const section = document.createElement("span");
      section.className = "thumb__section";
      section.textContent = slide.dataset.section || "";

      const title = document.createElement("span");
      title.className = "thumb__title";
      title.textContent = slide.dataset.title || "Slide " + (index + 1);

      button.append(num, section, title);
      button.addEventListener("click", function () {
        closeOverview(false);
        goTo(index);
        btnOverview.focus();
      });
      overviewGrid.appendChild(button);
    });
  }

  function setBackgroundInert(isInert) {
    ["viewport", "main"].forEach(function (id) {
      const node = document.getElementById(id);
      if (node) { node.inert = isInert; }
    });
    const hud = document.querySelector(".hud");
    const utility = document.querySelector(".utility");
    if (hud) { hud.inert = isInert; }
    if (utility) { utility.inert = isInert; }
  }

  function openOverview() {
    lastFocus = document.activeElement;
    overlay.classList.add("is-open");
    overlay.setAttribute("aria-hidden", "false");
    btnOverview.setAttribute("aria-expanded", "true");
    setBackgroundInert(true);
    const currentThumb = overviewGrid.children[current];
    if (currentThumb) { currentThumb.scrollIntoView({ block: "nearest" }); currentThumb.focus(); }
  }

  function closeOverview(restoreFocus) {
    overlay.classList.remove("is-open");
    overlay.setAttribute("aria-hidden", "true");
    btnOverview.setAttribute("aria-expanded", "false");
    setBackgroundInert(false);
    if (restoreFocus !== false && lastFocus) { lastFocus.focus(); }
  }

  /* ---------------------------------------------------------------- notes */

  function toggleNotes(force) {
    const willOpen = typeof force === "boolean" ? force : !notesDrawer.classList.contains("is-open");
    notesDrawer.classList.toggle("is-open", willOpen);
    notesDrawer.setAttribute("aria-hidden", willOpen ? "false" : "true");
    notesDrawer.inert = !willOpen;
    btnNotes.setAttribute("aria-pressed", willOpen ? "true" : "false");
    if (willOpen) {
      notesBody.scrollTop = 0;
      btnCloseNotes.focus();
    } else if (notesDrawer.contains(document.activeElement)) {
      btnNotes.focus();
    }
  }

  /* ----------------------------------------------------------- fullscreen */

  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      const request = document.documentElement.requestFullscreen;
      if (request) { request.call(document.documentElement).catch(function () {}); }
    } else if (document.exitFullscreen) {
      document.exitFullscreen().catch(function () {});
    }
  }

  /* ------------------------------------------------------------- keyboard */

  function isTypingTarget(target) {
    if (!target || typeof target.closest !== "function") { return false; }
    return Boolean(target.closest("input, textarea, select, [contenteditable='true']"));
  }

  function trapFocus(container, event) {
    const focusables = Array.from(
      container.querySelectorAll("button:not([disabled]), [href], input:not([disabled]), [tabindex]:not([tabindex='-1'])")
    ).filter(function (element) { return element.offsetParent !== null; });
    if (!focusables.length) { return; }
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  function onKeydown(event) {
    const key = event.key;

    if (key === "Escape") {
      if (overlay.classList.contains("is-open")) { closeOverview(); event.preventDefault(); return; }
      if (notesDrawer.classList.contains("is-open")) { toggleNotes(false); btnNotes.focus(); event.preventDefault(); return; }
      return;
    }

    if (overlay.classList.contains("is-open")) { return; }
    if (isTypingTarget(event.target)) { return; }

    switch (key) {
      case "ArrowRight":
      case "ArrowDown":
      case "PageDown":
      case " ":
        event.preventDefault();
        nextSlide();
        break;
      case "ArrowLeft":
      case "ArrowUp":
      case "PageUp":
        event.preventDefault();
        prevSlide();
        break;
      case "Home":
        event.preventDefault();
        goTo(0);
        break;
      case "End":
        event.preventDefault();
        goTo(total - 1);
        break;
      case "o":
      case "O":
        event.preventDefault();
        openOverview();
        break;
      case "n":
      case "N":
        event.preventDefault();
        toggleNotes();
        break;
      case "f":
      case "F":
        event.preventDefault();
        toggleFullscreen();
        break;
      case "p":
      case "P":
        event.preventDefault();
        window.print();
        break;
      default:
        break;
    }
  }

  /* ---------------------------------------------------------------- swipe */

  let touchStartX = 0;
  let touchStartY = 0;

  function onPointerDown(event) {
    if (event.pointerType === "mouse") { return; }
    touchStartX = event.clientX;
    touchStartY = event.clientY;
  }

  function onPointerUp(event) {
    if (event.pointerType === "mouse") { return; }
    const dx = event.clientX - touchStartX;
    const dy = event.clientY - touchStartY;
    if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.4) {
      if (dx < 0) { nextSlide(); } else { prevSlide(); }
    }
  }

  /* ---------------------------------------------------------- persistent checklist */

  function readChecklist() {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (error) {
      return {};
    }
  }

  function wireChecklist() {
    const inputs = Array.from(document.querySelectorAll(".check input[data-key]"));
    const saved = readChecklist();

    inputs.forEach(function (input) {
      if (saved[input.dataset.key]) { input.checked = true; }
      input.addEventListener("change", function () {
        const state = readChecklist();
        state[input.dataset.key] = input.checked;
        try { window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (error) { /* storage may be unavailable */ }
      });
    });
  }

  /* ----------------------------------------------------------------- init */

  function init() {
    buildOverview();
    wireChecklist();
    fitStage();

    slides.forEach(function (slide, index) {
      const number = slide.querySelector(".slide__num");
      if (number) { number.textContent = pad(index + 1) + " / " + pad(total); }
    });

    const hashMatch = window.location.hash.match(/^#slide-(\d+)$/);
    const initial = hashMatch ? Number(hashMatch[1]) - 1 : 0;
    goTo(initial, { updateHash: false, force: true });

    btnPrev.addEventListener("click", prevSlide);
    btnNext.addEventListener("click", nextSlide);
    btnOverview.addEventListener("click", openOverview);
    btnCloseOverview.addEventListener("click", function () { closeOverview(); });
    btnNotes.addEventListener("click", function () { toggleNotes(); });
    btnCloseNotes.addEventListener("click", function () { toggleNotes(false); btnNotes.focus(); });
    btnFull.addEventListener("click", toggleFullscreen);

    overlay.addEventListener("click", function (event) {
      if (event.target === overlay) { closeOverview(); }
    });

    window.addEventListener("keydown", onKeydown);
    window.addEventListener("resize", fitStage);
    window.addEventListener("orientationchange", fitStage);
    window.addEventListener("hashchange", function () {
      const match = window.location.hash.match(/^#slide-(\d+)$/);
      if (match) { goTo(Number(match[1]) - 1, { updateHash: false }); }
    });

    const viewport = document.getElementById("viewport");
    viewport.addEventListener("pointerdown", onPointerDown);
    viewport.addEventListener("pointerup", onPointerUp);

    // Keep the deck usable if the window is resized by a projector.
    if (window.ResizeObserver) {
      new ResizeObserver(fitStage).observe(document.documentElement);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
