/* 首次打开检索才创建索引。检索条件只保存在此浏览器，分享时不附查阅时间。 */
const fold = value => String(value ?? '').normalize('NFKC').toLowerCase()
  .replace(/[‐‑‒–—]/g, '-').replace(/\s+/g, ' ').trim();
const terms = value => [...new Set(fold(value)
  .replace(/https?:\/\/(?:dx\.)?doi\.org\/|(?:pmid|doi)\s*:\s*/g, '')
  .replace(/\bnct[\s-]*(\d{8})\b/g, 'nct$1').split(' ').filter(Boolean))];
const STORE = 'ce-searches-v1';

export function prepare(doc, specialty) {
  return {
    doc,
    ids: (doc.identifiers || []).map(fold),
    title: fold([doc.title, doc.title_zh].join(' ')),
    topic: fold([doc.venue, doc.organization, specialty.name, specialty.short,
      ...(doc.conditions || []), ...(doc.interventions || [])].join(' ')),
    summary: fold([doc.summary_zh, doc.abstract].join(' ')),
  };
}

export function find(index, query, type) {
  const tokens = terms(query);
  const matches = [];
  if (!tokens.length) return matches;
  for (const row of index) {
    if (type && row.doc.item_type !== type) continue;
    let score = 0;
    for (const token of tokens) {
      if (row.ids.includes(token)) score += 100;
      else if (row.title.includes(token)) score += 14;
      else if (row.topic.includes(token)) score += 6;
      else if (row.summary.includes(token)) score += 1;
      else { score = 0; break; }
    }
    if (score) matches.push({ score, doc: row.doc });
  }
  return matches.sort((a, b) => b.score - a.score ||
    b.doc.published_at.localeCompare(a.doc.published_at) || a.doc.id.localeCompare(b.doc.id));
}

