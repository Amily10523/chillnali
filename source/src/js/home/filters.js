/* 首頁篩選：上排按鈕、搜尋框、側邊選單和已選標籤都看同一份狀態 */
import { $, $$ } from '../dom.js';
import { today, weekend } from '../dates.js';
import { byId, overlap, status } from '../events.js';
import { track } from '../store.js';
import { setFilter } from '../drawer.js';

export function setupFilters(root) {
  const f = {
      when: 'all',
      free: false,
      q: '',
      type: new Set(),
      month: new Set(),
      venue: new Set(),
      ip: new Set(),
    },
    dr = $('#drawer');
  const apply = () => {
    let n = 0;
    const [a, b] = weekend();
    $$('.card', root).forEach((c) => {
      const e = byId[c.dataset.slug],
        s = status(e);
      let ok = f.month.size
        ? [...f.month].some((m) => overlap(e, m + '-01', m + '-31'))
        : f.when === 'weekend'
          ? overlap(e, a, b)
          : f.when === 'future'
            ? e.start > today
            : s !== 'ended';
      ['type', 'venue', 'ip'].forEach((k) => (ok = ok && (!f[k].size || f[k].has(e[k]))));
      ok = ok && (!f.free || e.rule === 'free');
      const h = (e.name + e.word + e.ipname + e.vname + e.vshort + e.district + e.tname).toLowerCase();
      ok =
        ok &&
        f.q
          .toLowerCase()
          .split(/\s+/)
          .every((w) => h.includes(w));
      c.hidden = !ok;
      if (ok) n++;
    });
    $('#n', root).textContent = n;
    $('#none', root).hidden = n > 0;
    $('.grid', root).dispatchEvent(new Event('refresh'));
    /* 上排按鈕、側邊選單、已選標籤都看同一份狀態 */
    $$('#filters [data-k]', root).forEach((x) => {
      const { k, v } = x.dataset;
      x.setAttribute(
        'aria-pressed',
        k === 'free'
          ? f.free
          : k === 'type'
            ? v === 'all'
              ? !f.type.size
              : f.type.has(v)
            : f.month.size
              ? f.month.has(v)
              : f.when === v,
      );
    });
    $$('[data-g]', dr).forEach((x) => {
      const { g, v } = x.dataset;
      x.setAttribute(
        'aria-pressed',
        g === 'free' ? f.free : g === 'when' ? !f.month.size && f.when === v : f[g].has(v),
      );
    });
    const pk = $('#picked', root);
    pk.textContent = '';
    ['venue', 'ip'].forEach((g) =>
      f[g].forEach((v) => {
        const x = document.createElement('button'),
          t = $('[data-g="' + g + '"][data-v="' + v + '"]', dr).firstChild.textContent.trim();
        x.className = 'chip';
        x.textContent = t + ' ✕';
        x.setAttribute('aria-label', '取消篩選：' + t);
        x.onclick = () => {
          f[g].delete(v);
          apply();
        };
        pk.append(x);
      }),
    );
    pk.hidden = !pk.children.length;
    const c = (f.when !== 'all') + f.free + f.type.size + f.month.size + f.venue.size + f.ip.size;
    $$('[data-fn]').forEach((x) => {
      x.textContent = c;
      x.hidden = !c;
    });
    $('[data-res]', dr).textContent = n;
  };
  $$('#filters [data-k]', root).forEach(
    (x) =>
      (x.onclick = () => {
        const { k, v } = x.dataset;
        if (k === 'free') f.free = !f.free;
        else if (k === 'type') {
          const on = f.type.has(v) && f.type.size === 1;
          f.type.clear();
          if (v !== 'all' && !on) f.type.add(v);
        } else if (/^\d/.test(v)) {
          const on = f.month.has(v) && f.month.size === 1;
          f.month.clear();
          f.when = 'all';
          if (!on) f.month.add(v);
        } else {
          f.month.clear();
          f.when = v;
        }
        track('filter_use', { filter: k });
        apply();
      }),
  );
  $('#q', root).oninput = (ev) => {
    f.q = ev.target.value.trim();
    apply();
  };
  setFilter({
    toggle(g, v) {
      if (g === 'free') f.free = !f.free;
      else if (g === 'when') {
        f.month.clear();
        f.when = f.when === v ? 'all' : v;
      } else {
        f[g].has(v) ? f[g].delete(v) : f[g].add(v);
        if (g === 'month') f.when = 'all';
      }
      track('filter_use', { filter: g });
      apply();
    },
    clear() {
      f.when = 'all';
      f.free = false;
      ['type', 'month', 'venue', 'ip'].forEach((k) => f[k].clear());
      apply();
    },
  });
  apply();
}
