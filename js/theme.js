(() => {
  const storageKey = "theme-preference";
  const validPreferences = ["auto", "light", "dark"];
  const root = document.documentElement;
  const systemColorScheme = typeof window.matchMedia === "function"
    ? window.matchMedia("(prefers-color-scheme: dark)")
    : null;
  let preference = "auto";

  try {
    const storedPreference = window.localStorage.getItem(storageKey);
    if (validPreferences.includes(storedPreference)) preference = storedPreference;
  } catch {
    // Private browsing or storage restrictions must not prevent rendering.
  }

  const applyTheme = () => {
    const theme = preference === "auto"
      ? (systemColorScheme?.matches ? "dark" : "light")
      : preference;
    root.dataset.theme = theme;
    updateThemePicker();
  };

  const updateThemePicker = () => {
    const picker = document.querySelector("#theme-picker");
    const summary = picker?.querySelector("summary");
    if (!picker || !summary) return;

    const labels = {
      auto: "Automatic",
      light: "Light",
      dark: "Dark",
    };
    summary.dataset.themeMode = preference;
    summary.setAttribute("aria-label", `Theme: ${labels[preference]}`);
    summary.title = `Theme: ${labels[preference]}`;
    summary.querySelector("use")?.setAttribute("href", `#theme-icon-${preference}`);

    for (const choice of picker.querySelectorAll("[data-theme-choice]")) {
      choice.setAttribute(
        "aria-pressed",
        String(choice.dataset.themeChoice === preference),
      );
    }
  };

  const handleSystemColorSchemeChange = () => {
    if (preference === "auto") applyTheme();
  };

  applyTheme();

  if (systemColorScheme?.addEventListener) {
    systemColorScheme.addEventListener("change", handleSystemColorSchemeChange);
  } else if (systemColorScheme?.addListener) {
    systemColorScheme.addListener(handleSystemColorSchemeChange);
  }

  document.addEventListener("DOMContentLoaded", () => {
    const picker = document.querySelector("#theme-picker");
    const summary = picker?.querySelector("summary");
    if (!picker || !summary) return;

    updateThemePicker();
    for (const choice of picker.querySelectorAll("[data-theme-choice]")) {
      choice.addEventListener("click", () => {
        const selectedPreference = choice.dataset.themeChoice;
        if (!validPreferences.includes(selectedPreference)) return;

        preference = selectedPreference;
        try {
          window.localStorage.setItem(storageKey, preference);
        } catch {
          // Keep the in-memory selection for the current visit.
        }
        applyTheme();
        picker.open = false;
        summary.focus();
      });
    }

    document.addEventListener("click", (event) => {
      if (!picker.contains(event.target)) picker.open = false;
    });

    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || !picker.open) return;
      picker.open = false;
      summary.focus();
    });
  });
})();
