(() => {
  'use strict';
  const ICONS = {
    home: '<path d="M4 11.5 12 4l8 7.5"/><path d="M6 10.5V20h12v-9.5"/>',
    all: '<path d="M4 7h16M4 12h16M4 17h10"/>',
    trial: '<path d="M9 3.5h6M10 3.5v5.2L5.3 17a2.3 2.3 0 0 0 2 3.5h9.4a2.3 2.3 0 0 0 2-3.5L14 8.7V3.5"/><path d="M7.3 15h9.4"/>',
    guideline: '<path d="M6 3.8h9a2.4 2.4 0 0 1 2.4 2.4v14H8.4A2.4 2.4 0 0 1 6 17.8V3.8Z"/><path d="M6 17.8a2.4 2.4 0 0 1 2.4-2.4h9"/><path d="M9 7.8h5.2M9 11.2h4"/>',
    grid: '<rect x="3.8" y="3.8" width="7" height="7" rx="2"/><rect x="13.2" y="3.8" width="7" height="7" rx="2"/><rect x="3.8" y="13.2" width="7" height="7" rx="2"/><rect x="13.2" y="13.2" width="7" height="7" rx="2"/>',
    bookmark: '<path d="M7 4.5h10a1 1 0 0 1 1 1V20l-6-4-6 4V5.5a1 1 0 0 1 1-1Z"/>',
    about: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.8v.2"/>',
    search: '<circle cx="10.8" cy="10.8" r="6.8"/><path d="m16 16 4.6 4.6"/>',
    external: '<path d="M14 4h6v6M20 4l-9 9"/><path d="M18 14v5.2a.8.8 0 0 1-.8.8H5.8a.8.8 0 0 1-.8-.8V7.8a.8.8 0 0 1 .8-.8H11"/>',
    arrowLeft: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    arrowRight: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    arrowUpRight: '<path d="M7 17 17 7M9 7h8v8"/>',
    sparkles: '<path d="m12 3 1.6 4.7L18 9.5l-4.4 1.8L12 16l-1.6-4.7L6 9.5l4.4-1.8L12 3Z"/><path d="m19 15 .7 2.1L22 18l-2.3.8L19 21l-.7-2.2L16 18l2.3-.9L19 15Z"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.3 2"/>',
    building: '<path d="M4 20h16M6 20V5h8v15M14 9h4v11M9 8h2M9 12h2M9 16h2"/>',
    chevronDown: '<path d="m6 9 6 6 6-6"/>',
    chevronRight: '<path d="m9 6 6 6-6 6"/>',
    shield: '<path d="M12 3.5 19 6v5.3c0 4.4-2.8 7.7-7 9.2-4.2-1.5-7-4.8-7-9.2V6l7-2.5Z"/><path d="m9 12 2.2 2.2L15 10.4"/>',
    target: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1"/>',
    layers: '<path d="m12 4 8 4.2-8 4.2-8-4.2L12 4ZM4 12.2l8 4.2 8-4.2M4 16.2l8 4.2 8-4.2"/>',
    link: '<path d="M10 14a3.6 3.6 0 0 0 5.1 0l2.1-2.1a3.6 3.6 0 0 0-5.1-5.1L10.8 8M14 10a3.6 3.6 0 0 0-5.1 0l-2.1 2.1a3.6 3.6 0 0 0 5.1 5.1l1.3-1.2"/>',
    check: '<path d="m5 12.5 4.4 4.4L19 6.8"/>',
    moon: '<path d="M20 15.2A8.2 8.2 0 0 1 8.8 4 8.2 8.2 0 1 0 20 15.2Z"/>',
    refresh: '<path d="M20 7v5h-5M4 17v-5h5"/><path d="M6.3 8.3A7.2 7.2 0 0 1 19.5 11M5 13a7.2 7.2 0 0 0 12.7 3.7"/>',
    calendar: '<rect x="4" y="5.5" width="16" height="14.5" rx="2.5"/><path d="M8 3.5v4M16 3.5v4M4 10h16"/>',
    capsule: '<path d="m8.4 4.5 11.1 11.1M5.1 7.8l11.1 11.1a3.8 3.8 0 0 0 5.4-5.4L10.5 2.4a3.8 3.8 0 0 0-5.4 5.4Z"/><path d="m10.3 2.6-3 3M14 13.7l-3 3"/>',
    comment: '<path d="M4.5 5h15a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H10l-5 3.6V17H4.5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1Z"/><path d="M8 9h8M8 12.5h5"/>',
  };
  function icon(name, size = 16) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ICONS.sparkles}</svg>`;
  }
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const num = (n) => Number(n || 0).toLocaleString('en-US');
  const safeUrl = (u) => { try { const x = new URL(String(u || '')); return ['http:', 'https:'].includes(x.protocol) ? x.href : '#'; } catch (_) { return '#'; } };
  const pad2 = (n) => String(n).padStart(2, '0');
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  const SPECIALTY_ICON = {
    oncology: 'target', cardiology: 'heart', neurology: 'brain', psychiatry: 'brain', infectious: 'shield', endocrinology: 'layers',
    respiratory: 'layer', gastroenterology: 'layers', nephrology: 'layers', hematology: 'drop', immunology: 'shield', obgyn: 'heart',
    pediatrics: 'sparkles', ophthalmology: 'eye', dermatology: 'sparkles', orthopedics: 'grid', surgery_critical: 'shield', public_health: 'building', general: 'grid',
  };
  function specIcon(sid) {
    const map = { heart: '<path d="M12 20s-7-4.3-7-9.6A4 4 0 0 1 12 7.8 4 4 0 0 1 19 10.4C19 15.7 12 20 12 20Z"/>', brain: '<path d="M9.5 5.5a3.2 3.2 0 0 0-4.7 4.5 3.2 3.2 0 0 0 2.1 5.2A3 3 0 0 0 12 18V6.8a2.8 2.8 0 0 0-2.5-1.3ZM14.5 5.5a3.2 3.2 0 0 1 4.7 4.5 3.2 3.2 0 0 1-2.1 5.2A3 3 0 0 1 12 18"/>', drop: '<path d="M12 3.8c3.2 4.4 5.5 6.9 5.5 10.2a5.5 5.5 0 0 1-11 0c0-3.3 2.3-5.8 5.5-10.2Z"/>', eye: '<path d="M3 12s3.4-5.2 9-5.2S21 12 21 12s-3.4 5.2-9 5.2S3 12 3 12Z"/><circle cx="12" cy="12" r="2.1"/>', layer: '<path d="m12 4 8 4-8 4-8-4 8-4ZM4 12l8 4 8-4M4 16l8 4 8-4"/>' };
    const n = SPECIALTY_ICON[sid] || 'layers';
    return map[n] ? `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${map[n]}</svg>` : icon(n, 18);
  }
  const CLARITY = { clear: '明确', moderate: '部分明确', unclear: '不明确', pending: '待结果' };
  const VALUE = { practice_changing: '可能改变实践', high: '高价值', moderate: '中等价值', low: '有限价值', insufficient: '信息不足' };
  const NEWEV = { yes: '新增证据', no: '非新增', uncertain: '不确定' };
  const STATUS_MAP = { Completed: '已完成', Terminated: '已终止', Recruiting: '招募中', 'Active Not Recruiting': '进行中未招募', 'Not Yet Recruiting': '尚未招募', Suspended: '暂停', Withdrawn: '已撤回', 'Unknown status': '状态未知', 'Active Not Recruiting ': '进行中未招募' };

  const state = {
    meta: null, items: [], itemMap: new Map(), specMap: {}, loading: true, error: '',
    route: { name: 'home' }, filters: { type: 'all', spec: 'all', value: 'all', sort: 'latest', insight: 'all', limit: 14 },
    bookmarks: new Set(), bookmarkOrder: [], searchOpen: false, searchQuery: '', pollTimer: 0, rafResize: 0,
    returnState: null, list: { view: '', page: 0, totalPages: 0, totalItems: 0, version: '', loading: false, error: '' }, listToken: 0,
    home: null, details: new Map(), detailBuckets: new Map(), abstracts: new Map(), abstractBuckets: new Map(),
    catalog: null, catalogMap: null,
    hot: null, hotLoading: false, hotError: '',
    weeklyIndex: null, weeklyData: null, weeklyLoading: false, weeklyError: '', weeklyReq: 0,
    routeLoading: false, routeToken: 0, pendingMeta: null,
  };
  const memCache = new Map();
  let dbPromise = null;
  const DB_NAME = 'ce-radar-v2'; const DB_STORE = 'kv';
  function openDB() {
    if (!('indexedDB' in window)) return Promise.resolve(null);
    if (!dbPromise) dbPromise = new Promise((resolve) => {
      try {
        const request = indexedDB.open(DB_NAME, 1);
        request.onupgradeneeded = () => { const db = request.result; if (!db.objectStoreNames.contains(DB_STORE)) db.createObjectStore(DB_STORE); };
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => resolve(null);
      } catch (_) { resolve(null); }
    });
    return dbPromise;
  }
  async function idbGet(key) {
    try {
      const db = await openDB(); if (!db) return null;
      return await new Promise((resolve) => { const req = db.transaction(DB_STORE, 'readonly').objectStore(DB_STORE).get(key); req.onsuccess = () => resolve(req.result ?? null); req.onerror = () => resolve(null); });
    } catch (_) { return null; }
  }
  async function idbSet(key, value) {
    try {
      const db = await openDB(); if (!db) return;
      await new Promise((resolve) => { const tx = db.transaction(DB_STORE, 'readwrite'); tx.objectStore(DB_STORE).put(value, key); tx.oncomplete = () => resolve(); tx.onerror = () => resolve(); tx.onabort = () => resolve(); });
    } catch (_) {}
  }
  async function cleanupOldCache(version) {
    try {
      const db = await openDB(); if (!db) return;
      const tx = db.transaction(DB_STORE, 'readwrite'); const store = tx.objectStore(DB_STORE); const req = store.openCursor();
      req.onsuccess = () => {
        const cursor = req.result; if (!cursor) return;
        const key = String(cursor.key);
        if (key.startsWith('ce:v2:') && key.includes('?v=') && !key.includes('?v=' + encodeURIComponent(version))) cursor.delete();
        cursor.continue();
      };
    } catch (_) {}
  }
  // 收藏只保存稳定 ID。写入失败时保留上一次成功的状态，避免误报。
  const BOOKMARK_KEY = 'ce-bookmarks';
  function readBookmarks() {
    const raw = localStorage.getItem(BOOKMARK_KEY);
    if (!raw) return [];
    let rows;
    try { rows = JSON.parse(raw); } catch (_) { return []; }
    return Array.isArray(rows) ? [...new Set(rows.filter(id => typeof id === 'string' && id.trim()))] : [];
  }
  function applyBookmarks(rows) {
    state.bookmarkOrder = rows;
    state.bookmarks = new Set(rows);
  }
  function loadBookmarks() {
    try { applyBookmarks(readBookmarks()); } catch (_) { /* 禁用存储时仍可浏览 */ }
  }
  function updateBookmarkCount() {
    const count = $('#bookmark-count');
    if (!count) return;
    count.textContent = String(state.bookmarks.size);

  }
  function syncBookmarkButtons() {
    updateBookmarkCount();
    for (const button of $$('[data-action="bookmark"]')) {
      const active = state.bookmarks.has(button.dataset.id);
      if (button.getAttribute('aria-pressed') === String(active)) continue;
      const action = active ? '取消收藏' : '收藏';
      const label = button.getAttribute('aria-label') || '';
      const title = label.includes('：') ? label.substring(label.indexOf('：') + 1) : '';
      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', String(active));
      button.setAttribute('aria-label', title ? action + '：' + title : action);
      button.title = action;
      const text = $('.bookmark-label', button);
      if (text) text.textContent = active ? '已收藏' : '收藏';
    }
  }
  function bookmarkItem(id) {
    return state.details.get(id) || state.itemMap.get(id) || state.catalogMap?.[id] || state.homeItems?.get(id);
  }
  async function ensureBookmarks() {
    const missing = state.bookmarkOrder.filter(id => !bookmarkItem(id));
    if (!missing.length) return;
    // 少量收藏按分片读取，大清单用单个索引，避免并发成百上千个请求。
    if (missing.length > 8) {
      await loadCatalog();
      return;
    }
    await Promise.allSettled(missing.map(ensureDetail));
  }
  function bookmarkRows(card) {
    return state.bookmarkOrder.map(id => {
      const item = bookmarkItem(id);
      if (item) return card(item);
      return `<div class="missing-bookmark"><span>当前快照暂未载入这条收藏 · ${esc(id)}</span>
        <button type="button" class="btn btn-sm" data-action="retry-bookmarks">重试</button>
        <button type="button" class="btn btn-sm" data-action="bookmark" aria-pressed="true" data-id="${esc(id)}">取消收藏</button></div>`;
    }).join('');
  }
  async function refreshBookmarks(focusIndex = -1) {
    syncBookmarkButtons();
    if (!state.meta || state.route.name !== 'bookmarks') return;
    const route = state.route;
    try { await ensureBookmarks(); } catch (_) { toast('收藏读取失败，已保留本机记录'); }
    if (state.route !== route || parseHash().name !== 'bookmarks') return;
    render({ silent: true });
    if (focusIndex >= 0) {
      const buttons = $$('#view [data-action="bookmark"]');
      (buttons[Math.min(focusIndex, buttons.length - 1)] || $('#view a'))?.focus({ preventScroll: true });
    }
  }
  function toggleBookmark(button) {
    const id = button.dataset.id;
    if (!id) return;
    const index = state.route.name === 'bookmarks' ? state.bookmarkOrder.indexOf(id) : -1;
    const add = button.getAttribute('aria-pressed') !== 'true';
    try {
      const next = readBookmarks().filter(key => key !== id);
      if (add) next.unshift(id);
      localStorage.setItem(BOOKMARK_KEY, JSON.stringify(next));
      applyBookmarks(next);
    } catch (_) {
      toast('本机存储不可用或空间不足，收藏未更改');
      return;
    }
    toast(add ? '已加入收藏' : '已取消收藏', 'bookmark');
    refreshBookmarks(index);
  }
  function reloadBookmarks() {
    const old = state.bookmarkOrder;
    loadBookmarks();
    if (old.length !== state.bookmarkOrder.length || old.some((id, i) => id !== state.bookmarkOrder[i])) refreshBookmarks();
  }
  window.addEventListener('storage', event => {
    if (event.key === BOOKMARK_KEY || event.key === null) reloadBookmarks();
  });
  window.addEventListener('pageshow', event => { if (event.persisted) reloadBookmarks(); });

  // 只在同一个详情目标上持续停留才预读。卡片内的书签、摘要、分类链接各自独立。
  function itemTarget(target) {
    if (!(target instanceof Element) || target.closest('button, input, summary, select, textarea, [contenteditable], [data-action]')) return '';
    const el = target.closest('a, [data-href]');
    const raw = el?.getAttribute('href') || el?.dataset.href || '';
    return raw.startsWith('#/item/') ? raw.slice(7) : '';
  }
  function bindIntent() {
    let timer, hovered = '';
    function cancel() { clearTimeout(timer); hovered = ''; }
    function request(id) {
      if (!id || !state.meta || document.hidden || navigator.connection?.saveData || navigator.connection?.effectiveType?.includes('2g')) return;
      try { ensureDetail(decodeURIComponent(id)).catch(() => {}); } catch (_) { /* 非法链接交由路由处理 */ }
    }
    function schedule(event) {
      const id = itemTarget(event.target);
      if (event.pointerType === 'touch' || id === hovered) return;
      cancel();
      if (!id) return;
      hovered = id;
      timer = setTimeout(() => {
        if (event.target.isConnected && hovered === id) request(id);
      }, 160);
    }
    document.addEventListener('pointerover', schedule, { passive: true });
    document.addEventListener('pointerout', e => {
      if (hovered && itemTarget(e.relatedTarget) !== hovered) cancel();
    }, { passive: true });
    document.addEventListener('pointerdown', e => {
      cancel();
      if (e.button === 0 && e.pointerType !== 'touch') request(itemTarget(e.target));
    }, { passive: true });
    document.addEventListener('focusin', e => { if (e.target.matches(':focus-visible') && !(e.target.closest('#view') && state.restoring)) schedule(e); });
    document.addEventListener('focusout', cancel);
    document.addEventListener('pointercancel', cancel);
    document.addEventListener('visibilitychange', cancel);
    window.addEventListener('hashchange', cancel);
    window.addEventListener('pagehide', cancel);
    // 鼠标中键在卡片空白区会被浏览器的自动滚动接管。真实链接保留原生行为。
    document.addEventListener('mousedown', e => {
      if (e.button === 1 && !e.target.closest('a, button, input, textarea, select, summary, [contenteditable], .feed-abstract, .card-abstract') &&
          e.target.closest('[data-href], [data-external]')) e.preventDefault();
    });
    document.addEventListener('auxclick', e => { if (e.button === 1) followCard(e); });
  }
  function followCard(event) {
    const target = event.target;
    if (event.defaultPrevented || event.altKey || target.closest('a, button, summary, input, textarea, select, [contenteditable], .feed-abstract, .card-abstract')) return;
    const card = target.closest('[data-href], [data-external]');
    const selection = window.getSelection();
    if (!card || (selection && !selection.isCollapsed && card.contains(selection.anchorNode))) return;
    const href = card.dataset.href || safeUrl(card.dataset.external);
    if (!href || href === '#') return;
    if (card.dataset.external || event.button === 1 || event.ctrlKey || event.metaKey || event.shiftKey) {
      window.open(href, '_blank', 'noopener,noreferrer');
    } else if (event.button === 0) {
      if (state.searchOpen) closeSearch(false);
      location.hash = href;
    }
  }

  // 返回信息与浏览器历史条目绑定。刷新详情仍可回到入口，直达链接不会借用别的列表。
  function rememberListPosition(event) {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.shiftKey || event.altKey || event.metaKey || !itemTarget(event.target)) return;
    if (state.route.name === 'detail') {
      state.returnState = history.state?.radarOrigin || state.returnState;
      return;
    }
    const selection = window.getSelection();
    if (selection && !selection.isCollapsed && !event.target.closest('a')) return;
    const saved = {
      hash: location.hash || '#/', scrollY: Math.round(window.scrollY), filters: { ...state.filters },
      page: state.list?.page, unreadOnly: state.unreadOnly, watchLimit: state.watchLimit,
      target: itemTarget(event.target), rails: $$('[data-edge-scroll]').map(el => el.scrollLeft)
    };
    state.returnState = saved;
    try { history.replaceState({ ...history.state, radarList: saved }, ''); } catch (_) { /* 保留内存中的返回位置 */ }
  }
  function enterRoute(previous, next) {
    const entry = history.state;
    if (next.name === 'detail') {
      const saved = entry?.radarOrigin || state.returnState;
      if (saved && !entry?.radarOrigin) {
        const depth = previous.name === 'detail' ? (saved.depth || 1) + 1 : 1;
        state.returnState = { ...saved, depth };
        try { history.replaceState({ ...entry, radarOrigin: state.returnState }, ''); } catch (_) { /* 仍可通过列表地址返回 */ }
      } else state.returnState = saved;
      return null;
    }
    const saved = entry?.radarList || (previous.name === 'detail' && state.returnState);
    state.returnState = null;
    if (!saved || saved.hash !== (location.hash || '#/')) return null;
    Object.assign(state.filters, saved.filters);
    if (saved.watchLimit) { state.unreadOnly = saved.unreadOnly; state.watchLimit = saved.watchLimit; }
    return saved;
  }
  function backToList() {
    const saved = history.state?.radarOrigin;
    if (saved?.depth && saved.depth < history.length) history.go(-saved.depth);
    else location.hash = state.returnState?.hash || '#/all';
  }
  function restorePosition(saved) {
    const route = state.route;
    function place() {
      if (state.route !== route || saved.hash !== (location.hash || '#/')) return;
      scrollInstant(saved.scrollY);
      $$('[data-edge-scroll]').forEach((el, i) => { if (saved.rails?.[i]) el.scrollLeft = saved.rails[i]; });
    }
    place();
    requestAnimationFrame(() => {
      place();
      if (state.route !== route || document.activeElement !== document.body) return;
      const link = $$('#view a[href^="#/item/"]').find(el => itemTarget(el) === saved.target && el.getBoundingClientRect().bottom > 0 && el.getBoundingClientRect().top < innerHeight);
      state.restoring = true;
      link?.focus({ preventScroll: true });
      state.restoring = false;
    });
  }

  function bookmarked(id) { return state.bookmarks.has(id); }
  function bookmarkBtn(item) { return `<button class="bookmark-btn${bookmarked(item.id) ? ' active' : ''}" type="button" data-action="bookmark" data-id="${esc(item.id)}" aria-label="${bookmarked(item.id) ? '取消收藏' : '收藏'}：${esc(item.assessment?.title_zh || item.title)}" aria-pressed="${bookmarked(item.id)}">${icon('bookmark', 16)}</button>`; }

  /* ---------- routing / data ---------- */
  function parseHash() {
    const raw = (location.hash || '#/').replace(/^#\/?/, '');
    if (raw.startsWith('search?')) return { name: 'home', search: Object.fromEntries(new URLSearchParams(raw.slice(7))) };
    const parts = raw.split('/').filter(Boolean).map((x) => { try { return decodeURIComponent(x); } catch (_) { return x; } });
    if (!parts.length) return { name: 'home' };
    if (parts[0] === 'item' && parts[1]) return { name: 'detail', id: parts[1] };
    if (parts[0] === 'weekly') return { name: 'weekly', week: /^\d{4}-W\d{2}$/.test(parts[1] || '') ? parts[1] : null };
    if (['all', 'trials', 'guidelines', 'conferences', 'insights', 'specialties', 'bookmarks', 'about', 'hot'].includes(parts[0])) return { name: parts[0] };
    if (parts[0] === 'specialty' && parts[1]) return { name: 'specialty', id: parts[1] };
    return { name: 'notfound' };
  }
  async function firstSnapshot() {
    const early = window.radarBoot;
    delete window.radarBoot;
    const data = (early && await early) || await fetchJSON('./data/start.json');
    try { sessionStorage.setItem('ce-boot', '1'); } catch (_) {}
    return data;
  }
  async function fetchJSON(path) {
    const r = await fetch(path, { cache: 'no-store', signal: AbortSignal.timeout?.(15000) });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.json();
  }
  const pendingFetches = new Map();
  async function fetchVersioned(path) {
    const key = state.meta?.site?.data_version + path;
    if (pendingFetches.has(key)) return pendingFetches.get(key);
    const fetching = readVersioned(path);
    pendingFetches.set(key, fetching);
    try { return await fetching; } finally { pendingFetches.delete(key); }
  }
  async function readVersioned(path) {
    const version = state.meta?.site?.data_version || '';
    const url = path + (path.includes('?') ? '&' : '?') + 'v=' + encodeURIComponent(version);
    const key = 'ce:v2:' + url;
    if (memCache.has(key)) return memCache.get(key);
    const cached = await idbGet(key);
    if (cached !== null && cached !== undefined) { memCache.set(key, cached); return cached; }
    const response = await fetch(url, { cache: 'default', signal: AbortSignal.timeout?.(15000) });
    if (!response.ok) throw new Error('HTTP ' + response.status);
    const data = await response.json();
    if (version !== state.meta?.site?.data_version) throw new Error('数据版本已切换');
    memCache.set(key, data); idbSet(key, data);
    return data;
  }
  function applyMeta(meta) {
    state.meta = meta; state.specMap = {};
    for (const s of meta?.specialties || []) state.specMap[s.id] = s;
    state.loading = false; state.error = '';
    updateStatus(); updateBookmarkCount();
  }
  async function fetchFreshMeta(initial = false) {
    const meta = await (initial ? firstSnapshot() : fetchJSON('./data/start.json')).catch(() => fetchJSON('./data/meta.json'));
    applyMeta(meta); idbSet('ce:meta', meta);
    return meta;
  }
  function resetVersionedState() {
    state.detailPromises = new Map(); state.details = new Map(); state.detailBuckets = new Map(); state.abstracts = new Map(); state.abstractBuckets = new Map();
    state.homeItems = null; state.items = []; state.itemMap = new Map(); state.listToken++;
    memCache.clear(); searchUI?.invalidate(); state.home = null; state.catalog = null; state.catalogMap = null;
    state.hot = null; state.hotLoading = false; state.hotError = '';
    state.weeklyIndex = null; state.weeklyData = null; state.weeklyLoading = false; state.weeklyError = ''; state.weeklyReq = 0;
    state.list = { view: '', page: 0, totalPages: 0, totalItems: 0, version: '', loading: false, error: '' };
  }
  async function loadHomeData() {
    const version = state.meta?.site?.data_version || '';
    if (state.home && state.home.version === version) return;
    state.home = state.meta?.home || await fetchVersioned(state.meta?.storage?.home || './data/home.json');
    const groups = ['priorities', 'latest', 'insights', 'conferences'];
    state.homeItems = new Map(groups.flatMap(group => state.home[group] || []).map(item => [item.id, item]));
  }
  async function loadCatalog() {
    if (state.catalogMap) return state.catalogMap;
    const data = await fetchVersioned(state.meta?.storage?.catalog || './data/catalog.json');
    state.catalog = data; state.catalogMap = data.items || {};
    return state.catalogMap;
  }
  async function loadHotData() {
    if (state.hot) return;
    state.hotLoading = true; state.hotError = '';
    try { state.hot = await fetchVersioned(state.meta?.storage?.hot || './data/hot.json'); }
    catch (err) { state.hotError = err.message || '热点数据加载失败'; }
    finally { state.hotLoading = false; }
  }
  async function ensureDetail(id) {
    if (!/^[a-z0-9_-]{2,128}$/i.test(id)) return null;
    const epoch = state.details;
    if (state.details.has(id)) return state.details.get(id);
    state.detailPromises = state.detailPromises || new Map();
    if (state.detailPromises.has(id)) return state.detailPromises.get(id);
    const bucket = (String(id).slice(-2) || '00').toLowerCase();
    const promise = (async () => {
      if (!state.detailBuckets.has(bucket)) {
        const data = await fetchVersioned(`${state.meta?.storage?.details_base || './data/details'}/${bucket}.json`);

        if (epoch !== state.details) return null;
        state.detailBuckets.set(bucket, data);
        for (const [key, value] of Object.entries(data || {})) state.details.set(key, value);
      }
      return state.details.get(id) || null;
    })();
    state.detailPromises.set(id, promise);
    try { return await promise; } finally { if (state.detailPromises.get(id) === promise) state.detailPromises.delete(id); }
  }
  async function ensureAbstract(id) {
    if (state.abstracts.has(id)) return state.abstracts.get(id);
    const bucket = (String(id).slice(-2) || '00').toLowerCase();
    if (!state.abstractBuckets.has(bucket)) {
      const data = await fetchVersioned(`${state.meta?.storage?.abstracts_base || './data/abstracts'}/${bucket}.json`);
      state.abstractBuckets.set(bucket, data);
      for (const [key, value] of Object.entries(data || {})) state.abstracts.set(key, value);
    }
    return state.abstracts.get(id) || '';
  }
  function decodeEntities(text) {
    const value = String(text || '');
    if (!/&(?:#x?[0-9a-f]+|[a-z]+);/i.test(value)) return value;
    const box = document.createElement('textarea'); box.innerHTML = value; return box.value;
  }
  function computeViewKey() {
    const sort = state.filters.sort === 'score' ? 'score' : 'latest';
    const r = state.route;
    if (r.name === 'all') {
      if (state.filters.type !== 'all') return `type-${state.filters.type}-${sort}`;
      if (state.filters.spec !== 'all') return `specialty-${state.filters.spec}-${sort}`;
      return `all-${sort}`;
    }
    if (r.name === 'trials') return `type-trial-${sort}`;
    if (r.name === 'guidelines') return `type-guideline-${sort}`;
    if (r.name === 'conferences') return `type-conference-${sort}`;
    if (r.name === 'specialty') return `specialty-${r.id}-${sort}`;
    if (r.name === 'insights') return `insight-${state.filters.insight}-${sort}`;
    return '';
  }
  async function fetchListPage(view, page, { reset = false, token = state.listToken } = {}) {
    const data = await fetchVersioned(`${state.meta?.storage?.index_base || './data/index'}/${view}/${page}.json`);
    if (token !== state.listToken) return false;
    if (reset) { state.items = []; state.itemMap = new Map(); }
    for (const row of data.items || []) { state.items.push(row); state.itemMap.set(row.id, row); }
    state.list = { view, page: data.page || page, totalPages: data.total_pages || 1, totalItems: data.total_items || state.items.length, version: state.meta?.site?.data_version || '', loading: false, error: '' };
    return true;
  }
  async function ensureRouteData(reset = true) {
    if (!state.meta) return;
    const r = state.route;
    if ((r.name === 'about' || r.name === 'conferences') && !state.meta.source_health) {
      const full = await fetchVersioned('./data/meta.json');
      state.meta = { ...state.meta, source_health: full.source_health, conferences: full.conferences, methodology: full.methodology };
    }
    if (r.name === 'detail') {
      try { await ensureDetail(r.id); }
      catch (_) { if (r === state.route) state.detailError = '详情加载失败，请重试'; }
      return;
    }
    if (r.name === 'weekly') { await loadWeeklyForRoute(); return; }
    if (r.name === 'home') { await loadHomeData(); return; }
    if (r.name === 'bookmarks') { try { await ensureBookmarks(); } catch (_) { toast('收藏索引暂不可用，已保留本机记录'); } return; }
    if (r.name === 'hot') { await loadHotData(); return; }
    if (['about', 'specialties', 'notfound'].includes(r.name)) return;
    const view = computeViewKey(); if (!view) return;
    const version = state.meta.site?.data_version || '';
    if (!reset && state.list.view === view && state.list.page > 0 && state.list.version === version) return;
    const token = ++state.listToken;
    state.list = { view, page: 0, totalPages: 0, totalItems: 0, version, loading: true, error: '' };
    state.items = []; state.itemMap = new Map();
    try {
      const f = state.filters;
      const combined = ['all', 'specialty', 'trials', 'guidelines'].includes(r.name) &&
        (f.value !== 'all' || (r.name === 'specialty' && f.type !== 'all') ||
         (r.name === 'all' && f.type !== 'all' && f.spec !== 'all'));
      if (combined) {
        // 组合条件需覆盖全库，避免只筛当前 40 条时出现假空结果。
        const catalog = await loadCatalog();
        if (token !== state.listToken) return;
        state.items = Object.values(catalog);
        state.items = filteredItems(r.name);
        state.itemMap = new Map(state.items.map(x => [x.id, x]));
        state.list = { view, page:1, totalPages:1, totalItems:state.items.length, version, loading:false, error:'', combined:true };
      } else await fetchListPage(view, 1, { reset: true, token });
    }
    catch (err) { if (token === state.listToken) { state.list.loading = false; state.list.error = err.message || '加载失败'; } }
  }
  async function loadNextPage() {
    if (!state.list.view || state.list.loading || state.list.page >= state.list.totalPages) return false;
    const token = state.listToken; state.list.loading = true;
    try {
      const ok = await fetchListPage(state.list.view, state.list.page + 1, { reset: false, token });
      if (ok) toast('已加载更多内容');
      return ok;
    } catch (err) { state.list.loading = false; state.list.error = err.message || '加载失败'; toast('加载更多失败，请稍后重试'); return false; }
  }
  async function refreshListView(mutator, scrollTop = false) {
    const previous = { ...state.filters };
    if (mutator) mutator();
    if (!state.meta) return;
    const previousView = state.list.view; const nextView = computeViewKey();
    const needsFetch = nextView && (nextView !== previousView || previous.value !== state.filters.value || previous.spec !== state.filters.spec || previous.type !== state.filters.type || state.list.version !== (state.meta.site?.data_version || '') || state.list.page === 0);
    if (needsFetch) {
      const token = ++state.routeToken;
      const view = $('#view'); if (view) { view.classList.add('is-refreshing'); view.setAttribute('aria-busy', 'true'); }
      try { await ensureRouteData(true); }
      catch (_) { if (token === state.routeToken && next.name === 'detail') state.detailError = '详情加载失败'; }
      if (token !== state.routeToken) return;
      state.routeLoading = false; render(); view?.classList.remove('is-refreshing'); scrollInstant(0);
    } else {
      render({ silent: true });
      if (scrollTop) scrollInstant(Math.min(window.scrollY, 240));
    }
  }
  function updateStatus() {
    const m = state.meta; if (!m) return;
    const stats = m.stats || {};
    const stamp = $('#data-stamp');
    if (stamp) stamp.textContent = m.site?.generated_at_local || '—';
    const side = $('#side-updated');
    if (side) side.textContent = `${stats.sources_total || m.source_health?.length || 0} 个信源 · ${m.site?.generated_at_local || '—'}`;
    const air = m.latest_run?.status === 'ok' ? '采集正常' : m.latest_run?.status === 'partial' ? '部分信源重试中' : '数据更新异常';
    const dot = $('.side-status .live-dot'); if (dot) dot.style.background = m.latest_run?.status === 'ok' ? 'var(--green)' : 'var(--orange)';
    const beta = $('.status-beta'); if (beta) beta.textContent = air;
  }
  async function versionCurrent() {
    const check = await fetchJSON('./data/version.json');
    if (!check.version || check.version !== state.meta?.site?.data_version) return false;
    if (check.generated_at_local && check.generated_at_local !== state.meta.site.generated_at_local) {
      state.meta.site.generated_at_local = check.generated_at_local;
      updateStatus();
    }
    return true;
  }
  async function checkForUpdate() {
    if (document.hidden || !state.meta || state.searchOpen || state.polling || state.pendingMeta) return;
    state.polling = true;
    try {
      if (await versionCurrent()) return;
      const m = await fetchJSON('./data/start.json');
      if (m.site?.data_version && m.site.data_version !== state.meta.site?.data_version) {
        const typing = Boolean(document.activeElement && /INPUT|TEXTAREA/.test(document.activeElement.tagName));
        if (state.route.name === 'detail' || typing || state.searchOpen || window.scrollY > 160 || document.hidden ||
            document.querySelector('[data-action="card-abstract"][aria-expanded="true"]')) {
          state.pendingMeta = m;
          toast('发现新版本，返回列表后自动更新');
          return;
        }
        applyMeta(m); idbSet('ce:meta', m); cleanupOldCache(m.site.data_version); resetVersionedState();
        await ensureRouteData(true); render({ silent: true });
        toast('数据已更新至最新快照');
      }
    } catch (_) {} finally { state.polling = false; }
  }
  function toast(msg) {
    const region = $('#toast-region'); if (!region) return;
    const el = document.createElement('div'); el.className = 'toast'; el.textContent = msg; region.append(el);
    setTimeout(() => el.remove(), 2600);
  }
  function scrollInstant(y) {
    const top = Math.max(0, Number(y) || 0);
    try { window.scrollTo({ top, left: 0, behavior: 'instant' }); } catch (_) { window.scrollTo(0, top); }
  }
  /* ---------- labels / helpers ---------- */
  function specialtyOf(id) { return state.specMap[id] || state.specMap.general || { id: 'general', name: '综合 / 其他', short: '综合', color: '#64748b' }; }
  function specVars(sid) { const s = specialtyOf(sid); return `--sc:${esc(s.color || '#64748b')};--tc:${esc(s.color || '#64748b')};`; }
  function assessmentOf(item) { return item.assessment || { status: 'rule', clarity_level: 'pending', evidence_value_level: 'insufficient', evidence_value_score: 0, adds_new_evidence: 'uncertain' }; }

function evidenceDimensionsHtml(a) {
  const dims = a && a.evidence_dimensions; if (!dims || typeof dims !== 'object') return '';
  const labels = { methodology_quality: '方法学质量', certainty_of_evidence: '证据确定性', clinical_impact: '临床实践影响', incremental_value: '证据增量', applicability: '适用人群', benefit_risk: '获益风险' };
  const rows = Object.entries(labels).map(([k, label]) => {
    const v = dims[k]; if (!v || typeof v !== 'object') return '';
    const score = v.score == null ? null : Number(v.score); if (score !== null && !Number.isFinite(score)) return '';
    const reason = String(v.reason || '').trim(); if (score === null && !reason) return '';
    return `<div class="ev-dim-row"><div class="ev-dim-head"><span>${esc(label)}</span><b>${score === null ? '未知' : Math.round(score)}</b></div><div class="ev-dim-track"><i style="width:${score === null ? 0 : Math.max(3, Math.min(100, score))}%"></i></div>${reason ? `<p>${esc(reason)}</p>` : ''}</div>`;
  }).filter(Boolean);
  return rows.length ? `<div class="ev-dimensions"><div class="ev-dim-title">分项证据评估<span>0–100 · 未知维度保留为空</span></div><div class="ev-dim-grid">${rows.join('')}</div></div>` : '';
}
  function titleOf(item) { const a = assessmentOf(item); return a.title_zh || item.title; }
  function summaryOf(item, fallbackLimit = 240) {
    const a = assessmentOf(item);
    if (a.summary_zh) return a.summary_zh;
    if (item.item_type === 'trial' && (item.trial_results?.outcome_line || item.summary_fallback || '')) return item.trial_results?.outcome_line || item.summary_fallback;
    return String(item.summary_fallback || item.abstract || '').slice(0, fallbackLimit);
  }
  function typeLabel(item) { return ({ trial: '临床试验', guideline: '临床指南', conference: '会议报告', drug_news: '新药资讯', commentary: '临床解读', research: item.research_label || '期刊研究' })[item.item_type] || '临床证据'; }
  function badgeType(item) { return item.item_type === 'trial' ? `<span class="badge badge-trial">${icon('trial', 11)}${(item.trial_results?.ongoing) ? '在研关键试验' : '临床试验结果'}</span>` : item.item_type === 'conference' ? `<span class="badge badge-conference">${icon('calendar', 11)}${esc((item.conference || {}).abbr || '会议')} ${esc((item.conference || {}).year || '')}</span>` : item.item_type === 'drug_news' ? `<span class="badge badge-drug">${icon('capsule', 11)}${esc(item.news_label || '新药资讯')}</span>` : item.item_type === 'commentary' ? `<span class="badge badge-commentary">${icon('comment', 11)}${esc(item.commentary_label || '临床解读')}</span>` : item.item_type === 'research' ? `<span class="badge badge-guideline">${icon('sparkles', 11)}${esc(item.research_label || '期刊研究')}</span>` : `<span class="badge badge-guideline">${icon('guideline', 11)}${esc(item.guideline?.guideline_type || '临床指南')}</span>`; }
  function clarityChip(a) { return `<span class="assess-chip clarity-${esc(a.clarity_level || 'pending')}">${icon('check', 10)}结论明确性：${CLARITY[a.clarity_level] || '待评估'}</span>`; }
  function valueChip(a) { return `<span class="assess-chip value-${esc(a.evidence_value_level || 'insufficient')}">${icon('sparkles', 10)}证据价值：${VALUE[a.evidence_value_level] || '待评估'}${a.status === 'ai' ? ` ${a.evidence_value_score ?? '—'}/100` : ''}</span>`; }
  function newChip(a) { return `<span class="assess-chip new-${esc(a.adds_new_evidence || 'uncertain')}">${icon('layers', 10)}${NEWEV[a.adds_new_evidence] || '不确定'}</span>`; }
  function statusText(s) { return STATUS_MAP[s] || s || '—'; }
  function aiBadge(a) { return a.status === 'ai' ? '<span class="badge badge-ai">AI 循证评估</span>' : '<span class="badge badge-rule">规则预评 · AI 排队中</span>'; }
  function metaIcon(name) { return icon(name, 13); }
  function timeText(value) {
    const d = new Date(value || ''); if (isNaN(d.getTime())) return '—';
    const diff = Math.max(0, Date.now() - d.getTime()), day = 86400000;
    if (diff < 3600000) return `${Math.max(1, Math.round(diff / 60000))} 分钟前`;
    if (diff < day) return `${Math.round(diff / 3600000)} 小时前`;
    if (diff < 30 * day) return `${Math.round(diff / day)} 天前`;
    return d.toLocaleDateString('zh-CN', { year: 'numeric', month: 'short', day: 'numeric' });
  }
  function dateText(value) { const d = new Date(value || ''); return isNaN(d.getTime()) ? '—' : d.toLocaleDateString('zh-CN', { year: 'numeric', month: 'short', day: 'numeric' }); }

  /* ---------- cards ---------- */
  function itemCard(item) {
    const s = specialtyOf(item.specialty_id); const a = assessmentOf(item); const score = Number(a.evidence_value_score || 0);
    const zh = a.title_zh || ''; const summary = summaryOf(item);
    return `<article class="item-card" data-href="#/item/${encodeURIComponent(item.id)}" style="${specVars(item.specialty_id)}">
      <div class="item-main">
        <div class="item-top">${badgeType(item)}<span class="badge badge-spec">${esc(s.short || s.name)}</span>${item.trial_results?.has_results ? '<span class="badge badge-soft">已公开结果</span>' : item.trial_results?.ongoing ? '<span class="badge badge-soft">尚无结果</span>' : ''}</div>
        <a class="item-title" href="#/item/${encodeURIComponent(item.id)}"${zh ? ` title="${esc(item.title)}"` : ''} lang="${zh ? 'zh-CN' : 'en'}">${esc(zh || item.title)}</a>
        ${zh ? `<div class="item-title-en" lang="en">${esc(item.title)}</div>` : ''}
        ${summary ? `<p class="item-summary" lang="${a.summary_zh ? 'zh-CN' : 'en'}">${esc(summary)}</p>` : ''}
        <div class="item-assess">${clarityChip(a)}${valueChip(a)}${newChip(a)}</div>
        <div class="card-abstract-wrap"><button class="card-abstract-toggle" type="button" data-action="card-abstract" data-id="${esc(item.id)}" aria-expanded="false">${icon('guideline', 11)}原文摘要</button><div class="card-abstract" hidden></div></div>
        <div class="item-foot"><span class="org">${esc(item.organization || item.source_name || '')}</span><span class="sep">·</span><span>${esc(item.venue || '')}</span><span class="sep">·</span><span>${esc(timeText(item.published_at))}</span>${item.item_type === 'trial' && item.phase_label ? `<span class="sep">·</span><span>${esc(item.phase_label)} 期</span>` : ''}</div>
      </div>
      <div class="item-side"><div class="score-mini" title="${a.status === 'ai' ? 'AI 证据价值评分' : '规则预评，AI 评估待完成'}"><strong>${a.status === 'ai' ? Math.round(score) : '—'}</strong><small>${a.status === 'ai' ? '证据价值 /100' : '待 AI 评估'}</small><div class="score-mini-bar"><span style="width:${Math.max(4, Math.min(100, score))}%"></span></div></div>${bookmarkBtn(item)}</div>
    </article>`;
  }
  function priorityCard(item) {
    const a = assessmentOf(item); const s = specialtyOf(item.specialty_id);
    return `<article class="priority-card" data-href="#/item/${encodeURIComponent(item.id)}" style="${specVars(item.specialty_id)}">
      <div class="item-top">${badgeType(item)}<span class="badge badge-spec">${esc(s.short || s.name)}</span>${bookmarkBtn(item)}</div>
      <a class="item-title" href="#/item/${encodeURIComponent(item.id)}"${a.title_zh ? ` title="${esc(item.title)}"` : ''} lang="${a.title_zh ? 'zh-CN' : 'en'}">${esc(titleOf(item))}</a>
      <p class="item-summary" lang="${a.summary_zh ? 'zh-CN' : 'en'}">${esc(summaryOf(item, 280))}</p>
      <div class="priority-bottom"><div class="item-assess">${clarityChip(a)}${newChip(a)}</div><span class="priority-score">${a.status === 'ai' ? Math.round(a.evidence_value_score || 0) : '—'}<small>价值 /100</small></span></div>
    </article>`;
  }
  function specCard(s) {
    return `<a class="spec-card" href="#/specialty/${encodeURIComponent(s.id)}" style="--sc:${esc(s.color)}">
      <span class="spec-icon">${specIcon(s.id)}</span><span class="spec-name">${esc(s.name)}</span>
      <span class="spec-count">${num(s.count)} 条${s.high_value ? ` · ${num(s.high_value)} 高价值` : ''}</span>
    </a>`;
  }

  /* ---------- pages ---------- */
  function homePage() {
    const m = state.meta, stats = m.stats || {};
    const home = state.home || {};
    const priorities = home.priorities || [];
    const hasHigh = priorities.length > 0 && priorities.some((x) => ['practice_changing', 'high'].includes(assessmentOf(x).evidence_value_level));
    const latest = home.latest || [];
    const allSpecs = (m.specialties || []).filter((s) => s.count > 0).sort((a, b) => b.count - a.count);
    return `<div class="page view-enter">
      <section class="hero-card" aria-label="站点概览">
        <div class="hero-main"><div><h1 class="hero-title">临床证据雷达</h1></div>
        <svg class="echo-wave" viewBox="0 0 180 64" fill="none" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true" focusable="false">
          <path d="M2 33C43 33 45 10 77 23S106 46 132 39 148 33 178 33" stroke="var(--green)" opacity=".6"/>
          <path d="M2 33H38Q45 33 49 25T58 33L67 51 83 6 97 57 108 33H130Q138 33 142 28T152 33H178" stroke="var(--signal)"/>
          <circle cx="178" cy="32" r="2.6" fill="var(--signal)"/>
        </svg>
          <div class="hero-actions"><button type="button" class="btn btn-primary" data-action="track">检索与追踪 ${icon("arrowRight",14)}</button><a class="btn" href="#/all">${icon('all', 14)}全部证据</a><a class="btn" href="#/about">方法与信源${icon('arrowRight', 13)}</a></div></div>
        <div class="hero-metrics">
          <div class="metric"><span class="metric-value num">${num(stats.total)}</span><span class="metric-label">追踪记录</span></div>
          <div class="metric"><span class="metric-value num">${num(stats.trials)}</span><span class="metric-label">关键临床试验</span></div>
          <div class="metric"><span class="metric-value num">${num(stats.guidelines)}</span><span class="metric-label">临床指南 / 共识</span></div>
          <div class="metric"><span class="metric-value num">${num(stats.ai_assessed)}</span><span class="metric-label">AI 已评估</span></div>
          <div class="metric"><span class="metric-value num">${num(stats.with_results)}</span><span class="metric-label">已公开结果</span></div>
        </div>
        <div class="hero-foot"><span>${metaIcon('clock')}<time id="data-stamp">${esc(m.site?.generated_at_local || '—')}</time> 更新 · 北京时间</span></div>
      </section>
      ${priorities.length ? `<section class="section"><div class="section-head"><div><h2 class="section-title">${hasHigh ? '近期研究与指南' : '最新证据'}</h2></div><a class="section-link" href="#/all">查看全部${icon('arrowRight', 13)}</a></div><div class="priority-grid">${priorities.map(priorityCard).join('')}</div></section>` : ''}
      <section class="section"><div class="section-head"><div><h2 class="section-title">按学科浏览</h2></div><a class="section-link" href="#/specialties">全部学科${icon('arrowRight', 13)}</a></div>
        <div class="rail-shell"><button class="rail-control rail-prev" data-action="rail-scroll" data-value="-1" type="button" aria-label="向左查看更多学科" disabled>${icon('chevronRight', 15)}</button><div class="specialty-rail" data-edge-scroll>${allSpecs.map(specCard).join('')}</div><button class="rail-control rail-next" data-action="rail-scroll" data-value="1" type="button" aria-label="向右查看更多学科" disabled>${icon('chevronRight', 15)}</button></div>
      </section>
      ${(() => { const confItems = home.conferences || []; return confItems.length ? `<section class="section"><div class="section-head"><div><h2 class="section-title">会议报告</h2></div><a class="section-link" href="#/conferences">会议日历${icon('arrowRight', 13)}</a></div><div class="evidence-list">${confItems.map(itemCard).join('')}</div></section>` : ''; })()}
      ${(() => { const insightItems = home.insights || []; return insightItems.length ? `<section class="section"><div class="section-head"><div><h2 class="section-title">新药资讯与临床解读</h2></div><a class="section-link" href="#/insights">查看全部${icon('arrowRight', 13)}</a></div><div class="priority-grid">${insightItems.map(priorityCard).join('')}</div></section>` : ''; })()}
      <section class="section"><div class="section-head"><div><h2 class="section-title">近期更新</h2></div><a class="section-link" href="#/all">全部动态${icon('arrowRight', 13)}</a></div><div class="evidence-list">${latest.map(itemCard).join('')}</div><div class="load-more"><a class="btn btn-sm" href="#/all">查看全部 ${num(stats.total)} 条记录${icon('arrowRight', 12)}</a></div></section>
    </div>`;
  }
  function filteredItems(pageType = 'all') {
    const f = state.filters; let pool = state.items.slice();
    const forcedType = pageType === 'all' || pageType === 'specialty' ? null : (pageType === 'trials' ? 'trial' : pageType === 'guidelines' ? 'guideline' : pageType === 'conferences' ? 'conference' : pageType);
    const type = forcedType || (pageType === 'specialty' ? (f.type === 'all' ? null : f.type) : f.type);
    if (type && type !== 'all') pool = pool.filter((x) => x.item_type === type);
    if (pageType === 'specialty' && state.route.id) pool = pool.filter((x) => x.specialty_id === state.route.id);
    if (f.spec !== 'all' && pageType === 'all') pool = pool.filter((x) => x.specialty_id === f.spec);
    if (f.value !== 'all') {
      pool = pool.filter((x) => {
        const a = assessmentOf(x); const lvl = a.evidence_value_level;
        if (f.value === 'practice_changing') return lvl === 'practice_changing';
        if (f.value === 'high') return lvl === 'practice_changing' || lvl === 'high';
        if (f.value === 'moderate') return lvl === 'moderate';
        if (f.value === 'low') return lvl === 'low' || lvl === 'insufficient';
        return true;
      });
    }
    pool.sort(f.sort === 'score' ? (a, b) => (assessmentOf(b).evidence_value_score || 0) - (assessmentOf(a).evidence_value_score || 0) || String(b.published_at || '').localeCompare(String(a.published_at || '')) : (a, b) => String(b.published_at || '').localeCompare(String(a.published_at || '')));
    return pool;
  }
  function toolbar(pageType) {
    const f = state.filters; const forced = ['trials', 'guidelines'].includes(pageType); const hideSpec = pageType !== 'all';
    const typeSeg = forced ? '' : `<div class="segmented" role="group" aria-label="内容类型">${[['all', '全部'], ['trial', '临床试验'], ['guideline', '临床指南'], ['conference', '会议报告'], ['drug_news', '新药资讯'], ['commentary', '临床解读'], ['research', '期刊研究']].map(([v, l]) => `<button class="seg-btn${f.type === v ? ' active' : ''}" type="button" data-action="set-type" data-value="${v}" aria-pressed="${f.type === v}">${l}</button>`).join('')}</div>`;
    const sortSeg = `<div class="segmented" role="group" aria-label="排序方式">${[['latest', '最新'], ['score', '证据价值']].map(([v, l]) => `<button class="seg-btn${f.sort === v ? ' active' : ''}" type="button" data-action="set-sort" data-value="${v}" aria-pressed="${f.sort === v}">${l}</button>`).join('')}</div>`;
    const values = [['all', '全部价值'], ['practice_changing', '可能改变实践'], ['high', '高价值及以上'], ['moderate', '中等价值'], ['low', '有限 / 信息不足']];
    const valChips = values.map(([v, l]) => `<button class="chip${f.value === v ? ' active' : ''}" type="button" data-action="set-value" data-value="${v}" aria-pressed="${f.value === v}">${l}</button>`).join('');
    const specs = hideSpec ? '' : `<div class="chip-scroll" role="group" aria-label="医学学科">${[['all', '全部学科'], ...(state.meta.specialties || []).filter((s) => s.count > 0).map((s) => [s.id, s.short || s.name])].map(([v, l]) => `<button class="chip${f.spec === v ? ' active' : ''}" type="button" data-action="set-spec" data-value="${v}" aria-pressed="${f.spec === v}">${esc(l)}</button>`).join('')}</div>`;
    return `<div class="toolbar"><div class="toolbar-row">${typeSeg}<div style="display:flex;gap:7px;flex-wrap:wrap">${sortSeg}</div></div>${specs}<div class="chip-scroll" role="group" aria-label="证据价值筛选">${valChips}</div></div>`;
  }
  function listPage(title, eyebrow, pageType) {
    const pool = filteredItems(pageType); const visible = state.list.combined ? pool.slice(0, state.filters.limit) : pool;
    const hasMore = state.list.combined ? visible.length < pool.length : state.list.page < state.list.totalPages;
    const more = hasMore ? `<div class="load-more"><button class="btn btn-sm" type="button" data-action="load-more" ${state.list.loading ? 'disabled' : ''}>${state.list.loading ? '正在加载…' : `加载更多${icon('chevronDown', 13)}`}</button></div>` : '';
    const empty = `<div class="empty-state"><strong>没有符合条件的记录</strong><p>可以切换筛选条件，或查看全部学科。</p><button class="btn btn-sm" type="button" data-action="reset-filters">${icon('refresh', 13)}重置筛选</button></div>`;
    return `<div class="page view-enter"><header class="page-header"><span class="eyebrow">${esc(eyebrow)}</span><h1 class="page-title">${esc(title)}</h1></header>${toolbar(pageType)}<div class="result-line"><span>已显示 ${num(visible.length)} / ${num(state.list.totalItems)} 条</span></div>${state.list.error ? `<div class="empty-state"><strong>部分数据暂时未抵达</strong><p>${esc(state.list.error)}</p><button class="btn btn-sm" type="button" data-action="retry-list">${icon('refresh', 13)}重试</button></div>` : visible.length ? `<div class="evidence-list">${visible.map(itemCard).join('')}</div>` : empty}${hasMore && state.list.error ? '' : more}</div>`;
  }
  function allPage() { return listPage('全部证据', 'EVIDENCE LIBRARY', 'all'); }
  function trialsPage() { return listPage('关键临床试验', 'KEY TRIALS', 'trials'); }
  function guidelinesPage() { return listPage('临床指南', 'CLINICAL GUIDELINES', 'guidelines'); }
  function conferencesPage() {
    const m = state.meta; const confs = m.conferences || []; const items = state.items.filter((x) => x.item_type === 'conference');
    const hasMore = state.list.page < state.list.totalPages;
    const more = hasMore ? `<div class="load-more"><button class="btn btn-sm" type="button" data-action="load-more" ${state.list.loading ? 'disabled' : ''}>${state.list.loading ? '正在加载…' : `加载更多${icon('chevronDown', 13)}`}</button></div>` : '';
    const tiles = confs.map((c) => {
      const s = specialtyOf(c.field);
      return `<div class="conf-tile" style="--sc:${esc(s.color)}"><div class="conf-tile-top"><span class="conf-abbr">${esc(c.abbr)}</span><span class="conf-field">${esc(s.short || s.name)}</span></div><h3>${esc(c.name)}</h3><p class="conf-org">${esc(c.org)}</p><div class="conf-when"><span>${icon('calendar', 12)}${esc(c.month)}</span><span>${esc(c.region)}</span></div><div class="conf-foot">${c.latest_id ? `<a href="#/item/${encodeURIComponent(c.latest_id)}">${esc(c.latest_title || '近期会议报告')}</a>` : '<span class="muted">暂无报道 · 持续追踪</span>'}<a class="conf-site" href="${esc(safeUrl(c.homepage))}" target="_blank" rel="noopener noreferrer" aria-label="${esc(c.abbr)} 官网">${icon('external', 13)}</a></div></div>`;
    }).join('');
    return `<div class="page view-enter"><header class="page-header"><span class="eyebrow">CONFERENCES & DATA</span><h1 class="page-title">关键临床会议</h1><p class="page-subtitle">按往年月份排列，确切日期以大会官网为准。</p></header>
      <div class="section-head"><div><h2 class="section-title">会议日历</h2><p class="section-sub">${confs.length} 场会议 · ${Number((m.stats || {}).conferences || items.length)} 篇会议报告</p></div></div>
      <div class="conf-grid">${tiles}</div>
      <section class="section"><div class="section-head"><div><h2 class="section-title">近期会议报告</h2><p class="section-sub">会议摘要与同行评议全文可能有差异。</p></div><a class="section-link" href="#/all">全部证据${icon('arrowRight', 13)}</a></div>${items.length ? `<div class="evidence-list">${items.map(itemCard).join('')}</div>` : `<div class="empty-state"><strong>暂无会议报告</strong><p>公开会议报道正在持续采集，稍后再来查看。</p></div>`}${more}</section></div>`;
  }
  function insightsPage() {
    const f = state.filters;
    const groups = [['all', '全部'], ['drug_news', '药企与新药'], ['tech_blog', '技术博客'], ['wechat', '微信解读']];
    const basePool = state.items.filter((x) => x.item_type === 'drug_news' || x.item_type === 'commentary');
    const totalInsight = Number((state.meta.stats || {}).drug_news || 0) + Number((state.meta.stats || {}).commentary || 0); let pool = basePool;
    if (f.insight === 'drug_news') pool = pool.filter((x) => x.item_type === 'drug_news');
    else if (f.insight === 'tech_blog') pool = pool.filter((x) => x.commentary_group === 'tech_blog');
    else if (f.insight === 'wechat') pool = pool.filter((x) => x.commentary_group === 'wechat');
    pool.sort(f.sort === 'score' ? (a, b) => (assessmentOf(b).evidence_value_score || 0) - (assessmentOf(a).evidence_value_score || 0) || String(b.published_at || '').localeCompare(String(a.published_at || '')) : (a, b) => String(b.published_at || '').localeCompare(String(a.published_at || '')));
    const visible = pool;
    const tabs = groups.map(([v, l]) => `<button class="seg-btn${f.insight === v ? ' active' : ''}" type="button" data-action="set-insight" data-value="${v}" aria-pressed="${f.insight === v}">${l}${v === 'all' ? ` <span class="chip-count">${totalInsight}</span>` : ''}</button>`).join('');
    const sortSeg = `<div class="segmented" role="group" aria-label="排序方式">${[['latest', '最新'], ['score', '证据价值']].map(([v, l]) => `<button class="seg-btn${f.sort === v ? ' active' : ''}" type="button" data-action="set-sort" data-value="${v}" aria-pressed="${f.sort === v}">${l}</button>`).join('')}</div>`;
    const hasMore = state.list.page < state.list.totalPages;
    const more = hasMore ? `<div class="load-more"><button class="btn btn-sm" type="button" data-action="load-more" ${state.list.loading ? 'disabled' : ''}>${state.list.loading ? '正在加载…' : `加载更多${icon('chevronDown', 13)}`}</button></div>` : '';
    return `<div class="page view-enter"><header class="page-header"><span class="eyebrow">INDUSTRY & INTERPRETATION</span><h1 class="page-title">新药与解读</h1><p class="page-subtitle">解读仅供参考，请核对原始研究和监管文件。</p></header>
      <div class="toolbar"><div class="toolbar-row"><div class="segmented" role="group" aria-label="资讯类型">${tabs}</div>${sortSeg}</div></div>
      <div class="result-line"><span>已显示 ${num(visible.length)} / ${num(state.list.totalItems)} 条 · 药企/新药 ${num((state.meta.stats || {}).drug_news)} · 解读 ${num((state.meta.stats || {}).commentary)}</span><span>${f.sort === 'score' ? '按预评得分排序' : '按发布时间倒序'}</span></div>
      ${state.list.error ? `<div class="empty-state"><strong>部分数据暂时未抵达</strong><p>${esc(state.list.error)}</p><button class="btn btn-sm" type="button" data-action="retry-list">${icon('refresh', 13)}重试</button></div>` : visible.length ? `<div class="evidence-list">${visible.map(itemCard).join('')}</div>` : `<div class="empty-state"><strong>暂时没有符合条件的资讯</strong><p>切换分类查看其他新药资讯与临床解读。</p><button class="btn btn-sm" type="button" data-action="reset-filters">${icon('refresh', 13)}重置筛选</button></div>`}${more}
    </div>`;
  }
  function specialtiesPage() {
    const specs = (state.meta.specialties || []).slice().sort((a, b) => (b.count || 0) - (a.count || 0));
    return `<div class="page view-enter"><header class="page-header"><span class="eyebrow">SPECIALTIES</span><h1 class="page-title">医学学科</h1></header><div class="specialties-grid">${specs.map((s, i) => `<a class="spec-tile" href="#/specialty/${encodeURIComponent(s.id)}" style="--sc:${esc(s.color)}"><div class="spec-tile-top"><span class="spec-tile-icon">${specIcon(s.id)}</span><span class="spec-tile-index">${pad2(i + 1)}</span></div><h2>${esc(s.name)}</h2><div class="spec-tile-stats"><span><b>${num(s.trials)}</b> 项试验</span><span><b>${num(s.guidelines)}</b> 份指南</span><span><b>${num(s.high_value)}</b> 高价值</span></div><p class="spec-tile-latest">${s.latest_title ? `最新 · ${esc(s.latest_title)}` : '暂无记录，持续追踪中'}</p></a>`).join('')}</div></div>`;
  }
  function specialtyPage() {
    const s = specialtyOf(state.route.id);
    if (!state.specMap[state.route.id]) return notFoundPage('没有找到这个医学学科。');
    const pool = filteredItems('specialty');
    const visible = state.list.combined ? pool.slice(0, state.filters.limit) : pool;
    const hasMore = state.list.combined ? visible.length < pool.length : state.list.page < state.list.totalPages;
    const more = hasMore ? `<div class="load-more"><button class="btn btn-sm" type="button" data-action="load-more" ${state.list.loading ? 'disabled' : ''}>${state.list.loading ? '正在加载…' : `加载更多${icon('chevronDown', 13)}`}</button></div>` : '';
    const body = state.list.error ? `<div class="empty-state"><strong>部分数据暂时未抵达</strong><p>${esc(state.list.error)}</p><button class="btn btn-sm" type="button" data-action="retry-list">${icon('refresh', 13)}重试</button></div>` : pool.length ? `<div class="evidence-list">${visible.map(itemCard).join('')}</div>` : `<div class="empty-state"><strong>当前已加载的页面没有符合条件的记录</strong><p>可以切换筛选条件，或继续加载更多页。</p><button class="btn btn-sm" type="button" data-action="reset-filters">${icon('refresh', 13)}重置筛选</button></div>`;
    return `<div class="page view-enter" style="${specVars(s.id)}"><header class="page-header"><span class="eyebrow">MEDICAL SPECIALTY</span><h1 class="page-title">${esc(s.name)}</h1><p class="page-subtitle">${num(s.count || 0)} 条证据记录 · ${num(s.trials || 0)} 项临床试验 · ${num(s.guidelines || 0)} 份指南/共识</p></header>${toolbar('specialty')}<div class="result-line"><span>已显示 ${num(visible.length)} / ${num(state.list.totalItems)} 条</span></div>${body}${more}</div>`;
  }
  function bookmarksPage() {
    const items = state.bookmarkOrder;
    return `<div class="page view-enter"><header class="page-header"><span class="eyebrow">READING LIST</span><h1 class="page-title">我的收藏</h1><p class="page-subtitle">本机浏览器 · ${items.length} 条</p></header>${items.length ? `<div class="evidence-list">${bookmarkRows(itemCard)}</div>` : `<div class="empty-state"><strong>还没有收藏</strong><p>点击书签即可收藏。</p><a class="btn btn-primary btn-sm" href="#/all">全部证据</a></div>`}</div>`;
  }
  function detailPage(id) {
    const item = bookmarkItem(id);
    if (state.detailError && !item) return errorPage(state.detailError);
    if (!item) return notFoundPage('这条记录可能已被新的快照替换，或链接有误。');
    const a = assessmentOf(item), s = specialtyOf(item.specialty_id), zh = a.title_zh || '';
    const isTrial = item.item_type === 'trial'; const isGuideline = item.item_type === 'guideline';
    const kv = [];
    if (isTrial) {
      kv.push(['登记号', item.nct_id || '—'], ['登记状态', statusText(item.status)], ['研究分期', item.phase_label ? item.phase_label + ' 期' : '—'], ['计划入组', item.enrollment ? num(item.enrollment) + ' 人' : '—'], ['申办方', item.organization || '—'], ['疾病 / 条件', (item.conditions || []).join('；') || '—'], ['干预措施', (item.interventions || []).join('；') || '—'], ['结果首次公开', item.trial_results?.results_first_post_date ? dateText(item.trial_results.results_first_post_date) : '尚未公开'], ['首次收录', dateText(item.first_seen_at)]);
    } else if (isGuideline) {
      kv.push(['发布机构 / 学会', item.organization || '—'], ['期刊', item.venue || '—'], ['文献类型', item.guideline?.guideline_type || '临床指南'], ['发表日期', dateText(item.published_at)], ['PMID', item.pmid || '—'], ['DOI', item.doi || '—']);
    } else if (item.item_type === 'conference') {
      const c = item.conference || {};
      kv.push(['会议', `${c.name || ''} ${c.year || ''}`.trim() || item.venue || '—'], ['主办机构', c.org || item.organization || '—'], ['会议报告', c.headline || item.title || '—'], ['报告日期', dateText(item.published_at)], ['来源', item.source_name || '会议公开报道']);
    } else {
      if (item.item_type === 'research') {
        kv.push(['期刊', item.venue || '—'], ['收录类型', item.research_label || '期刊研究'], ['PMID', item.pmid || '—'], ['DOI', item.doi || '—']);
      } else if (item.source_kind === 'regulator_news') {
        kv.push(['来源', item.organization], ['记录类型', item.news_label], ['说明', '请按原始文件区分审评意见、正式批准和后续更新。']);
      } else kv.push(['发布机构 / 来源', item.organization || item.source_name || '—'], ['来源栏目', item.venue || item.source_name || '—'], ['内容类型', item.news_label || item.commentary_label || '资讯 / 解读'], ['发布日期', dateText(item.published_at)], ['内容属性', item.item_type === 'commentary' ? '二手解读，非原始证据' : '企业 / 媒体资讯，需核对一手数据'], ['线索方向', item.commentary_group === 'wechat' ? '微信公众号' : item.commentary_group === 'tech_blog' ? '技术博客' : item.news_group === 'regulator' ? '监管机构' : '药企 / 产业媒体']);
    }
    const kvHtml = kv.map(([k, v]) => `<div class="kv"><small>${esc(k)}</small><p>${esc(v)}</p></div>`).join('');
    const outcomes = (item.trial_results?.primary_outcomes || []);
    const outcomesHtml = outcomes.map((o) => {
      const vals = (o.measurements || []).map((m) => `<div class="outcome-value"><span>${esc(m.group || m.group_id || '组')}</span><strong>${esc(m.value)}${o.unit ? ' ' + esc(o.unit) : ''}${m.lower && m.upper ? ` <small>(${esc(m.lower)}–${esc(m.upper)})</small>` : ''}</strong></div>`).join('');
      const stats = (o.analyses || []).map((q) => [q.param_type && q.param_value ? `${q.param_type} ${q.param_value}` : '', q.p_value ? `P ${q.p_value}` : '', q.ci_lower && q.ci_upper ? `${q.ci_pct || 95}% CI ${q.ci_lower}–${q.ci_upper}` : '', q.non_inferiority || ''].filter(Boolean).join(' · ')).filter(Boolean).map((x) => `<span>${esc(x)}</span>`).join('');
      return `<div class="outcome-card"><div class="outcome-title">${esc(o.title || '主要结局')}</div>${o.description ? `<p class="outcome-desc">${esc(o.description)}</p>` : ''}${vals ? `<div class="outcome-values">${vals}</div>` : ''}${stats ? `<div class="outcome-stat">${stats}</div>` : ''}${o.time_frame ? `<div class="outcome-desc" style="margin-top:6px">随访时点：${esc(o.time_frame)}</div>` : ''}</div>`;
    }).join('');
    const assessmentHtml = `<section class="ai-card" aria-label="AI 循证评估">
      <div class="ai-card-head"><h2 class="ai-card-title">${icon('sparkles', 16)}AI 循证评估</h2>${aiBadge(a)}</div>
      <p class="ai-summary" lang="${a.title_zh ? 'zh-CN' : 'en'}">${esc(a.summary_zh || summaryOf(item))}</p>
      <div class="ai-grid ai-panels-3">
        <div class="ai-panel"><small>${isGuideline ? '推荐明确性' : '结论明确性'}</small><strong><span class="assess-chip clarity-${esc(a.clarity_level || 'pending')}">${CLARITY[a.clarity_level] || '待评估'}</span></strong><p>${esc(a.clarity_reason_zh || '等待 AI 进一步评估。')}</p></div>
        <div class="ai-panel"><small>证据价值</small><div class="ai-score-row"><span class="ai-score">${a.status === 'ai' ? Math.round(a.evidence_value_score || 0) : '—'}<small>/100</small></span><strong>${VALUE[a.evidence_value_level] || '待评估'}</strong></div><div class="ai-score-bar"><span style="width:${a.status === 'ai' ? Math.max(4, Math.min(100, Number(a.evidence_value_score) || 0)) : 0}%"></span></div><p>${esc(a.evidence_value_reason_zh || '等待 AI 进一步评估。')}</p></div>
        <div class="ai-panel"><small>是否新增循证证据</small><strong><span class="assess-chip new-${esc(a.adds_new_evidence || 'uncertain')}">${NEWEV[a.adds_new_evidence] || '不确定'}</span></strong><p>${esc(a.new_evidence_reason_zh || '等待 AI 进一步评估。')}</p></div>
      </div>
      ${evidenceDimensionsHtml(a)}
      <div class="ai-bullets"><div><h3>${icon('check', 12)}关键要点</h3><ul>${(a.key_points || []).map((x) => `<li>${esc(x)}</li>`).join('') || '<li>暂无</li>'}</ul></div><div><h3>${icon('shield', 12)}局限与解读边界</h3><ul>${(a.limitations || []).map((x) => `<li>${esc(x)}</li>`).join('') || '<li>暂无</li>'}</ul></div></div>
      <p class="ai-note">${a.status === 'ai' ? `由 ${esc(a.model || 'DeepSeek')} 生成${a.assessed_at ? ' · ' + dateText(a.assessed_at) : ''} · ` : '当前为规则预评，AI 评估将在后台队列中补充 · '}AI 评估仅作研究辅助，不替代系统评价、同行评议全文或临床决策；请以原始登记/论文为准。</p>
    </section>`;
    return `<div class="page view-enter"><div class="detail-toolbar"><button class="back-btn" type="button" data-action="back">${icon('arrowLeft', 15)}返回</button><div class="detail-toolbar-actions"><button class="btn btn-sm" type="button" data-action="copy-link">${icon('link', 13)}复制链接</button>${bookmarkBtn(item)}</div></div>
      <article class="detail-card" style="${specVars(item.specialty_id)}"><header><div class="detail-badges">${badgeType(item)}<span class="badge badge-spec">${esc(s.name)}</span>${clarityChip(a)}${valueChip(a)}${newChip(a)}</div>
      <h1 class="detail-title" lang="${zh ? 'zh-CN' : 'en'}">${esc(zh || item.title)}</h1>${zh ? `<p class="detail-title-orig" lang="en">${esc(item.title)}</p>` : ''}
      <div class="detail-meta"><span>${metaIcon('building')}${esc(item.organization || item.source_name || '—')}</span><span>${metaIcon('guideline')}${esc(item.venue || '—')}</span><span>${metaIcon('clock')}${esc(dateText(item.published_at))}</span>${isTrial && item.phase_label ? `<span>${metaIcon('trial')}${esc(item.phase_label)} 期 · ${esc(statusText(item.status))}</span>` : ''}</div></header>
      <div class="origin-links">
        ${(item.trial_refs || []).map(nct => '<a target="_blank" rel="noopener" href="https://clinicaltrials.gov/study/' + encodeURIComponent(nct) + '">' + esc(nct) + ' ↗</a>').join('')}
        ${item.doi ? '<a target="_blank" rel="noopener" href="https://doi.org/' + esc(item.doi) + '">DOI ↗</a>' : ''}
        ${item.pmid ? '<a target="_blank" rel="noopener" href="https://pubmed.ncbi.nlm.nih.gov/' + encodeURIComponent(item.pmid) + '/">PubMed ↗</a>' : ''}
        ${(item.sources || []).map(src => '<a target="_blank" rel="noopener" href="' + esc(safeUrl(src.url)) + '">' + esc(src.source_name || src.source) + ' ↗</a>').join('')}
        ${item.changed_fields?.length ? '<span>' + esc(dateText(item.tracked_at) + ' 更新了' + item.changed_fields.join('、')) + '</span>' : ''}
      </div>
      ${item.related_records?.length ? '<section class="detail-section"><h2 class="detail-section-title">文中登记号关联的记录</h2>' + item.related_records.map(row => '<a class="registry-link" href="#/item/' + encodeURIComponent(row.id) + '">' + esc(row.nct + ' · ' + row.title) + '</a>').join('') + '</section>' : ''}
      ${assessmentHtml}
      ${isTrial ? `<section class="detail-section"><h2 class="detail-section-title">关键结果<small>登记平台公开主要结局</small></h2>${outcomesHtml || `<p class="abstract-text">${item.trial_results?.ongoing ? '这是一项正在追踪的关键在研试验，尚未公开可解析的主要结局。' : '登记记录未提供可解析的主要结局测量值；请查看原始登记与论文。'}</p>`}${item.trial_results?.limitations ? `<p class="abstract-text" style="margin-top:8px"><strong>登记方限制说明：</strong>${esc(item.trial_results.limitations)}</p>` : ''}</section>` : ''}
      <section class="detail-section"><h2 class="detail-section-title">${isTrial ? '研究与登记信息' : isGuideline ? '指南信息' : item.item_type === 'conference' ? '会议信息' : '资讯与来源信息'}</h2><div class="kv-grid">${kvHtml}</div></section>
      <section class="detail-section"><h2 class="detail-section-title">${isTrial ? '研究摘要（原文）' : isGuideline ? '指南摘要（原文）' : item.item_type === 'conference' ? '会议报道摘要（原文）' : '报道 / 文章摘要（原文）'}</h2><div class="abstract-text abstract-collapsed" id="detail-abstract" lang="en">${esc(item.abstract || '源记录未提供摘要。')}</div><button class="abstract-toggle" type="button" data-action="toggle-abstract">展开完整摘要</button></section>
      <div class="detail-actions">${safeUrl(item.url) === '#' ? (state.detailError ? '<button class="btn" data-action="reload-data">重试加载原文</button>' : '<span class="source-unavailable">原始链接暂不可用</span>') : `<a class="btn btn-primary" href="${esc(safeUrl(item.url))}" target="_blank" rel="noopener noreferrer">${icon('external', 14)}${isTrial ? '查看试验登记' : isGuideline ? '查看 PubMed 记录' : item.item_type === 'conference' ? '查看会议报告原文' : '查看原始记录'}${icon('arrowUpRight', 13)}</a>`}<span class="spacer"></span><span class="fineprint">AI 评估与中文摘要仅作辅助；以原始公开记录和正式发表版本为准</span></div></article>
      ${commentsHtml(item)}${relatedHtml(item)}</div>`;
  }
  function commentsHtml(item) {
    return `<section class="comments-card" id="comments" aria-labelledby="comments-title"><div class="comments-head"><div><span class="eyebrow">READER COMMENTS</span><h2 id="comments-title">读者讨论</h2><p>评论由 GitHub Issues 托管，使用 GitHub 账号登录后即可参与；本站不保存邮箱或手机号。</p></div><a class="btn btn-sm" href="https://github.com/ForrestGump618/clinical-evidence-radar/issues" target="_blank" rel="noopener noreferrer">在 GitHub 查看讨论${icon('arrowUpRight', 12)}</a></div><div class="comments-slot" id="comments-slot"><div class="comments-skeleton">评论区将在滚动到附近时加载…</div></div><noscript><p class="comments-note">启用 JavaScript 后可直接评论，或前往 GitHub Issues 参与讨论。</p></noscript></section>`;
  }
  function relatedHtml(item) {
    const related = state.items.filter((x) => x.specialty_id === item.specialty_id && x.id !== item.id).sort((a, b) => (assessmentOf(b).evidence_value_score || 0) - (assessmentOf(a).evidence_value_score || 0)).slice(0, 3);
    return related.length ? `<section class="related-block"><h2 class="related-title">${esc(specialtyOf(item.specialty_id).name)}的其他证据</h2><div class="evidence-list">${related.map(itemCard).join('')}</div></section>` : '';
  }
  function hotClusterCard(c) {
    const badgeNames = { new: '新事件', surge: '快速升温', rising: '升温中' };
    const badges = (c.badges || []).map((b) => `<span class="hot-badge hot-badge-${esc(b)}">${esc(badgeNames[b] || b)}</span>`).join('');
    const imp = c.importance != null && Number.isFinite(Number(c.importance)) ? `<span class="hot-importance" title="科学重要性来自上游证据/规则质量信号，与传播热度分开"><b>${Math.round(Number(c.importance))}</b><small> /100 科学重要性</small></span>` : '';
    const upd = Number(c.update_count) > 0 ? `<span class="hot-badge hot-badge-update">更新 ${num(c.update_count)} 次 · ${num(c.version_count)} 个版本</span>` : '';
    const versions = Array.isArray(c.version_history) && c.version_history.length > 1 ? `<div class="hot-versions"><span class="hot-versions-label">版本</span>${c.version_history.slice(-4).map((v) => `<span class="hot-version" title="${esc(v.title || '')}">${esc(v.title_zh || v.title || '')}${v.published_at ? ' · ' + esc(timeText(v.published_at)) : ''}</span>`).join('')}</div>` : '';
    const channels = Object.entries(c.channels || {}).map(([k, v]) => `<span class="hot-channel">${esc(k)} · ${num(v)}</span>`).join('');
    const items = (c.items || []).slice(0, 5).map((it) => `<div class="hot-item"><a href="#/item/${encodeURIComponent(it.id || '')}" title="${esc(it.title || '')}">${esc(it.title_zh || it.title || '')}</a><span class="hot-item-meta">${esc(it.source_name || '')} · ${esc(it.channel || '')} · ${esc(timeText(it.published_at))}</span></div>`).join('');
    const pct = c.trend_pct == null ? '' : `<span class="hot-trend ${c.trend_pct >= 0 ? 'up' : 'down'}">${c.trend_pct >= 0 ? '+' : ''}${esc(c.trend_pct)}% / 6h</span>`;
    return `<article class="hot-card">
      <div class="hot-card-head"><div class="hot-score" title="传播热度：每个独立来源最多计一次，24 小时半衰期"><strong>${esc(c.heat)}</strong><small>传播热度</small></div><div class="hot-card-body"><div class="hot-top">${badges}${imp}${upd}<span class="hot-stat">${num(c.participant_count)} 个独立来源</span><span class="hot-stat">${num(c.recent_6h_count)} 个近 6 小时新参与</span>${pct}</div><h2 class="hot-title">${esc(c.title)}</h2>${c.summary ? `<p class="hot-summary">${esc(c.summary)}</p>` : ''}${versions}<div class="hot-channels">${channels}</div><div class="hot-items">${items}</div><div class="hot-actions"><a class="btn btn-sm btn-ghost" href="${esc(safeUrl(c.representative_url))}" target="_blank" rel="noopener noreferrer">${icon('external', 12)}打开代表来源</a>${c.event_id ? `<span class="hot-actions-note">${esc(c.event_id)}</span>` : ''}</div></div></div>
    </article>`;
  }
  function hotPage() {
    const h = state.hot;
    if (!h) {
      return `<div class="page view-enter"><header class="page-header"><span class="eyebrow">STORY HEAT</span><h1 class="page-title">热点聚合</h1></header>${state.hotError ? `<div class="empty-state"><strong>热点数据暂时没有抵达</strong><p>${esc(state.hotError)}</p><button class="btn btn-sm" type="button" data-action="reload">${icon('refresh', 13)}重试</button></div>` : '<div class="empty-state"><strong>正在聚合多渠道事件…</strong></div>'}</div>`;
    }
    const stats = h.stats || {}; const clusters = h.clusters || [];
    const mix = Object.entries(h.channel_mix || {}).map(([k, v]) => `<span class="hot-channel">${esc(k)} · ${num(v)}</span>`).join('');
    const pulse = (h.top_items || []).map((it) => `<div class="hot-pulse-row"><span class="hot-pulse-score">${esc(it.heat)}</span><div class="hot-pulse-main"><a href="#/item/${encodeURIComponent(it.id || '')}"${it.title !== it.original_title ? ` title="${esc(it.original_title)}"` : ''}>${esc(it.title)}</a><span class="hot-item-meta">${esc(it.source_name || '')} · ${esc(it.channel || '')} · ${esc(timeText(it.published_at))}</span></div></div>`).join('');
    return `<div class="page view-enter">
      <header class="page-header"><span class="eyebrow">STORY HEAT</span><h1 class="page-title">热点聚合</h1></header>
      <div class="result-line"><span>48 小时证据窗口 · 24 小时半衰期 · 至少 2 个独立来源</span><span>候选 ${num(stats.candidate_items)} 条 · 聚合事件 ${num(stats.clusters)} 个 · 多渠道事件 ${num(stats.multi_channel_clusters)} 个</span></div>
      ${mix ? `<div class="hot-channel-mix"><span class="hot-mix-label">本窗口渠道构成</span>${mix}</div>` : ''}
      ${clusters.length ? `<div class="hot-list">${clusters.map(hotClusterCard).join('')}</div>` : '<div class="empty-state"><strong>近 48 小时暂无多来源事件</strong></div>'}
      ${pulse ? `<section class="hot-pulse"><div class="section-head"><div><h2 class="section-title">近 48 小时动态</h2></div></div><div class="hot-pulse-list">${pulse}</div></section>` : ''}
      <details class="prose-card hot-method"><summary>热度如何计算</summary><p>48 小时内每个独立来源只计一次。来源热度按 24 小时半衰期递减，合计后乘以 10。传播热度与研究重要性分开显示。</p><p>“新事件”= 最早证据出现在 6 小时内；“快速升温”= 最近 6 小时至少 3 个新参与来源且占全部参与来源的一半；“升温中”= 与 6 小时前相比，可比来源的热度增长超过 15%。</p></details>
    </div>`;
  }

  async function loadWeeklyForRoute() {
    const req = ++state.weeklyReq; const version = state.meta?.site?.data_version || '';
    state.weeklyLoading = true; state.weeklyError = '';
    try {
      let weeks = state.weeklyIndex; const wanted = state.route.week || '';
      if (!Array.isArray(weeks)) {
        try { const idx = await fetchVersioned('./data/weekly/index.json'); weeks = Array.isArray(idx?.weeks) ? idx.weeks : []; } catch (_) { weeks = []; }
        if (req !== state.weeklyReq) return; state.weeklyIndex = weeks;
      }
      const target = wanted || (weeks[0] && weeks[0].week_id) || state.weeklyData?.week_id || '';
      let report = null;
      if (target) { try { report = await fetchVersioned(`./data/weekly/${encodeURIComponent(target)}.json`); } catch (_) {} }
      if (!report) { try { const latest = await fetchVersioned('./data/weekly.json'); report = latest?.report || null; } catch (_) {} }
      if (req !== state.weeklyReq) return;
      state.weeklyData = report;
      if (report && (!Array.isArray(state.weeklyIndex) || !state.weeklyIndex.length)) state.weeklyIndex = [{ week_id: report.week_id, title: report.title, date_range: report.date_range, latest: true }];
      if (!report) state.weeklyError = '暂无周报数据。';
    } catch (_) { if (req === state.weeklyReq) state.weeklyError = '周报数据暂时无法读取。'; }
    finally { if (req === state.weeklyReq) { state.weeklyLoading = false; if (state.route.name === 'weekly') render({ silent: true }); } }
  }
  function weeklyCardHtml(it) {
    const href = `#/item/${encodeURIComponent(it.id || '')}`; const original = safeUrl(it.url || '');
    return `<article class="weekly-card"><div class="weekly-card-meta"><span class="weekly-pill">${esc(it.group || '')}</span><span class="weekly-pill muted">${esc(it.score_label || '')}</span><span>${esc(it.source_name || '')}</span></div><h3><a href="${href}">${esc(it.title || '')}</a></h3><p>${esc(it.summary || '')}</p><div class="weekly-card-foot"><span>${esc((it.published_at || '').slice(0, 10))}</span><span class="weekly-card-links"><a href="${href}">阅读</a>${original ? ` · <a href="${esc(original)}" target="_blank" rel="noopener noreferrer">原文 ↗</a>` : ''}</span></div></article>`;
  }
  function weeklyPage() {
    const header = `<header class="page-header"><span class="eyebrow">WEEKLY BRIEF</span><h1 class="page-title">临床周报</h1></header>`;
    if (state.weeklyLoading && !state.weeklyData) return `<div class="weekly-page view-enter">${header}<div class="weekly-stats-row">${Array.from({ length: 4 }, () => '<div class="weekly-stat weekly-skeleton"></div>').join('')}</div><div class="weekly-grid">${Array.from({ length: 3 }, () => '<div class="weekly-card weekly-skeleton"></div>').join('')}</div></div>`;
    if (!state.weeklyData) return `<div class="weekly-page view-enter">${header}<div class="error-state"><h2>${esc(state.weeklyError || '暂无周报数据')}</h2><button class="btn btn-primary btn-sm" type="button" data-action="retry-weekly">重试</button></div></div>`;
    const r = state.weeklyData; const weeks = Array.isArray(state.weeklyIndex) && state.weeklyIndex.length ? state.weeklyIndex : [{ week_id: r.week_id, date_range: r.date_range }];
    const st = r.stats || {}; const opts = weeks.map((w) => `<option value="${esc(w.week_id)}"${w.week_id === r.week_id ? ' selected' : ''}>${esc(w.week_id)} · ${esc(w.date_range || '')}</option>`).join('');
    const stats = [['本周新增', st.new_items], ['周报收录', st.selected_items], ['学科/类型', st.groups], ['多来源事件', st.events]].map(([label, value]) => `<div class="weekly-stat"><b>${num(value || 0)}</b><small>${label}</small></div>`).join('');
    const sections = (r.sections || []).map((sec) => `<section class="weekly-section"><div class="weekly-section-head"><h2 class="weekly-section-title">${esc(sec.name)}</h2><span>${(sec.items || []).length} 条</span></div><div class="weekly-grid">${(sec.items || []).map(weeklyCardHtml).join('')}</div></section>`).join('');
    const events = (r.events || []).map((ev) => `<article class="weekly-event"><div class="weekly-event-heat"><b>${Number(ev.heat || 0).toFixed(1)}</b><small>热度</small></div><div class="weekly-event-body"><h3>${esc(ev.title || '')}</h3><p>${esc(ev.summary || '')}</p><span class="weekly-event-meta">${num(ev.participant_count || 0)} 个独立来源 · 重要性 ${ev.importance == null ? '—' : Math.round(Number(ev.importance))}${ev.update_count ? ` · 更新 ${num(ev.update_count)} 次` : ''}</span></div></article>`).join('');
    return `<div class="weekly-page view-enter">${header}<section class="weekly-hero"><div class="weekly-hero-top"><div><h2>${esc(r.title || '临床周报')}</h2><p class="weekly-range">${esc(r.date_range || '')} · 生成于 ${esc((r.generated_at || '').slice(0, 16).replace('T', ' '))} UTC</p></div><label class="weekly-archive-select"><span>历史查询</span><select id="weekly-archive-select" aria-label="选择历史周报">${opts}</select></label></div><div class="weekly-stats-row">${stats}</div></section>${sections}${events ? `<section class="weekly-section"><div class="weekly-section-head"><h2 class="weekly-section-title">本周多来源事件</h2><span>${(r.events || []).length} 个事件</span></div>${events}</section>` : ''}<div style="height:24px"></div></div>`;
  }

  function aboutPage() {
    const m = state.meta, stats = m.stats || {}; const health = m.source_health || [];
    const sources = health.map((s) => {
      const ok = s.status === 'ok'; const pending = s.status === 'pending'; const degraded = s.status === 'degraded';
      const dot = ok || pending ? '' : degraded ? ' warn' : ' err';
      const detail = s.fallback ? 'Europe PMC 按刊名补采' : s.skipped && ok ? '分时轮询' : ok ? `采集 ${s.fetched} 条` : pending ? '待首次采集' : degraded ? '保留历史记录，等待重试' : `本次异常：${esc(s.error || '未知错误')}`;
      return `<div class="source-card"><span class="source-dot${dot}"></span><div class="source-main"><div class="source-name">${esc(s.name)}<a href="${esc(safeUrl(s.homepage))}" target="_blank" rel="noopener noreferrer" aria-label="打开 ${esc(s.name)} 官网">${icon('arrowUpRight', 12)}</a></div><p>${esc(s.method || '')} · ${detail}${s.last_success_at ? ` · 最近成功 ${dateText(s.last_success_at)}` : ''}</p></div><div class="source-count"><b>${ok ? num(s.retained ?? s.count) : '—'}<small> 条保留</small></b><span class="source-status ${ok ? 'ok' : pending ? 'pending' : 'err'}">${s.fallback ? '补采' : ok ? '正常' : pending ? '待采集' : degraded ? '降级' : '异常'}</span></div></div>`;
    }).join('');
    return `<div class="page view-enter"><header class="page-header"><span class="eyebrow">METHODOLOGY & SOURCES</span><h1 class="page-title">方法与信源</h1><p class="page-subtitle">AI 预评仅供研究参考。请核对原文和正式指南。</p></header>
      <div class="about-grid"><div>
        <section class="prose-card"><h2>${icon('target', 17)}追踪范围</h2><p>ClinicalTrials.gov 和 EU CTIS 提供试验登记，PubMed 收录指南与共识，The ASCO Post 提供会议报告。企业资讯、博客与公众号标为二手线索。</p><div class="about-stats"><span class="about-stat"><b>${num(stats.total)}</b>条记录</span><span class="about-stat"><b>${num(stats.trials)}</b>项试验</span><span class="about-stat"><b>${num(stats.guidelines)}</b>份指南</span><span class="about-stat"><b>${num(stats.conferences)}</b>篇会议报告</span><span class="about-stat"><b>${num(stats.drug_news)}</b>条新药资讯</span><span class="about-stat"><b>${num(stats.commentary)}</b>篇解读</span><span class="about-stat"><b>${num(stats.tech_blogs)}</b>技术博客 · <b>${num(stats.wechat_interpretations)}</b>微信</span><span class="about-stat"><b>${num(stats.ai_assessed)}</b>条 AI 已评估</span><span class="about-stat"><b>${num(stats.specialties_covered)}/${num(stats.specialties_total)}</b>学科覆盖</span></div></section>
        <section class="prose-card"><h2>${icon('layers', 17)}AI 评估框架</h2><p>AI 评估完成前显示规则预评。</p><div class="rubric-grid"><div class="rubric"><strong>结论 / 推荐明确性</strong><p>明确 clear · 部分明确 moderate · 不明确 unclear · 待结果 pending。判断现有公开信息是否足以回答预设的临床问题。</p></div><div class="rubric"><strong>证据价值（0–100）</strong><p>可能改变实践 85–100 · 高价值 70–84 · 中等价值 50–69 · 有限价值 25–49 · 信息不足 0–24。</p></div><div class="rubric"><strong>是否新增循证证据</strong><p>新增 yes · 非新增 no · 不确定 uncertain。评估相对于既有标准治疗或既往证据的增量，而非单看发表期刊。</p></div><div class="rubric"><strong>边界与纠错</strong><p>AI 只能读取登记摘要、主要结局数值与指南摘要；无法完整判断偏倚风险或替代系统评价。保留笔记/纠错空间与原始链接。</p></div></div></section>
        <section class="prose-card"><h2>${icon('refresh', 17)}更新方式</h2><ul><li>页面每分钟检查数据版本。</li><li>信源暂时中断时，保留已收录记录并定期重试。</li><li>原文更新后重新排队评估。</li></ul></section>
      </div><div>
        <section class="prose-card"><h2>${icon('shield', 17)}数据来源 <small style="margin-left:auto;color:var(--text-3);font-size:10.5px;font-weight:500">${num(stats.sources_ok || 0)} 正常 · ${num(stats.sources_pending || 0)} 待采集 · ${num(stats.sources_degraded || 0)} 降级 / ${num(stats.sources_total || health.length)} 信源</small></h2><p>Europe PMC 补充随机试验、Ⅲ 期研究、系统综述和 Cochrane 综述，并按刊名补采中断的 Nature 订阅。openFDA 收录原始申请批准与药品召回，EMA 收录审评意见和评估报告更新。审评意见与正式批准分别标注。开放期刊/预印本目录按 2 小时节奏分批刷新，只读取公开登记/文献索引、公开摘要与 RSS，不绕过付费墙。</p><div class="source-list" tabindex="0" aria-label="全部数据来源，可滚动查看">${sources}</div></section>
        <section class="prose-card"><h2>${icon('link', 17)}开放数据与评论</h2><p>公开数据，无需登录。</p><div class="about-actions"><a class="btn btn-sm" href="./data/items.json" target="_blank" rel="noopener">全部记录 JSON</a><a class="btn btn-sm" href="./data/meta.json" target="_blank" rel="noopener">站点元数据</a><a class="btn btn-sm" href="./llms.txt" target="_blank" rel="noopener">llms.txt</a><a class="btn btn-sm" href="https://github.com/ForrestGump618/clinical-evidence-radar/issues" target="_blank" rel="noopener">读者讨论 · GitHub Issues</a></div><p style="margin-top:10px">评论和回复公开保存在 GitHub Issues。</p></section>
        <section class="prose-card"><h2>${icon('about', 17)}使用边界</h2><ul><li>本站不是医疗建议工具，不能用于个体诊疗决策。</li><li>临床试验登记结果不等于完整同行评议论文；在研试验尚无结论。</li><li>指南摘要可能省略推荐强度和实施细节，请回到原始指南/论文核对。</li><li>AI 评估可能存在误读、过度概括或偏见；证据价值评分不是期刊影响因子，也不是正式 GRADE 分级。</li><li>所有标题、摘要与元数据版权归原作者与出版方；本站保留原文链接与标识。</li></ul></section>
      </div></div></div>`;
  }
  function notFoundPage(msg) { return `<div class="page error-state view-enter"><h2>页面没有找到</h2><p>${esc(msg || '链接可能已失效，或记录不在当前快照中。')}</p><a class="btn btn-primary btn-sm" href="#/">回到总览</a></div>`; }
  function loadingPage() { return `<div class="loading-page"><div class="skeleton skeleton-title"></div><div class="skeleton skeleton-line"></div><div class="skeleton skeleton-line"></div><div class="skeleton skeleton-card"></div><div class="skeleton skeleton-card"></div></div>`; }
  function errorPage(msg) { return `<div class="error-state"><h2>数据暂时没有抵达</h2><p>读取公开数据快照失败（${esc(msg || '网络异常')}）。请稍后刷新页面；站点本身已随 GitHub Pages 发布。</p><button class="btn btn-primary btn-sm" type="button" data-action="reload-data">${icon('refresh', 14)}重新加载</button></div>`; }

  /* ---------- chrome / render ---------- */
  function updateChrome() {
    const r = state.route, meta = state.meta; if (!r) return;
    const navKey = r.name === 'detail' ? 'all' : r.name === 'specialty' ? 'specialties' : r.name;
    $$('[data-nav]').forEach((el) => { const active = el.dataset.nav === navKey || (el.dataset.nav === 'all' && r.name === 'detail'); el.classList.toggle('active', active); if (active) el.setAttribute('aria-current', 'page'); else el.removeAttribute('aria-current'); });
    const titles = { home: '临床指南与关键临床试验追踪', all: '全部证据', trials: '关键临床试验', guidelines: '临床指南', conferences: '关键临床会议', hot: '热点聚合', weekly: '临床周报', insights: '新药与临床解读', specialties: '医学学科', specialty: '医学学科', bookmarks: '我的收藏', about: '方法与信源', detail: '证据详情' };
    const top = $('#topbar-title'); if (top) top.textContent = titles[r.name] || '临床证据雷达';
    let pageTitle = `${titles[r.name] || '临床证据雷达'} · 临床证据雷达`;
    if (r.name === 'home') pageTitle = '临床证据雷达 · 临床指南与关键临床试验追踪';
    if (r.name === 'detail') { const it = state.details.get(r.id) || state.itemMap.get(r.id); if (it) pageTitle = `${titleOf(it)} · 临床证据雷达`; }
    document.title = pageTitle;
    updateBookmarkCount();
  }
  const reveal = 'IntersectionObserver' in window ? new IntersectionObserver(entries => {
    for (const entry of entries) if (entry.isIntersecting) {
      entry.target.classList.add('is-revealed');
      reveal.unobserve(entry.target);
    }
  }) : null;
  function render(options = {}) {
    const view = $('#view'); if (!view) return;
    document.body.dataset.route = state.route.name;
    if (!state.meta && state.loading) { view.innerHTML = loadingPage(); return; }
    if (!state.meta && state.error) { view.innerHTML = errorPage(state.error); return; }
    if (state.routeLoading && !options.silent) { view.innerHTML = loadingPage(); view.setAttribute('aria-busy', 'true'); updateChrome(); return; }
    let html = '';
    switch (state.route.name) {
      case 'home': html = homePage(); break;
      case 'all': html = allPage(); break;
      case 'trials': html = trialsPage(); break;
      case 'guidelines': html = guidelinesPage(); break;
      case 'conferences': html = conferencesPage(); break;
      case 'insights': html = insightsPage(); break;
      case 'hot': html = hotPage(); break;
      case 'weekly': html = weeklyPage(); break;
      case 'specialties': html = specialtiesPage(); break;
      case 'specialty': html = specialtyPage(); break;
      case 'bookmarks': html = bookmarksPage(); break;
      case 'about': html = aboutPage(); break;
      case 'detail': html = detailPage(state.route.id); break;
      default: html = notFoundPage();
    }
    const silent = Boolean(options.silent); const scrollY = window.scrollY;
    if (silent) document.documentElement.classList.add('silent-render');
    reveal?.disconnect();
    view.innerHTML = html;
    for (const link of view.querySelectorAll('a[target="_blank"][href="#"]')) {
      const note = document.createElement('span');
      note.className = 'source-unavailable';
      note.textContent = '原始链接暂不可用';
      link.replaceWith(note);
    }
    if (!silent && reveal) for (const section of $$('.section', view)) reveal.observe(section);
    if (silent) { $$('.view-enter', view).forEach((n) => n.classList.remove('view-enter')); scrollInstant(scrollY); requestAnimationFrame(() => document.documentElement.classList.remove('silent-render')); }
    view.setAttribute('aria-busy', 'false');
    view.classList.remove('is-refreshing');
    updateChrome(); initRails(view); setupComments(view);
    if (!silent) scrollInstant(0);
  }
  function go(hash) { if (location.hash === hash) { render(); } else location.hash = hash; }

  /* ---------- rail auto-pan ---------- */
  const railUpdaters = [];
  function initRails(root) {
    railUpdaters.length = 0;
    const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    $$('[data-edge-scroll]', root).forEach((rail) => {
      const shell = rail.closest('.rail-shell'); if (!shell) return;
      const controls = $$('.rail-control', shell); let dir = 0, strength = 0, raf = 0, lastTs = 0, dwellUntil = 0, hover = false;
      const maxScroll = () => Math.max(0, rail.scrollWidth - rail.clientWidth);
      const update = () => {
        const max = maxScroll(), overflow = max > 4, canPrev = overflow && rail.scrollLeft > 2, canNext = overflow && rail.scrollLeft < max - 2;
        shell.classList.toggle('can-prev', canPrev); shell.classList.toggle('can-next', canNext);
        controls.forEach((btn) => { const on = Number(btn.dataset.value) < 0 ? canPrev : canNext; btn.disabled = !on; btn.tabIndex = on ? 0 : -1; });
      };
      const stop = () => { dir = 0; strength = 0; lastTs = 0; if (raf) cancelAnimationFrame(raf); raf = 0; };
      const step = (ts) => {
        raf = 0; if (!rail.isConnected || !dir || !hover || document.hidden) return; if (ts < dwellUntil) { raf = requestAnimationFrame(step); return; }
        if (!lastTs) lastTs = ts; const dt = Math.min(40, ts - lastTs); lastTs = ts; const max = maxScroll();
        if ((dir < 0 && rail.scrollLeft <= .5) || (dir > 0 && rail.scrollLeft >= max - .5)) { stop(); update(); return; }
        const speed = 65 + 580 * Math.pow(strength, 1.35); rail.scrollLeft = Math.max(0, Math.min(max, rail.scrollLeft + dir * speed * dt / 1000)); update(); if (dir) raf = requestAnimationFrame(step);
      };
      shell.addEventListener('pointermove', (event) => {
        if (reduced || event.pointerType === 'touch') return; const rect = rail.getBoundingClientRect(); if (!rect.width) return; hover = true;
        const x = event.clientX - rect.left, zone = Math.min(72, Math.max(44, rect.width * .11)); let nd = 0, ns = 0;
        if (x <= zone) { nd = -1; ns = (zone - Math.max(0, x)) / zone; } else if (x >= rect.width - zone) { nd = 1; ns = (Math.min(rect.width, x) - (rect.width - zone)) / zone; }
        if (nd && nd !== dir) { dwellUntil = performance.now() + 120; lastTs = 0; } dir = nd; strength = Math.max(0, Math.min(1, ns));
        if (dir) { if (!raf) raf = requestAnimationFrame(step); } else if (raf) { cancelAnimationFrame(raf); raf = 0; } update();
      });
      shell.addEventListener('pointerleave', () => { hover = false; stop(); update(); });
      controls.forEach((btn) => btn.addEventListener('click', () => {
        const stepBy = Math.max(160, rail.clientWidth * .55, 160); const target = Number(btn.dataset.value) > 0 ? Math.min(maxScroll(), rail.scrollLeft + stepBy) : Math.max(0, rail.scrollLeft - stepBy);
        if (reduced) { rail.scrollLeft = target; update(); } else rail.scrollTo({ left: target, behavior: 'smooth' });
      }));
      rail.addEventListener('scroll', () => requestAnimationFrame(update), { passive: true });
      railUpdaters.push(update); requestAnimationFrame(update);
    });
  }
  window.addEventListener('resize', () => { clearTimeout(state.rafResize); state.rafResize = setTimeout(() => railUpdaters.forEach((f) => { try { f(); } catch (_) {} }), 120); });
  function renderMore() {
    const scrollY = window.scrollY; render({ silent: true }); scrollInstant(scrollY);
    requestAnimationFrame(() => { const next = $('[data-action="load-more"]'); if (next) next.focus({ preventScroll: true }); scrollInstant(scrollY); requestAnimationFrame(() => scrollInstant(scrollY)); });
  }

  /* ---------- comments (Utterances / GitHub Issues) ---------- */
  let commentsObserver = null;
  function commentTheme() { return currentTheme() === 'dark' ? 'github-dark' : 'github-light'; }
  function syncCommentTheme() { $$('iframe.utterances-frame').forEach((frame) => { try { frame.contentWindow.postMessage({ type: 'set-theme', theme: commentTheme() }, 'https://utteranc.es'); } catch (_) {} }); }
  function setupComments(root) {
    if (commentsObserver) { commentsObserver.disconnect(); commentsObserver = null; }
    const slot = $('#comments-slot', root); if (!slot) return;
    const load = () => {
      if (!slot.isConnected || slot.dataset.loaded === '1') return; slot.dataset.loaded = '1';
      const script = document.createElement('script'); script.src = 'https://utteranc.es/client.js'; script.async = true; script.crossOrigin = 'anonymous';
      script.setAttribute('repo', 'ForrestGump618/clinical-evidence-radar'); script.setAttribute('issue-term', 'title'); script.setAttribute('theme', commentTheme());
      script.onerror = () => { slot.innerHTML = `<p class="comments-note">评论组件暂时没有加载成功，可直接前往 <a href="https://github.com/ForrestGump618/clinical-evidence-radar/issues" target="_blank" rel="noopener noreferrer">GitHub Issues</a> 参与讨论。</p>`; };
      slot.replaceChildren(script);
    };
    if ('IntersectionObserver' in window) {
      commentsObserver = new IntersectionObserver((entries) => { for (const entry of entries) if (entry.isIntersecting) { if (slot.isConnected) { commentsObserver?.disconnect(); commentsObserver = null; load(); } break; } }, { rootMargin: '240px 0px' });
      commentsObserver.observe(slot);
    } else load();
  }

  /* ---------- theme / search ---------- */
  function currentTheme() { return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light'; }
  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme === 'dark' ? 'dark' : 'light';
    const meta = $('meta[name="theme-color"]'); if (meta) meta.setAttribute('content', theme === 'dark' ? '#101620' : '#ffffff');
    const btn = $('#theme-toggle'); if (btn) btn.setAttribute('aria-label', theme === 'dark' ? '切换到浅色主题' : '切换到深色主题');
    syncCommentTheme();
  }
  function toggleTheme() {
    const next = currentTheme() === 'dark' ? 'light' : 'dark';
    const root = document.documentElement;
    root.classList.add('theme-anim'); clearTimeout(toggleTheme._timer); toggleTheme._timer = setTimeout(() => root.classList.remove('theme-anim'), 320);
    try {
      localStorage.setItem('shokax-color-scheme', next);
      localStorage.removeItem('ce-theme');
    } catch (_) {}
    applyTheme(next); toast(next === 'dark' ? '已切换到深色主题' : '已切换到浅色主题');
  }
  let searchUI;
  async function openSearch(params) {
    if (!state.meta) return;
    try {
      const {setup} = await import('./search.js?v=20261230c');
      searchUI ??= setup({state, fetchVersioned, specialtyOf, typeLabel, dateText, esc, toast, copyText});
      searchUI.open(params);
    } catch { toast('检索模块未加载，请重试'); }
  }
  function closeSearch() { searchUI?.close(); }
  function resetFilters() { state.filters = { type: 'all', spec: 'all', value: 'all', sort: 'latest', insight: 'all', limit: 14 }; }

  /* ---------- events ---------- */
  document.addEventListener('click', (event) => {
    const target = event.target;
    const railBtn = target.closest('[data-action="rail-scroll"]'); if (railBtn) return;
    const actionEl = target.closest('[data-action]');
    rememberListPosition(event);
    if (actionEl) {
      const action = actionEl.dataset.action, value = actionEl.dataset.value;
      if (action === 'bookmark') { event.preventDefault(); toggleBookmark(actionEl); return; }
      if (action === 'retry-bookmarks') { refreshBookmarks(); return; }
      if (action === 'set-type' && ['all', 'trial', 'guideline', 'conference', 'drug_news', 'commentary', 'research'].includes(value)) { refreshListView(() => { state.filters.type = value; }, true); return; }
      if (action === 'set-insight' && ['all', 'drug_news', 'tech_blog', 'wechat'].includes(value)) { refreshListView(() => { state.filters.insight = value; }, true); return; }
      if (action === 'set-spec') { refreshListView(() => { state.filters.spec = value === 'all' || state.specMap[value] ? value : 'all'; }, true); return; }
      if (action === 'set-value' && ['all', 'practice_changing', 'high', 'moderate', 'low'].includes(value)) { refreshListView(() => { state.filters.value = value; }, true); return; }
      if (action === 'set-sort' && ['latest', 'score'].includes(value)) { refreshListView(() => { state.filters.sort = value; }, true); return; }
      if (action === 'load-more') { if (state.list.combined) { state.filters.limit += 24; renderMore(); return; } loadNextPage().then((ok) => { if (ok) renderMore(); }); return; }
      if (action === 'reset-filters') { refreshListView(() => { resetFilters(); }, true); return; }
      if (action === 'retry-list') { retryRouteList(); return; }
      if (action === 'track') { openSearch(); return; }
      if (action === 'card-abstract') {
        const id = actionEl.dataset.id; const wrap = actionEl.closest('.card-abstract-wrap'); const box = wrap ? wrap.querySelector('.card-abstract') : null;
        if (box) {
          if (!box.hidden) { box.hidden = true; actionEl.setAttribute('aria-expanded', 'false'); actionEl.innerHTML = icon('guideline', 11) + '原文摘要'; }
          else {
            actionEl.disabled = true;
            (async () => {
              try {
                const text = decodeEntities(await ensureAbstract(id)); box.textContent = text || '原始记录未提供摘要。'; box.hidden = false;
                actionEl.setAttribute('aria-expanded', 'true'); actionEl.innerHTML = icon('guideline', 11) + '收起摘要';
              } catch (err) { toast('原文摘要加载失败，请稍后重试'); }
              finally { actionEl.disabled = false; }
            })();
          }
        }
        return;
      }
      if (action === 'back') {
        if (state.route.name === 'detail') backToList();
        else history.length > 1 ? history.back() : go('#/');
        return;
      }
      if (action === 'reload-data') { reloadData(); return; }
      if (action === 'retry-weekly') { state.weeklyError = ''; state.weeklyLoading = true; state.weeklyData = null; render({ silent: true }); loadWeeklyForRoute(); return; }
      if (action === 'copy-link') { copyText(location.href); return; }
      if (action === 'toggle-abstract') { const el = $('#detail-abstract'); if (el) { const collapsed = el.classList.toggle('abstract-collapsed'); actionEl.textContent = collapsed ? '展开完整摘要' : '收起摘要'; } return; }
    }
    followCard(event);
    const result = target.closest('.search-row'); if (result && !event.ctrlKey && !event.metaKey && !event.shiftKey) closeSearch();
  });
  document.addEventListener('keydown', (event) => {
    if (event.isComposing) return;
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') { event.preventDefault(); openSearch(); }
    else if (event.key === 'Escape') { if (state.searchOpen) closeSearch(); }

  });
  function copyText(text) { const input = document.createElement('textarea'); input.value = text; input.style.position = 'fixed'; input.style.opacity = '0'; document.body.appendChild(input); input.select(); let ok = false; try { ok = document.execCommand('copy'); } catch (_) {} input.remove(); if (ok) toast('链接已复制'); else toast('复制失败，请从地址栏复制'); }
  async function retryRouteList() {
    const token = ++state.routeToken; state.routeLoading = true; render();
    try { await ensureRouteData(true); } catch (_) {}
    if (token !== state.routeToken) return;
    state.routeLoading = false; render();
  }
  async function reloadData() {
    try {
      state.detailError = '';
      toast('正在刷新数据…');
      const meta = await fetchFreshMeta();
      cleanupOldCache(meta.site?.data_version || ''); resetVersionedState();
      await ensureRouteData(true);
      render(); toast('已加载最新数据快照');
    } catch (err) { toast('刷新失败，请稍后重试'); }
  }

  function bind() {
    $('#theme-toggle')?.addEventListener('click', toggleTheme);
    const syncPreferredTheme = () => applyTheme(window.clinicalPreferredTheme());
    window.addEventListener('storage', event => {
      if (!event.key || ['shokax-color-scheme', 'ce-theme'].includes(event.key)) syncPreferredTheme();
    });
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', syncPreferredTheme);
    window.addEventListener('pageshow', event => { if (event.persisted) syncPreferredTheme(); });
    if (!$('#reload-data')?.dataset.action) $('#reload-data')?.addEventListener('click', reloadData);
    $('#search-open')?.addEventListener('click', () => openSearch());
    window.addEventListener('hashchange', async () => {
      closeSearch();
      const next = parseHash();
      const token = ++state.routeToken;
      const restore = enterRoute(state.route, next);
      state.detailError = '';
      state.route = next;
      if (next.search) openSearch(next.search);
      if (state.pendingMeta && next.name !== 'detail') {
        const pending = state.pendingMeta; state.pendingMeta = null;
        applyMeta(pending); idbSet('ce:meta', pending); cleanupOldCache(pending.site?.data_version || ''); resetVersionedState();
      }
      if (restore) {
        state.filters = { type: 'all', spec: 'all', value: 'all', sort: 'latest', insight: 'all', limit: 14, ...(restore.filters || {}) };
      } else {
        state.filters.limit = 14;
        if (next.name === 'all') { state.filters.type = 'all'; state.filters.value = 'all'; state.filters.spec = 'all'; }
        if (next.name === 'insights') { state.filters.insight = 'all'; state.filters.sort = 'latest'; }
      }
      if (!state.meta) return;
      if (restore) {
        // 刷新后应用内列表已丢失，按原筛选与页数重新组装，再还原滚动位置。
        try {
          await ensureRouteData(false);
          while (token === state.routeToken && computeViewKey() && state.list.page < (restore.page || 1) &&
              state.list.page > 0 && state.list.page < state.list.totalPages) {
            if (!await fetchListPage(state.list.view, state.list.page + 1)) break;
          }
        } catch (_) { if (token === state.routeToken) toast('部分内容暂时未载入，请重试'); }
        if (token !== state.routeToken) return;
        state.routeLoading = false;
        render({ silent: true });
        restorePosition(restore);
        return;
      }
      if (next.name === 'weekly') {
        if (!state.weeklyData || (next.week && state.weeklyData.week_id !== next.week)) state.weeklyData = null;
        state.weeklyLoading = true; state.weeklyError = ''; state.routeLoading = false; render();
        await loadWeeklyForRoute();
        return;
      }
      if (next.name === 'detail') {
        const quick = bookmarkItem(next.id);
        if (quick) {
          state.routeLoading = false;
          render();
          if (!state.details.has(next.id)) {
            try {
              const full = await ensureDetail(next.id);
              if (!full && token === state.routeToken) state.detailError = '详情暂不可用';
            } catch (_) { if (token === state.routeToken) state.detailError = '详情加载失败'; }
            if (token === state.routeToken && state.route === next) render({ silent: true });
          }
          return;
        }
      }
      state.routeLoading = true; render();
      try { await ensureRouteData(true); } catch (_) {}
      if (token !== state.routeToken) return;
      state.routeLoading = false; render();
    });
    bindIntent();
    document.addEventListener('change', (event) => { if (event.target && event.target.id === 'weekly-archive-select') { const w = event.target.value; if (/^\d{4}-W\d{2}$/.test(w)) location.hash = '#/weekly/' + w; } });
  }
  document.addEventListener('pointerdown', (event) => {
    if (event.button !== 0 || event.pointerType === 'touch') return;
    if (!window.matchMedia || !window.matchMedia('(pointer: fine)').matches || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const ring = document.createElement('span'); ring.className = 'pointer-click-ring'; ring.setAttribute('aria-hidden', 'true'); ring.style.setProperty('--cx', `${event.clientX}px`); ring.style.setProperty('--cy', `${event.clientY}px`); document.body.append(ring);
    const cleanup = () => ring.remove(); ring.addEventListener('animationend', cleanup, { once: true }); setTimeout(cleanup, 440);
  }, { passive: true });

  async function init() {
    loadBookmarks(); state.route = parseHash(); applyTheme(currentTheme()); bind(); updateBookmarkCount();
    let cachedMeta = null;
    try { cachedMeta = await idbGet('ce:meta'); } catch (_) {}
    if (cachedMeta && cachedMeta.site && cachedMeta.site.data_version) {
      applyMeta(cachedMeta); state.routeLoading = true; render();
      try { await ensureRouteData(true); } catch (_) {}
      state.routeLoading = false; render();
    }
    try {
      const unchanged = cachedMeta?.home && (window.radarBoot
        ? (await window.radarBoot)?.site?.data_version === cachedMeta.site.data_version
        : await versionCurrent().catch(() => false));
      const defer = !unchanged && cachedMeta && (state.route.name === 'detail' || window.scrollY > 160 || state.searchOpen);
      if (defer) void checkForUpdate();
      const fresh = unchanged || defer ? cachedMeta : await fetchFreshMeta(true);
      delete window.radarBoot;
      try { sessionStorage.setItem('ce-boot', '1'); } catch (_) {}
      const changed = !cachedMeta || fresh.site?.data_version !== cachedMeta.site?.data_version;
      if (changed) {
        cleanupOldCache(fresh.site?.data_version || ''); resetVersionedState();
        state.route = parseHash();
        const token = ++state.routeToken; state.routeLoading = true; render();
        try { await ensureRouteData(true); } catch (_) {}
        if (token === state.routeToken) { state.routeLoading = false; render(); }
      }
    } catch (err) {
      if (!cachedMeta) { state.error = err.message || '网络异常'; state.loading = false; state.routeLoading = false; render(); return; }
    }
    if (state.route.search) openSearch(state.route.search);
    state.pollTimer = setInterval(checkForUpdate, 60000);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) checkForUpdate(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

/* Daily unique-browser visitors (Beijing day). Full-site UV/PV come from Busuanzi. */
window.addEventListener('load', () => {
  const run = () => {
    const tag = document.createElement('script');
    tag.src = 'https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js';
    tag.async = true;
    document.head.appendChild(tag);
    initDailyVisitorCounter();
  };
  if (window.requestIdleCallback) requestIdleCallback(run, {timeout:2500});
  else setTimeout(run, 1000);
}, {once:true});
function initDailyVisitorCounter() {
  const el = document.getElementById('abacus_daily_uv'); if (!el) return;
  const siteKey = 'clinical';
  const ns = 'forrestgump618-clinical-evidence-radar';
  let today = '';
  try {
    const parts = new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Shanghai', year: 'numeric', month: '2-digit', day: '2-digit' }).formatToParts(new Date());
    const get = (t) => (parts.find((p) => p.type === t) || {}).value || '';
    today = `${get('year')}-${get('month')}-${get('day')}`;
  } catch (_) { today = new Date().toISOString().slice(0, 10); }
  const localKey = `mednote_daily_visit_${siteKey}`; let already = false;
  try { already = localStorage.getItem(localKey) === today; } catch (_) {}
  const key = `daily-${today}`;
  const url = `https://abacus.jasoncameron.dev/${already ? 'get' : 'hit'}/${ns}/${key}`;
  const controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
  const timer = controller ? setTimeout(() => controller.abort(), 9000) : null;
  fetch(url, { signal: controller ? controller.signal : undefined, cache: 'no-store' }).then((res) => {
    if (res.status === 404) return { value: 0 };
    if (!res.ok) throw new Error('counter');
    return res.json();
  }).then((data) => {
    const value = Number(data && data.value);
    if (Number.isFinite(value) && value >= 0) {
      el.textContent = String(value);
      try { localStorage.setItem(localKey, today); } catch (_) {}
    }
  }).catch(() => {}).finally(() => { if (timer) clearTimeout(timer); });
}

/* Keep large Busuanzi counts readable and hide the placeholder once values arrive. */
(function syncSiteCounterFormatting() {
  const uv = document.getElementById('busuanzi_value_site_uv');
  const pv = document.getElementById('busuanzi_value_site_pv');
  if (!uv && !pv) return;
  const sync = () => {
    for (const el of [uv, pv]) {
      if (!el) continue;
      const raw = (el.textContent || '').trim();
      if (/^\d{4,}$/.test(raw)) el.textContent = Number(raw).toLocaleString('en-US');
    }
    const ready = (uv && (uv.textContent || '').trim()) || (pv && (pv.textContent || '').trim());
    if (ready) document.querySelectorAll('.site-visit-panel .visit-fallback').forEach((el) => { el.style.display = 'none'; });
  };
  for (const el of [uv, pv]) if (el) { new MutationObserver(sync).observe(el, { childList: true, characterData: true, subtree: true }); }
  [600, 1600, 3200, 6000].forEach((ms) => setTimeout(sync, ms));
})();
