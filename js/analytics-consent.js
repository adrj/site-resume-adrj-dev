(() => {
  const consentStorageKey = "analytics-consent";
  const gtmContainerId = "GTM-NX9NMSV7";
  const validChoices = ["accepted", "rejected"];

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function gtag() {
    window.dataLayer.push(arguments);
  };
  window.gtag("consent", "default", { analytics_storage: "denied" });

  const readChoice = () => {
    try {
      const choice = window.localStorage.getItem(consentStorageKey);
      return validChoices.includes(choice) ? choice : null;
    } catch {
      return null;
    }
  };

  const saveChoice = (choice) => {
    try {
      window.localStorage.setItem(consentStorageKey, choice);
    } catch {
      // Keep the visitor's choice for this page view if storage is unavailable.
    }
  };

  const updateConsent = (choice) => {
    window.gtag("consent", "update", {
      analytics_storage: choice === "accepted" ? "granted" : "denied",
    });
  };

  const loadGtm = () => {
    if (window.analyticsGtmLoaded) return;

    const script = document.createElement("script");
    script.async = true;
    script.src = `https://www.googletagmanager.com/gtm.js?id=${gtmContainerId}`;
    window.dataLayer.push({ "gtm.start": Date.now(), event: "gtm.js" });
    document.head.appendChild(script);
    window.analyticsGtmLoaded = true;
  };

  document.addEventListener("DOMContentLoaded", () => {
    const banner = document.getElementById("analytics-consent");
    const acceptButton = document.getElementById("analytics-consent-accept");
    const rejectButton = document.getElementById("analytics-consent-reject");
    const settingsButton = document.getElementById("privacy-settings-open");
    if (!banner || !acceptButton || !rejectButton || !settingsButton) return;

    const applyChoice = (choice, persist = false) => {
      if (persist) saveChoice(choice);
      updateConsent(choice);
      if (choice === "accepted") loadGtm();
      banner.hidden = true;
    };

    const storedChoice = readChoice();
    if (storedChoice) {
      applyChoice(storedChoice);
    } else {
      banner.hidden = false;
    }

    acceptButton.addEventListener("click", () => applyChoice("accepted", true));
    rejectButton.addEventListener("click", () => applyChoice("rejected", true));
    settingsButton.addEventListener("click", () => {
      banner.hidden = false;
      acceptButton.focus();
    });
  });
})();
