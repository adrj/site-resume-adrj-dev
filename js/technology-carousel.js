(() => {
  const carousel = document.querySelector("[data-technology-carousel]");
  if (!carousel) return;

  const viewport = carousel.querySelector("[data-carousel-viewport]");
  const track = carousel.querySelector("[data-carousel-track]");
  const list = track?.querySelector("[data-carousel-sequence]");
  const controls = carousel.querySelector("[data-carousel-controls]");
  const toggle = carousel.querySelector('[data-carousel-control="toggle"]');
  const previous = carousel.querySelector('[data-carousel-control="previous"]');
  const next = carousel.querySelector('[data-carousel-control="next"]');
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  if (!viewport || !track || !list || !controls || !toggle || !previous || !next) return;

  let clone = null;
  let loopWidth = 0;
  let offset = 0;
  let lastFrame = 0;
  let frame = 0;
  let focusPaused = false;
  let manualPaused = false;
  let interactionPaused = false;
  const pixelsPerMillisecond = 0.08;

  const isPaused = () => (
    reducedMotion.matches || focusPaused || manualPaused || interactionPaused
  );

  function updateToggle() {
    const paused = manualPaused || interactionPaused || reducedMotion.matches;
    toggle.setAttribute("aria-pressed", String(paused));
    toggle.setAttribute("aria-label", paused ? "Resume automatic movement" : "Pause automatic movement");
    toggle.textContent = paused ? "Play" : "Pause";
  }

  function setOffset(nextOffset) {
    if (!loopWidth) return;
    offset = ((nextOffset % loopWidth) + loopWidth) % loopWidth;
    track.style.transform = `translate3d(${-offset}px, 0, 0)`;
  }

  function animate(timestamp) {
    if (isPaused()) {
      frame = 0;
      lastFrame = 0;
      return;
    }
    if (!lastFrame) lastFrame = timestamp;
    const elapsed = Math.min(timestamp - lastFrame, 64);
    lastFrame = timestamp;
    setOffset(offset + elapsed * pixelsPerMillisecond);
    frame = window.requestAnimationFrame(animate);
  }

  function start() {
    if (frame || isPaused() || !clone || !loopWidth) return;
    lastFrame = performance.now();
    frame = window.requestAnimationFrame(animate);
  }

  function stop() {
    if (frame) window.cancelAnimationFrame(frame);
    frame = 0;
    lastFrame = 0;
  }

  function refresh() {
    if (clone) {
      clone.remove();
      clone = null;
    }
    track.style.transform = "";
    offset = 0;
    loopWidth = 0;
    carousel.classList.add("is-enhanced");

    if (!reducedMotion.matches) {
      clone = list.cloneNode(true);
      clone.setAttribute("aria-hidden", "true");
      clone.querySelectorAll("a, button, input, [tabindex]").forEach((element) => {
        element.setAttribute("tabindex", "-1");
      });
      track.append(clone);
      loopWidth = list.getBoundingClientRect().width + Number.parseFloat(getComputedStyle(track).columnGap || "0");
    }

    controls.hidden = false;
    updateToggle();
    stop();
    start();
  }

  function move(direction) {
    const firstCard = list.querySelector(".technology-group");
    const distance = firstCard
      ? firstCard.getBoundingClientRect().width + Number.parseFloat(getComputedStyle(list).columnGap || "0")
      : 180;

    interactionPaused = true;
    stop();
    if (reducedMotion.matches) {
      viewport.scrollBy({ left: direction * distance, behavior: "smooth" });
    } else {
      setOffset(offset + direction * distance);
    }
    updateToggle();
  }

  toggle.addEventListener("click", () => {
    if (manualPaused || interactionPaused) {
      manualPaused = false;
      interactionPaused = false;
      start();
    } else {
      manualPaused = true;
      stop();
    }
    updateToggle();
  });

  previous.addEventListener("click", () => move(-1));
  next.addEventListener("click", () => move(1));
  carousel.addEventListener("focusin", () => {
    focusPaused = true;
    stop();
  });
  carousel.addEventListener("focusout", (event) => {
    if (carousel.contains(event.relatedTarget)) return;
    focusPaused = false;
    interactionPaused = false;
    updateToggle();
    start();
  });

  reducedMotion.addEventListener("change", refresh);
  window.addEventListener("resize", refresh, { passive: true });
  refresh();
})();
