const tg = window.Telegram?.WebApp;
if (tg) {
  tg.ready();
  tg.expand();
}

const refs = {
  snackbar: document.getElementById("snackbar"),
  areasTrack: document.getElementById("areas"),
  itemsList: document.getElementById("items"),
  areaTitle: document.getElementById("active-area"),
  shareBtn: document.getElementById("share-btn"),
  statsAreas: document.getElementById("stats-areas"),
  statsItems: document.getElementById("stats-items"),
  statsAvailable: document.getElementById("stats-available"),
  addAreaBtn: document.getElementById("add-area-btn"),
  joinAreaBtn: document.getElementById("join-area-btn"),
  addItemBtn: document.getElementById("add-item-btn"),
  itemsHint: document.getElementById("items-hint"),
  searchInput: document.getElementById("item-search"),
  chips: Array.from(document.querySelectorAll(".chip")),
  sheet: document.getElementById("sheet"),
  sheetTitle: document.getElementById("sheet-title"),
  sheetClose: document.getElementById("sheet-close"),
  sheetScrim: document.querySelector(".sheet__scrim"),
  areaForm: document.getElementById("area-form"),
  joinForm: document.getElementById("join-form"),
  itemForm: document.getElementById("item-form"),
  refreshBtn: document.getElementById("refresh-btn"),
};

const sheetForms = {
  area: refs.areaForm,
  join: refs.joinForm,
  item: refs.itemForm,
};

const SHEET_TITLES = {
  area: "Новая зона",
  join: "Присоединиться по коду",
  item: "Добавить предмет",
};

const state = {
  identity: resolveIdentity(),
  areas: [],
  items: [],
  activeAreaId: null,
  filters: {
    search: "",
    view: "all",
  },
};

const areaStats = new Map();

function resolveIdentity() {
  const fallback = {
    id: Number(localStorage.getItem("telegram-id") || 0),
    username: localStorage.getItem("telegram-username"),
  };
  if (tg?.initDataUnsafe?.user) {
    const user = tg.initDataUnsafe.user;
    localStorage.setItem("telegram-id", user.id);
    localStorage.setItem("telegram-username", user.username || "");
    return { id: user.id, username: user.username ?? null };
  }
  if (!fallback.id) {
    const manualId = Number(prompt("Введите Telegram ID для локального теста", "1001"));
    localStorage.setItem("telegram-id", manualId);
    fallback.id = manualId;
  }
  return fallback;
}

async function apiFetch(path, options = {}) {
  const headers = new Headers(options.headers || {});
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  headers.set("X-Telegram-Id", state.identity.id);
  if (state.identity.username) {
    headers.set("X-Telegram-Username", state.identity.username);
  }
  const res = await fetch(path, { ...options, headers });
  if (!res.ok) {
    const message = await res.text();
    throw new Error(message || res.statusText);
  }
  if (res.status === 204) {
    return null;
  }
  return res.json();
}

function notify(message) {
  refs.snackbar.textContent = message;
  refs.snackbar.classList.add("show");
  setTimeout(() => refs.snackbar.classList.remove("show"), 2800);
}

function openSheet(mode) {
  Object.values(sheetForms).forEach((form) => form.classList.add("hidden"));
  refs.sheetTitle.textContent = SHEET_TITLES[mode];
  const target = sheetForms[mode];
  if (!target) return;
  target.classList.remove("hidden");
  refs.sheet.dataset.mode = mode;
  refs.sheet.classList.add("open");
  refs.sheet.setAttribute("aria-hidden", "false");
}

function closeSheet() {
  refs.sheet.classList.remove("open");
  refs.sheet.setAttribute("aria-hidden", "true");
  refs.sheet.dataset.mode = "";
}

function pluralize(value, [one, few, many]) {
  const mod10 = value % 10;
  const mod100 = value % 100;
  if (mod10 === 1 && mod100 !== 11) return one;
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 10 || mod100 >= 20)) return few;
  return many;
}

function describeArea(area) {
  return area.description?.trim() || "Описание не указано";
}

function formatAreaCounter(area) {
  const stats = areaStats.get(area.id);
  const items = stats?.items ?? 0;
  return `${items} ${pluralize(items, ["предмет", "предмета", "предметов"])}`;
}

function getBadge(item) {
  if (!item.storage_until) return { text: "Без срока", tone: "default" };
  const expires = new Date(item.storage_until);
  const now = Date.now();
  if (expires.getTime() < now) return { text: "Срок истёк", tone: "danger" };
  const diff = expires.getTime() - now;
  if (diff <= 3 * 24 * 60 * 60 * 1000) return { text: "Скоро истечёт", tone: "warning" };
  return { text: expires.toLocaleDateString("ru-RU", { day: "numeric", month: "short" }), tone: "default" };
}

