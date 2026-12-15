(() => {
  const hero = document.querySelector("#top");
  const button = document.querySelector(".back-to-top");

  if (!hero || !button) return;

  const updateVisibility = () => {
    button.hidden = hero.getBoundingClientRect().bottom > 0;
  };

  window.addEventListener("scroll", updateVisibility, { passive: true });
  window.addEventListener("resize", updateVisibility);
  updateVisibility();
})();
