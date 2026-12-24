/* 日曆：點一天就是那天，再點後面的日子就變成一段期間 */
import { $, $$, el } from '../dom.js';
import { dow, label, md, num, today } from '../dates.js';
import { EV } from '../events.js';

export function picker(box, get, set) {
  const last = EV.reduce((m, e) => (e.end > m ? e.end : m), today),
    ym = (d) => +d.slice(0, 4) * 12 + +d.slice(5, 7) - 1,
    lo = ym(today),
    hi = Math.max(lo, ym(last));
  let cur = lo,
    half = null,
    focus = null;
  const month = (k) => {
    const y = Math.floor(k / 12),
      m = (k % 12) + 1,
      p = (n) => String(n).padStart(2, '0'),
      n = new Date(Date.UTC(y, m, 0)).getUTCDate(),
      off = dow(`${y}-${p(m)}-01`),
      [a, b] = get();
    const w = el('div', 'mon');
    w.append(el('h3', '', `${y} 年 ${m} 月`));
    const g = el('div', 'days7');
    [...'日一二三四五六'].forEach((x) => g.append(el('span', '', x)));
    for (let i = 1; i <= n; i++) {
      const d = `${y}-${p(m)}-${p(i)}`,
        q = el('button', '', i);
      q.type = 'button';
      q.dataset.d = d;
      q.disabled = d < today;
      if (i === 1) q.style.gridColumnStart = off + 1;
      q.className =
        (d >= a && d <= b ? 'in' : '') +
        (d === a ? ' s' : '') +
        (d === b ? ' e' : '') +
        (d === today ? ' now' : '');
      q.setAttribute('aria-label', label(d));
      q.setAttribute('aria-pressed', d >= a && d <= b);
      q.onclick = () => {
        focus = d;
        if (half && d > half) {
          const s = half;
          half = null;
          set(s, d);
        } else {
          half = d;
          set(d, d);
        }
        draw();
      };
      q.onpointerenter = () => {
        if (half)
          $$('button[data-d]', box).forEach((z) =>
            z.classList.toggle('pre', z.dataset.d > half && z.dataset.d <= d),
          );
      };
      g.append(q);
    }
    w.append(g);
    return w;
  };
  const draw = () => {
    box.textContent = '';
    const [a, b] = get(),
      h = el('div', 'calh'),
      L = el('button', 'btn', '‹'),
      N = el('button', 'btn', '›'),
      ok = el('button', 'btn done', '選好了');
    L.setAttribute('aria-label', '上個月');
    N.setAttribute('aria-label', '下個月');
    L.disabled = cur <= lo;
    N.disabled = cur >= hi;
    L.onclick = () => {
      cur--;
      draw();
    };
    N.onclick = () => {
      cur++;
      draw();
    };
    const t = el(
      'p',
      '',
      half
        ? '已選 ' + md(half) + '，再點後面一天就變成期間'
        : a === b
          ? '點一天，或點頭尾兩天選一段期間'
          : md(a) + ' 到 ' + md(b) + '，共 ' + (num(b) - num(a) + 1) + ' 天',
    );
    t.setAttribute('aria-live', 'polite');
    h.append(L, t, N);
    const ms = el('div', 'mons');
    ms.append(month(cur));
    if (cur < hi) ms.append(month(cur + 1));
    ok.onclick = () => {
      half = null;
      box.hidden = true;
      set(...get());
    };
    box.append(h, ms, ok);
    if (focus) {
      const f = $('button[data-d="' + focus + '"]', box);
      if (f) f.focus({ preventScroll: true });
    }
  };
  return {
    open() {
      half = null;
      focus = null;
      cur = Math.min(hi, Math.max(lo, ym(get()[0])));
      box.hidden = false;
      draw();
    },
  };
}