function updateStats() {
  refs.statsAreas.textContent = state.areas.length;
  refs.statsItems.textContent = state.items.length;
  const available = state.items.reduce((total, item) => total + Number(item.quantity || 0), 0);
  refs.statsAvailable.textContent = available;
}

function syncAreaContext() {
  const area = state.areas.find((entry) => entry.id === state.activeAreaId);
  refs.areaTitle.textContent = area ? area.name : "Выберите зону";
  const hasArea = Boolean(area);
  refs.shareBtn.disabled = !hasArea;
  refs.addItemBtn.disabled = !hasArea;
  refs.itemsHint.textContent = hasArea
    ? "Добавляйте предметы, используйте поиск и фильтры."
    : "Создайте или выберите зону, чтобы увидеть предметы.";
}

async function loadAreas() {
  const data = await apiFetch("/areas");
  state.areas = data;
  const ids = new Set(state.areas.map((area) => area.id));
  for (const key of Array.from(areaStats.keys())) {
    if (!ids.has(key)) {
      areaStats.delete(key);
    }
  }
  if (state.areas.length === 0) {
    state.activeAreaId = null;
    state.items = [];
    renderItems();
  } else if (!state.activeAreaId || !ids.has(state.activeAreaId)) {
    state.activeAreaId = state.areas[0].id;
    await loadItems(state.activeAreaId);
  }
  renderAreas();
  syncAreaContext();
  updateStats();
}

async function loadItems(areaId) {
  if (!areaId) return;
  const data = await apiFetch(`/areas/${areaId}/items`);
  state.items = data;
  const quantity = data.reduce((total, item) => total + Number(item.quantity || 0), 0);
  areaStats.set(areaId, { items: data.length, quantity });
  renderAreas();
  renderItems();
  updateStats();
}

function renderAreas() {
  refs.areasTrack.innerHTML = "";
  const template = document.getElementById("area-card-template");
  if (!state.areas.length) {
    const empty = document.createElement("p");
    empty.className = "hint";
    empty.textContent = "Пока нет зон хранения — создайте первую.";
    refs.areasTrack.appendChild(empty);
    return;
  }
  state.areas.forEach((area) => {
    const node = template.content.firstElementChild.cloneNode(true);
    node.dataset.id = area.id;
    node.querySelector("h3").textContent = area.name;
    node.querySelector(".area-card__description").textContent = describeArea(area);
    node.querySelector(".counter").textContent = formatAreaCounter(area);
    if (area.id === state.activeAreaId) {
      node.classList.add("is-active");
    }
    node.addEventListener("click", () => selectArea(area.id));
    refs.areasTrack.appendChild(node);
  });
}

function getFilteredItems() {
  let list = [...state.items];
  if (state.filters.search) {
    list = list.filter((item) => item.name.toLowerCase().includes(state.filters.search));
  }
  if (state.filters.view === "expiring") {
    list = list.filter((item) => {
      if (!item.storage_until) return false;
      const expires = new Date(item.storage_until).getTime();
      const now = Date.now();
      return expires >= now && expires - now <= 3 * 24 * 60 * 60 * 1000;
    });
  } else if (state.filters.view === "empty") {
    list = list.filter((item) => Number(item.quantity || 0) === 0);
  }
  return list;
}

function renderItems() {
  refs.itemsList.innerHTML = "";
  if (!state.activeAreaId) {
    refs.itemsHint.textContent = "Создайте или выберите зону, чтобы увидеть предметы.";
    updateStats();
    return;
  }
  const filtered = getFilteredItems();
  if (filtered.length) {
    refs.itemsHint.textContent = `Показано ${filtered.length} ${pluralize(filtered.length, [
      "предмет",
      "предмета",
      "предметов",
    ])}`;
  } else if (state.items.length) {
    refs.itemsHint.textContent = "Нет предметов по текущим фильтрам";
  } else {
    refs.itemsHint.textContent = "Зона пока пустая — добавьте предметы";
  }
  const template = document.getElementById("item-template");
  if (!filtered.length) {
    const li = document.createElement("li");
    li.className = "item empty";
    li.textContent = state.items.length ? "Ничего не найдено" : "Здесь пока пусто";
    refs.itemsList.appendChild(li);
    return;
  }
  filtered.forEach((item) => {
    const clone = template.content.cloneNode(true);
    clone.querySelector("h3").textContent = item.name;
    clone.querySelector(".meta").textContent = item.storage_until
      ? `Хранить до ${new Date(item.storage_until).toLocaleString()}`
      : "Без срока хранения";
    const notesEl = clone.querySelector(".notes");
    if (item.notes) {
      notesEl.textContent = item.notes;
    } else {
      notesEl.textContent = "Комментарий не задан";
      notesEl.style.opacity = "0.7";
    }
    clone.querySelector(".qty").textContent = item.quantity;

    const thumb = clone.querySelector(".thumb");
    if (item.image_path) {
      thumb.innerHTML = `<img src="/media/${item.image_path}" alt="${item.name}" />`;
    } else {
      thumb.textContent = item.name.slice(0, 1).toUpperCase();
    }

    const badge = clone.querySelector(".badge");
    const { text, tone } = getBadge(item);
    badge.textContent = text;
    badge.classList.remove("warning", "danger");
    if (tone !== "default") {
      badge.classList.add(tone);
    }

    clone.querySelector(".inc").addEventListener("click", () => adjustItem(item.id, 1));
    clone.querySelector(".dec").addEventListener("click", () => adjustItem(item.id, -1));
    refs.itemsList.appendChild(clone);
  });
}

