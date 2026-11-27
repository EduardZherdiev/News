document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("[data-save-toggle]").forEach(function (form) {
    form.addEventListener("click", function (event) {
      event.stopPropagation();
    });
    form.addEventListener("keydown", function (event) {
      event.stopPropagation();
    });
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      const button = form.querySelector(".save-star");
      if (!button || button.disabled) return;
      button.disabled = true;
      try {
        const response = await fetch(form.action, {
          method: "POST",
          body: new FormData(form),
          headers: {"X-Requested-With": "XMLHttpRequest"}
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Не вдалося змінити збереження");
        const saved = Boolean(data.is_saved);
        const star = button.querySelector("[data-save-star]");
        button.classList.toggle("is-saved", saved);
        button.setAttribute("aria-pressed", String(saved));
        button.setAttribute("aria-label", saved ? "Видалити зі збережених" : "Зберегти матеріал");
        if (star) star.textContent = saved ? "★" : "☆";
        const savedCard = form.closest(".saved-material-card");
        if (savedCard && !saved) savedCard.remove();
      } catch (error) {
        window.alert(error.message);
      } finally {
        button.disabled = false;
      }
    });
  });

  document.querySelectorAll("[data-tabs]").forEach(function (tabs) {
    const buttons = tabs.querySelectorAll("[role='tab']");
    const panels = tabs.querySelectorAll("[role='tabpanel']");
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        buttons.forEach(function (item) {
          const active = item === button;
          item.classList.toggle("is-active", active);
          item.setAttribute("aria-selected", String(active));
        });
        panels.forEach(function (panel) { panel.hidden = panel.id !== button.getAttribute("aria-controls"); });
      });
    });
  });

  document.querySelectorAll("[data-color-setting]").forEach(function (setting) {
    const picker = setting.querySelector("[data-color-picker]");
    const text = setting.querySelector("[data-color-text]");
    const preview = setting.querySelector("[data-color-preview]");
    if (!picker || !text || !preview) return;
    const sync = function (value) {
      if (!/^#[0-9a-f]{6}$/i.test(value)) return;
      picker.value = value;
      text.value = value.toUpperCase();
      preview.style.backgroundColor = value;
      setting.classList.remove("has-error");
    };
    picker.addEventListener("input", function () { sync(picker.value); updateSitePreview(); });
    text.addEventListener("input", function () {
      const value = text.value.trim();
      setting.classList.toggle("has-error", !/^#[0-9a-f]{6}$/i.test(value));
      if (/^#[0-9a-f]{6}$/i.test(value)) sync(value);
      updateSitePreview();
    });
    sync(text.value || picker.value);
  });

  function updateSitePreview() {
    const preview = document.querySelector("[data-site-preview]");
    if (!preview) return;
    ["background_color", "text_color", "accent_color", "primary_color"].forEach(function (name) {
      const field = document.querySelector('[data-color-text][name="' + name + '"]');
      if (field && /^#[0-9a-f]{6}$/i.test(field.value)) preview.style.setProperty("--preview-" + name.replace("_color", ""), field.value);
    });
    const font = document.querySelector('[name="font_family"]');
    const size = document.querySelector('[name="base_font_size"]');
    const fonts = {dm_sans: "'DM Sans', system-ui, sans-serif", manrope: "'Manrope', system-ui, sans-serif", system: "system-ui, sans-serif", serif: "Georgia, serif"};
    if (font) preview.style.setProperty("--preview-font", fonts[font.value] || fonts.dm_sans);
    if (size) preview.style.setProperty("--preview-size", size.value + "px");
    refreshSelectedPreset();
  }
  const presetData = document.getElementById("theme-presets-data");
  const themePresets = presetData ? JSON.parse(presetData.textContent) : {};
  function currentPresetName() {
    const colorNames = ["background_color", "text_color", "accent_color", "primary_color"];
    const current = {};
    colorNames.forEach(function (name) {
      const field = document.querySelector('[data-color-text][name="' + name + '"]');
      current[name] = field ? field.value.toLowerCase() : "";
    });
    const font = document.querySelector('[name="font_family"]');
    const size = document.querySelector('[name="base_font_size"]');
    const mode = document.querySelector('[name="theme_mode"]');
    current.font_family = font ? font.value : "";
    current.base_font_size = size ? String(size.value) : "";
    const exactPreset = Object.keys(themePresets).find(function (name) {
      return ["background_color", "text_color", "accent_color", "primary_color", "font_family", "base_font_size"].every(function (key) {
        return String(themePresets[name][key]).toLowerCase() === current[key];
      });
    });
    return exactPreset || (mode && themePresets[mode.value] ? mode.value : "");
  }
  function refreshSelectedPreset(selectedName) {
    const activeName = selectedName || currentPresetName();
    document.querySelectorAll("[data-theme-preset-card]").forEach(function (card) {
      const active = card.dataset.themePresetCard === activeName;
      card.classList.toggle("is-selected", active);
      card.setAttribute("aria-pressed", String(active));
    });
  }
  function applyThemePreset(name) {
    const preset = themePresets[name];
    if (!preset) return;
    ["background_color", "text_color", "accent_color", "primary_color"].forEach(function (fieldName) {
      const field = document.querySelector('[data-color-text][name="' + fieldName + '"]');
      if (field && preset[fieldName]) {
        field.value = preset[fieldName];
        field.dispatchEvent(new Event("input", {bubbles: true}));
      }
    });
    ["font_family", "base_font_size"].forEach(function (fieldName) {
      const field = document.querySelector('[name="' + fieldName + '"]');
      if (field && preset[fieldName] !== undefined) {
        field.value = preset[fieldName];
        field.dispatchEvent(new Event("change", {bubbles: true}));
      }
    });
    const mode = document.querySelector('[name="theme_mode"]');
    if (mode) {
      mode.value = name;
      mode.dispatchEvent(new Event("change", {bubbles: true}));
    }
    refreshSelectedPreset(name);
    updateSitePreview();
  }
  document.querySelectorAll("[data-theme-preset-card]").forEach(function (card) {
    card.addEventListener("click", function () { applyThemePreset(card.dataset.themePresetCard); });
    card.addEventListener("keydown", function (event) {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        applyThemePreset(card.dataset.themePresetCard);
      }
    });
  });
  document.querySelectorAll("[data-theme-preset-reset]").forEach(function (button) {
    button.addEventListener("click", function () { applyThemePreset(button.dataset.themePresetReset); });
  });
  document.querySelectorAll('[name="font_family"], [name="base_font_size"]').forEach(function (field) { field.addEventListener("input", updateSitePreview); field.addEventListener("change", updateSitePreview); });
  updateSitePreview();
});
