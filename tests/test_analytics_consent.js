const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const scriptPath = path.join(__dirname, "../js/analytics-consent.js");
const script = fs.existsSync(scriptPath)
  ? fs.readFileSync(scriptPath, "utf8")
  : "";
const html = fs.readFileSync(
  path.join(__dirname, "../index.html"),
  "utf8",
);
const styles = fs.readFileSync(
  path.join(__dirname, "../css/styles.css"),
  "utf8",
);

function createElement(id) {
  return {
    id,
    hidden: id === "analytics-consent",
    listeners: {},
    addEventListener(type, listener) {
      this.listeners[type] = listener;
    },
    focus() {},
  };
}

function createConsentHarness({ storedChoice = null, storageFails = false } = {}) {
  const elements = Object.fromEntries([
    "analytics-consent",
    "analytics-consent-accept",
    "analytics-consent-reject",
    "privacy-settings-open",
  ].map((id) => [id, createElement(id)]));
  const scripts = [];
  const documentListeners = {};
  const storedValues = new Map(
    storedChoice ? [["analytics-consent", storedChoice]] : [],
  );
  const window = {
    dataLayer: [],
    localStorage: {
      getItem(key) {
        if (storageFails) throw new Error("storage unavailable");
        return storedValues.get(key) ?? null;
      },
      setItem(key, value) {
        if (storageFails) throw new Error("storage unavailable");
        storedValues.set(key, value);
      },
    },
  };
  window.gtag = (...args) => window.dataLayer.push(args);
  const document = {
    getElementById(id) {
      return elements[id] ?? null;
    },
    createElement(tagName) {
      return { tagName, async: false, src: "" };
    },
    head: {
      appendChild(element) {
        scripts.push(element);
      },
    },
    addEventListener(type, listener) {
      documentListeners[type] = listener;
    },
  };

  vm.runInNewContext(script, { document, window, Date });
  documentListeners.DOMContentLoaded?.();

  return {
    document,
    elements,
    scripts,
    window,
    choice(id) {
      elements[id].listeners.click();
    },
    storedChoice: () => storedValues.get("analytics-consent") ?? null,
  };
}

test("GTM stays unloaded until visitors accept analytics", () => {
  const harness = createConsentHarness();

  assert.equal(harness.elements["analytics-consent"].hidden, false);
  assert.equal(harness.scripts.length, 0);
  const defaultConsent = Array.from(harness.window.dataLayer[0]);
  assert.equal(defaultConsent[0], "consent");
  assert.equal(defaultConsent[1], "default");
  assert.equal(defaultConsent[2].analytics_storage, "denied");
});

test("rejecting analytics saves the choice and does not load GTM", () => {
  const harness = createConsentHarness();

  harness.choice("analytics-consent-reject");

  assert.equal(harness.storedChoice(), "rejected");
  assert.equal(harness.elements["analytics-consent"].hidden, true);
  assert.equal(harness.scripts.length, 0);
});

test("accepting analytics grants consent before loading the GTM container", () => {
  const harness = createConsentHarness();

  harness.choice("analytics-consent-accept");

  assert.equal(harness.storedChoice(), "accepted");
  assert.equal(harness.scripts.length, 1);
  assert.equal(
    harness.scripts[0].src,
    "https://www.googletagmanager.com/gtm.js?id=GTM-NX9NMSV7",
  );
  const grantIndex = harness.window.dataLayer.findIndex(
    (item) => Array.from(item).join("|") === "consent|update|[object Object]",
  );
  const gtmIndex = harness.window.dataLayer.findIndex(
    (item) => item && item.event === "gtm.js",
  );
  assert.ok(grantIndex >= 0, "Consent Mode must receive the visitor's choice");
  assert.ok(gtmIndex > grantIndex, "Consent must update before GTM initializes");
});

test("stored consent is applied on return visits and can be withdrawn", () => {
  const harness = createConsentHarness({ storedChoice: "accepted" });

  assert.equal(harness.elements["analytics-consent"].hidden, true);
  assert.equal(harness.scripts.length, 1);

  harness.choice("privacy-settings-open");
  assert.equal(harness.elements["analytics-consent"].hidden, false);
  harness.choice("analytics-consent-reject");

  const consentUpdates = harness.window.dataLayer
    .filter((item) => Array.from(item ?? []).slice(0, 2).join("|") === "consent|update")
    .map((item) => Array.from(item));
  assert.equal(consentUpdates.at(-1)?.[2]?.analytics_storage, "denied");
  assert.equal(harness.storedChoice(), "rejected");
});

test("privacy choices remain usable when local storage is unavailable", () => {
  const harness = createConsentHarness({ storageFails: true });

  harness.choice("analytics-consent-accept");

  assert.equal(harness.scripts.length, 1);
  assert.equal(
    Array.from(harness.window.dataLayer.at(-2))[2].analytics_storage,
    "granted",
  );
});

test("page exposes the consent controls and a way to revisit privacy settings", () => {
  assert.match(html, /js\/analytics-consent\.js/);
  assert.match(html, /id="analytics-consent"/);
  assert.match(html, /id="analytics-consent-accept"/);
  assert.match(html, /id="analytics-consent-reject"/);
  assert.match(html, /id="privacy-settings-open"/);
});

test("consent notice docks to the viewport footer and has theme-aware button contrast", () => {
  const consentStyles = styles.slice(styles.indexOf(".analytics-consent[hidden]"));
  const notice = consentStyles.match(/\.analytics-consent\s*\{([^}]+)\}/)?.[1] ?? "";
  const actions = consentStyles.match(/\.analytics-consent-actions\s*\{([^}]+)\}/)?.[1] ?? "";
  const darkTheme = styles.match(/:root\[data-theme="dark"\]\s*\{([^}]+)\}/)?.[1] ?? "";

  assert.match(notice, /inset-inline:\s*0/);
  assert.match(notice, /bottom:\s*0/);
  assert.match(notice, /border-radius:\s*0/);
  assert.match(notice, /box-shadow:\s*var\(--consent-bar-shadow\)/);
  assert.match(actions, /gap:\s*8px/);
  assert.match(styles, /\.analytics-consent-accept\s*\{[^}]*background:\s*var\(--consent-accept-background\)/);
  assert.match(styles, /\.analytics-consent-reject\s*\{[^}]*background:\s*var\(--consent-reject-background\)/);
  assert.match(darkTheme, /--consent-accept-background:\s*#[\da-fA-F]{6}/);
  assert.match(darkTheme, /--consent-accept-foreground:\s*#[\da-fA-F]{6}/);
  assert.match(darkTheme, /--consent-reject-background:\s*#[\da-fA-F]{6}/);
  assert.match(darkTheme, /--consent-reject-foreground:\s*#[\da-fA-F]{6}/);
  assert.match(darkTheme, /--consent-bar-shadow:\s*0\s+-\d+px\s+\d+px/);
});