async function selectArea(areaId) {
  if (state.activeAreaId === areaId) return;
  state.activeAreaId = areaId;
  syncAreaContext();
  renderAreas();
  await loadItems(areaId);
}

async function adjustItem(itemId, delta) {
  if (!state.activeAreaId) return;
  const endpoint = delta > 0 ? "increment" : "decrement";
  await apiFetch(`/items/${itemId}/${endpoint}`, { method: "POST" });
  notify(delta > 0 ? "Количество увеличено" : "Количество уменьшено");
  await loadItems(state.activeAreaId);
}

refs.areaForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = {
    name: document.getElementById("area-name").value.trim(),
    description: document.getElementById("area-description").value || null,
  };
  if (!payload.name) {
    notify("Введите название зоны");
    return;
  }
  const created = await apiFetch("/areas", { method: "POST", body: JSON.stringify(payload) });
  notify("Зона создана");
  event.target.reset();
  closeSheet();
  await loadAreas();
  await selectArea(created.id);
});

refs.joinForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = { code: document.getElementById("join-code").value.trim() };
  if (!payload.code) {
    notify("Введите код доступа");
    return;
  }
  const area = await apiFetch("/areas/join", { method: "POST", body: JSON.stringify(payload) });
  notify("Доступ предоставлен");
  event.target.reset();
  closeSheet();
  await loadAreas();
  await selectArea(area.id);
});

refs.itemForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!state.activeAreaId) {
    notify("Сначала выберите зону");
    return;
  }
  const payload = {
    name: document.getElementById("item-name").value.trim(),
    storage_until: document.getElementById("item-storage").value
      ? new Date(document.getElementById("item-storage").value).toISOString()
      : null,
    quantity: Number(document.getElementById("item-quantity").value || 0),
    notes: document.getElementById("item-notes").value || null,
  };
  if (!payload.name) {
    notify("Введите название предмета");
    return;
  }
  const formData = new FormData();
  formData.append("payload", JSON.stringify(payload));
  const file = document.getElementById("item-photo").files[0];
  if (file) {
    formData.append("upload", file);
  }
  await apiFetch(`/areas/${state.activeAreaId}/items`, { method: "POST", body: formData });
  notify("Предмет сохранён");
  event.target.reset();
  document.getElementById("item-quantity").value = "1";
  closeSheet();
  await loadItems(state.activeAreaId);
});

refs.shareBtn.addEventListener("click", async () => {
  if (!state.activeAreaId) return;
  const data = await apiFetch(`/areas/${state.activeAreaId}/share`, { method: "POST" });
  const text = `Код доступа: ${data.code}`;
  if (navigator.clipboard?.writeText) {
    await navigator.clipboard.writeText(data.code);
  }
  notify(text);
});

refs.refreshBtn.addEventListener("click", async () => {
  await loadAreas();
  if (state.activeAreaId) {
    await loadItems(state.activeAreaId);
  }
});

refs.addAreaBtn.addEventListener("click", () => openSheet("area"));
refs.joinAreaBtn.addEventListener("click", () => openSheet("join"));
refs.addItemBtn.addEventListener("click", () => {
  if (!state.activeAreaId) {
    notify("Выберите зону или создайте новую");
    return;
  }
  openSheet("item");
});
refs.sheetClose.addEventListener("click", closeSheet);
refs.sheetScrim.addEventListener("click", closeSheet);

refs.chips.forEach((chip) => {
  chip.addEventListener("click", () => {
    refs.chips.forEach((btn) => {
      const isActive = btn === chip;
      btn.classList.toggle("active", isActive);
      btn.setAttribute("aria-selected", String(isActive));
    });
    state.filters.view = chip.dataset.filter;
    renderItems();
  });
});

refs.searchInput.addEventListener("input", (event) => {
  state.filters.search = event.target.value.trim().toLowerCase();
  renderItems();
});

loadAreas().catch((err) => notify(err.message));
