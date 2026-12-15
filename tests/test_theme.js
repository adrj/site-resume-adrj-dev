const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const themeScript = fs.readFileSync(
  path.join(__dirname, "../js/theme.js"),
  "utf8",
);
const styles = fs.readFileSync(
  path.join(__dirname, "../css/styles.css"),
  "utf8",
);

function readPalette(selector) {
  const block = styles.match(new RegExp(`${selector}\\s*\\{([^}]+)\\}`))?.[1];
  assert.ok(block, `Missing palette block: ${selector}`);
  return Object.fromEntries(
    [...block.matchAll(/--([\w-]+):\s*(#[\da-fA-F]{6})/g)]
      .map(([, name, value]) => [name, value]),
  );
}

function contrastRatio(foreground, background) {
  const luminance = (hex) => {
    const channels = hex.match(/[\da-fA-F]{2}/g).map((part) => (
      parseInt(part, 16) / 255
    )).map((channel) => (
      channel <= 0.04045
        ? channel / 12.92
        : ((channel + 0.055) / 1.055) ** 2.4
    ));
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
  };
  const first = luminance(foreground);
  const second = luminance(background);
  return (Math.max(first, second) + 0.05) / (Math.min(first, second) + 0.05);
}

function createThemeHarness({
  storedPreference = null,
  systemDark = false,
  storageReadFails = false,
  storageWriteFails = false,
} = {}) {
  const root = { dataset: {} };
  const icon = {
    attributes: {},
    setAttribute(name, value) {
      this.attributes[name] = value;
    },
  };
  const summary = {
    attributes: {},
    dataset: {},
    title: "",
    listeners: {},
    addEventListener(type, listener) {
      this.listeners[type] = listener;
    },
    querySelector() {
      return icon;
    },
    focus() {},
    setAttribute(name, value) {
      this.attributes[name] = value;
    },
  };
  const buttons = Object.fromEntries(["auto", "light", "dark"].map((mode) => [
    mode,
    {
      dataset: { themeChoice: mode },
      attributes: {},
      listeners: {},
      focus() {},
      addEventListener(type, listener) {
        this.listeners[type] = listener;
      },
      setAttribute(name, value) {
        this.attributes[name] = value;
      },
    },
  ]));
  const picker = {
    open: false,
    querySelector(selector) {
      return selector === "summary" ? summary : null;
    },
    querySelectorAll(selector) {
      return selector === "[data-theme-choice]"
        ? Object.values(buttons)
        : [];
    },
    contains() {
      return false;
    },
  };
  const documentListeners = {};
  const mediaListeners = {};
  const media = {
    matches: systemDark,
    addEventListener(type, listener) {
      mediaListeners[type] = listener;
    },
  };
  const storage = {
    getItem() {
      if (storageReadFails) throw new Error("storage unavailable");
      return storedPreference;
    },
    setItem(_key, value) {
      if (storageWriteFails) throw new Error("storage unavailable");
      storedPreference = value;
    },
  };
  const document = {
    documentElement: root,
    querySelector(selector) {
      return selector === "#theme-picker" ? picker : null;
    },
    addEventListener(type, listener) {
      documentListeners[type] = listener;
    },
  };
  const window = {
    localStorage: storage,
    matchMedia() {
      return media;
    },
  };

  vm.runInNewContext(themeScript, { document, window });
  documentListeners.DOMContentLoaded();

  return {
    media,
    mediaListeners,
    root,
    summary,
    icon,
    buttons,
    picker,
    choose(mode) {
      buttons[mode].listeners.click();
    },
    documentListeners,
    getStoredPreference: () => storedPreference,
  };
}

test("automatic mode follows the system and updates while the page is open", () => {
  const harness = createThemeHarness({ systemDark: true });
  assert.equal(harness.root.dataset.theme, "dark");
  assert.equal(harness.summary.attributes["aria-label"], "Theme: Automatic");
  assert.equal(harness.buttons.auto.attributes["aria-pressed"], "true");

  harness.media.matches = false;
  harness.mediaListeners.change();
  assert.equal(harness.root.dataset.theme, "light");
});

test("manual preference persists and ignores system changes until automatic is selected", () => {
  const harness = createThemeHarness();
  harness.picker.open = true;
  harness.choose("dark");
  assert.equal(harness.root.dataset.theme, "dark");
  assert.equal(harness.getStoredPreference(), "dark");
  assert.equal(harness.picker.open, false);
  assert.equal(harness.summary.attributes["aria-label"], "Theme: Dark");
  assert.equal(harness.buttons.dark.attributes["aria-pressed"], "true");

  const reloaded = createThemeHarness({
    storedPreference: harness.getStoredPreference(),
    systemDark: false,
  });
  assert.equal(reloaded.root.dataset.theme, "dark");
  assert.equal(reloaded.summary.attributes["aria-label"], "Theme: Dark");
  assert.equal(reloaded.buttons.dark.attributes["aria-pressed"], "true");

  harness.media.matches = false;
  harness.mediaListeners.change();
  assert.equal(harness.root.dataset.theme, "dark");

  harness.picker.open = true;
  harness.choose("auto");
  assert.equal(harness.root.dataset.theme, "light");
  assert.equal(harness.getStoredPreference(), "auto");
  assert.equal(harness.picker.open, false);
});

test("invalid preference and unavailable storage fall back without blocking theme changes", () => {
  const invalid = createThemeHarness({
    storedPreference: "sepia",
    systemDark: true,
  });
  assert.equal(invalid.root.dataset.theme, "dark");
  assert.equal(invalid.summary.attributes["aria-label"], "Theme: Automatic");

  const unavailable = createThemeHarness({
    storageReadFails: true,
    storageWriteFails: true,
    systemDark: false,
  });
  unavailable.choose("dark");
  assert.equal(unavailable.root.dataset.theme, "dark");
});

test("light and dark palette tokens meet text and control contrast thresholds", () => {
  const palettes = [
    readPalette(":root"),
    readPalette(':root\\[data-theme="dark"\\]'),
  ];

  for (const palette of palettes) {
    for (const [foreground, background] of [
      ["ink", "paper"],
      ["ink-muted", "paper"],
      ["ink-muted", "surface"],
      ["navy-text", "paper"],
      ["accent", "paper"],
      ["accent", "surface"],
      ["portrait-ink", "portrait-surface"],
      ["social-ink", "social-surface"],
    ]) {
      assert.ok(
        contrastRatio(palette[foreground], palette[background]) >= 4.5,
        `${foreground} on ${background} must meet 4.5:1`,
      );
    }

    for (const background of ["paper", "surface"]) {
      assert.ok(
        contrastRatio(palette["control-border"], palette[background]) >= 3,
        `Control border on ${background} must meet 3:1`,
      );
      assert.ok(
        contrastRatio(palette["focus-ring"], palette[background]) >= 3,
        `Focus ring on ${background} must meet 3:1`,
      );
    }
  }
});

test("technology icons get a pale tile only in dark mode", () => {
  const darkRule = styles.match(
    /:root\[data-theme="dark"\]\s+\.technology-icon\s*\{([^}]+)\}/,
  );

  assert.ok(darkRule, "Dark theme needs a technology icon tile rule");
  assert.match(darkRule[1], /background:\s*#eaf1f8/i);
  assert.match(darkRule[1], /padding:\s*3px/);
  assert.match(darkRule[1], /border-radius:\s*5px/);
  assert.match(darkRule[1], /box-sizing:\s*border-box/);

  const projectBadgeRule = styles.match(
    /:root\[data-theme="dark"\]\s+\.project-tech-icon\s*\{([^}]+)\}/,
  );
  assert.ok(projectBadgeRule, "Dark project badges need the same pale icon tile");
  assert.match(projectBadgeRule[1], /background:\s*#eaf1f8/i);
  assert.match(projectBadgeRule[1], /padding:\s*2px/);
  assert.match(projectBadgeRule[1], /border-radius:\s*4px/);
  assert.match(projectBadgeRule[1], /box-sizing:\s*border-box/);
});
