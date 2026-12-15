(() => {
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const menuToggle = document.querySelector("#mobile-menu-toggle");
  const navigation = document.querySelector("#primary-navigation");

  function initializeProfileDock() {
    const layout = document.querySelector(".portfolio-layout");
    const profile = document.querySelector("#profile-identity");
    const portraitImage = profile?.querySelector(".profile-portrait > img");
    const heroPortraitSrc = portraitImage?.getAttribute("src");
    const dockedPortraitSrc = portraitImage?.dataset.dockedSrc;
    const profileStage = document.querySelector("#profile-stage");
    const profileDock = document.querySelector("#profile-dock");
    const experience = document.querySelector("#experience");
    const desktop = window.matchMedia("(min-width: 801px)");
    const experienceVisibleRatio = 0.4;

    if (!layout || !profile || !profileStage || !profileDock || !experience) return;

    let observer;
    let isDocked = false;
    let updateScheduled = false;

    const moveProfile = (dock) => {
      if (dock === isDocked) return;

      const focusedElement = profile.contains(document.activeElement)
        ? document.activeElement
        : null;
      if (portraitImage && dockedPortraitSrc) {
        portraitImage.setAttribute("src", dock ? dockedPortraitSrc : heroPortraitSrc);
      }
      (dock ? profileDock : profileStage).append(profile);

      if (dock) layout.dataset.profileState = "docked";
      else delete layout.dataset.profileState;

      if (focusedElement) focusedElement.focus({ preventScroll: true });
      isDocked = dock;

      if (!reducedMotion.matches) {
        profile.classList.remove("profile-transitioning");
        void profile.offsetWidth;
        profile.classList.add("profile-transitioning");
        profile.addEventListener("animationend", () => {
          profile.classList.remove("profile-transitioning");
        }, { once: true });
      }
    };

    const updatePosition = () => {
      moveProfile(
        desktop.matches &&
        experience.getBoundingClientRect().top <=
          window.innerHeight * (1 - experienceVisibleRatio),
      );
    };

    const scheduleUpdate = () => {
      if (updateScheduled) return;
      updateScheduled = true;
      window.requestAnimationFrame(() => {
        updateScheduled = false;
        updatePosition();
      });
    };

    const observeExperience = () => {
      observer?.disconnect();
      if ("IntersectionObserver" in window) {
        observer = new IntersectionObserver(updatePosition, {
          threshold: 0,
          rootMargin: `${Math.round(window.innerHeight * (experienceVisibleRatio - 1))}px 0px 0px 0px`,
        });
        observer.observe(experience);
      }
      updatePosition();
    };

    observeExperience();
    window.addEventListener("resize", observeExperience, { passive: true });
    window.addEventListener("scroll", scheduleUpdate, { passive: true });
    desktop.addEventListener("change", updatePosition);
  }

  function initializeProjectDialogs() {
    let invoker = null;
    document.querySelectorAll(".project-card[data-project]").forEach((card) => {
      const dialog = document.querySelector(`#project-${card.dataset.project}`);
      if (!dialog) return;

      const open = () => {
        if (dialog.open) return;
        invoker = card;
        dialog.showModal();
        dialog.querySelector(".dialog-close")?.focus();
      };

      card.addEventListener("click", open);
      card.addEventListener("keydown", (event) => {
        if (event.key !== "Enter" && event.key !== " ") return;
        event.preventDefault();
        open();
      });

      dialog.querySelector(".dialog-close")?.addEventListener("click", () => dialog.close());
      dialog.querySelectorAll(".project-image-toggle").forEach((toggle) => {
        toggle.addEventListener("click", () => {
          const expanded = toggle.getAttribute("aria-pressed") !== "true";
          toggle.setAttribute("aria-pressed", String(expanded));
          toggle.setAttribute(
            "aria-label",
            expanded ? "Reduce project image" : "Expand project image",
          );
        });
      });
      dialog.addEventListener("click", (event) => {
        if (event.target === dialog) dialog.close();
      });
      dialog.addEventListener("close", () => {
        if (invoker?.isConnected) invoker.focus({ preventScroll: true });
        invoker = null;
      });
    });
  }

  function initializeMobileNavigation() {
    if (!menuToggle || !navigation) return;
    const setOpen = (open, restoreFocus = false) => {
      navigation.dataset.open = String(open);
      menuToggle.setAttribute("aria-expanded", String(open));
      menuToggle.setAttribute("aria-label", open ? "Close navigation menu" : "Open navigation menu");
      if (restoreFocus) menuToggle.focus();
    };

    menuToggle.addEventListener("click", () => {
      setOpen(menuToggle.getAttribute("aria-expanded") !== "true");
    });
    navigation.addEventListener("click", (event) => {
      if (event.target.closest("a")) setOpen(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
        setOpen(false, true);
      }
    });
    window.matchMedia("(min-width: 801px)").addEventListener("change", (event) => {
      if (event.matches) setOpen(false);
    });
  }

  function initializeExperienceReveal() {
    const experienceEntries = document.querySelectorAll(".reveal-on-scroll");
    if (
      !experienceEntries.length ||
      reducedMotion.matches ||
      !("IntersectionObserver" in window)
    ) {
      return;
    }

    document.body.classList.add("reveal-motion-ready");
    const observer = new IntersectionObserver((entries, activeObserver) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        activeObserver.unobserve(entry.target);
      });
    }, {
      threshold: 0.12,
      rootMargin: "0px 0px -8% 0px",
    });

    experienceEntries.forEach((entry) => {
      const siblingIndex = [...entry.parentElement.children].indexOf(entry);
      entry.style.setProperty("--reveal-delay", `${siblingIndex * 120}ms`);
      observer.observe(entry);
    });
    reducedMotion.addEventListener("change", (event) => {
      if (!event.matches) return;
      observer.disconnect();
      document.body.classList.remove("reveal-motion-ready");
      experienceEntries.forEach((entry) => entry.classList.add("is-visible"));
    }, { once: true });
  }

  initializeProfileDock();
  initializeExperienceReveal();
  initializeProjectDialogs();
  initializeMobileNavigation();

})();