export function setup({ state, fetchVersioned, specialtyOf, typeLabel, dateText, esc, toast, copyText }) {
  const el = id => document.getElementById('search-' + id);
  const panel = el('overlay');
  const field = el('input');
  const scope = el('scope');
  const type = el('type');
  const result = el('results');
  const meta = el('meta');
  const tools = el('tools');
  const saved = el('saved');
  let previous, pending = 0, debounce, limit = 24, onlyNew = false;
  let savedQueries = [];
  const indexes = new Map();
  try {
    const raw = JSON.parse(localStorage.getItem(STORE) || '[]');
    if (Array.isArray(raw)) savedQueries = raw.filter(x => x && typeof x.q === 'string' && typeof x.since === 'string').slice(0, 16);
  } catch {}
  const get = () => ({ q: field.value.trim(), type: type.value, scope: scope.checked ? 'full' : 'quick' });
  const same = (a, b) => fold(a.q) === fold(b.q) && a.scope === b.scope && a.type === b.type;
  const select = q => {
    field.value = String(q.q || '').slice(0, 180);
    scope.checked = q.scope === 'full';
    type.value = [...type.options].some(o => o.value === q.type) ? q.type : '';
    field.focus();
    refresh();
  };
  function persist(next) {
    try {
      localStorage.setItem(STORE, JSON.stringify(next));
      savedQueries = next;
      return true;
    } catch { toast('浏览器未允许本地保存'); return false; }
  }
  function refresh() {
    limit = 24;
    onlyNew = false;
    draw();
  }
  async function draw() {
    const request = ++pending;
    const form = get();
    const current = savedQueries.find(x => same(x, form));
    el('clear').hidden = !form.q;
    tools.hidden = !form.q;
    el('save').textContent = current ? '移除追踪' : '保存追踪';
    el('share').hidden = !form.q;
    saved.hidden = !savedQueries.length;
    saved.innerHTML = '<span>本机追踪</span>' + savedQueries.map((x, i) =>
      '<button type="button" data-saved="' + i + '">' + esc(x.q) +
      (x.type ? ' · ' + esc(typeLabel({item_type:x.type})) : '') + (x.scope === 'full' ? ' · 全文' : '') + '</button>').join('');
    if (!form.q) {
      meta.textContent = '可用空格组合多个关键词，也可粘贴 DOI、PMID 或 NCT 登记号。';
      result.innerHTML = '<div class="search-empty">保存追踪后，再次打开即可核对新增记录和内容变化。检索条件只存于本机。</div>';
      return;
    }
    const path = form.scope === 'full' ? state.meta.storage.search : state.meta.storage.quick || state.meta.storage.search;
    if (!indexes.has(path)) {
      meta.textContent = form.scope === 'full' ? '正在读取原始摘要…' : '正在读取文献目录…';
      result.replaceChildren();
      const load = fetchVersioned(path).then(data => data.docs.map(doc => prepare(doc, specialtyOf(doc.specialty_id))));
      indexes.set(path, load);
    }
    try {
      const index = await indexes.get(path);
      if (!state.searchOpen || request !== pending) return;
      const hits = find(index, form.q, form.type);
      const recent = entry => current && entry.doc.tracked_at > current.since;
      const updates = current ? hits.filter(recent) : [];
      const list = onlyNew && current ? updates : hits;
      meta.innerHTML = '匹配 ' + hits.length + ' 条' + (current ?
        ' · 自 ' + esc(dateText(current.since)) + ' 起 ' +
        '<button data-search-action="new" aria-pressed="' + onlyNew + '">' + (onlyNew ? '显示全部' : updates.length + ' 条新增或变化') + '</button>' +
        '<button data-search-action="read">标为已读</button>' : '');
      result.innerHTML = list.slice(0, limit).map(entry => {
        const doc = entry.doc;
        const flag = recent(entry) ? (doc.changed_fields?.length ? doc.changed_fields.join('、') + '变更' : '新增') : '';
        return '<a class="search-row" href="#/item/' + encodeURIComponent(doc.id) + '">' +
          '<span class="search-row-main"><span class="search-row-title">' + esc(doc.title_zh || doc.title) + '</span>' +
          '<span class="search-row-meta">' + esc([typeLabel(doc), specialtyOf(doc.specialty_id).short,
            dateText(doc.published_at), [...new Set(doc.identifiers)].join(' · '), flag].filter(Boolean).join(' · ')) +
          '</span></span></a>';
      }).join('') + (list.length > limit ? '<button class="btn" data-search-action="more">加载更多</button>' : '');
      if (!list.length) result.innerHTML = '<div class="search-empty">' + (onlyNew ? '没有未读更新。' :
        form.scope === 'full' ? '尝试减少关键词或切换类型。' : '可勾选「含原始摘要」扩大检索范围。') + '</div>';
    } catch {
      indexes.delete(path);
      if (request !== pending) return;
      meta.textContent = '索引未能加载';
      result.innerHTML = '<button class="btn" data-search-action="retry">重新加载</button>';
    }
  }
  function close() {
    if (!state.searchOpen) return;
    state.searchOpen = false;
    panel.hidden = true;
    panel.setAttribute('aria-hidden', 'true');
    document.body.classList.remove('search-open');
    previous?.focus({ preventScroll: true });
    if (location.hash.startsWith('#/search?')) history.replaceState(null, '', '#/');
  }
  field.addEventListener('input', e => {
    clearTimeout(debounce);
    if (!e.isComposing) debounce = setTimeout(refresh, 80);
  });
  field.addEventListener('compositionend', refresh);
  type.addEventListener('change', refresh);
  scope.addEventListener('change', refresh);
  panel.addEventListener('click', e => {
    const btn = e.target.closest('button');
    if (e.target === panel || btn === el('close') || e.target.closest('.search-row')) return close();
    if (!btn) return;
    if (btn.dataset.saved != null) return select(savedQueries[Number(btn.dataset.saved)]);
    const action = btn.dataset.searchAction;
    if (btn === el('clear')) return select({q:''});
    if (action === 'more') { limit += 24; return draw(); }
    if (action === 'new') { onlyNew = !onlyNew; return draw(); }
    if (action === 'retry') return refresh();
    const form = get();
    if (!form.q) return;
    if (btn === el('share')) {
      copyText(location.href.split('#')[0] + '#/search?' + new URLSearchParams(form));
    } else if (btn === el('save') || action === 'read') {
      const keep = savedQueries.filter(x => !same(form, x));
      const remove = btn === el('save') && keep.length < savedQueries.length;
      if (!remove && keep.length >= 16) return toast('本机最多保存 16 组条件，请先移除一组');
      if (!remove) keep.unshift({...form, since:state.meta.site.generated_at});
      if (persist(keep)) {
        toast(remove ? '已移除追踪' : action === 'read' ? '已标为已读' : '已保存到本机');
        refresh();
      }
    }
  });
  panel.addEventListener('keydown', e => {
    if (e.isComposing) return;
    if (e.key === 'Enter' && e.target === field) {
      e.preventDefault();
      result.querySelector('a')?.focus();
    }
    if (e.key === 'Tab') {
      const items = [...panel.querySelectorAll('input,select,button,a')].filter(n => n.getClientRects().length);
      if (e.shiftKey && e.target === items[0]) { e.preventDefault(); items.at(-1)?.focus(); }
      else if (!e.shiftKey && e.target === items.at(-1)) { e.preventDefault(); items[0]?.focus(); }
    }
  });
  return {
    open(params) {
      if (!state.searchOpen) previous = document.activeElement;
      state.searchOpen = true;
      panel.hidden = false;
      panel.setAttribute('aria-hidden', 'false');
      document.body.classList.add('search-open');
      if (params) select(params);
      else { field.focus(); refresh(); }
    },
    close,
    invalidate() { indexes.clear(); if (state.searchOpen) refresh(); },
  };
}
