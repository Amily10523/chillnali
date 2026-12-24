/* 貼紙：滑到哪張票，就跳出它的類型、日期、地點。由活動資料自動產生 */
import { $ } from '../dom.js';
import { md } from '../dates.js';
import { byId, status } from '../events.js';
import { CALM, MOUSE, mouse, mix, onFrame } from './frame.js';
import { DISC, PLACE, SHAPE, SHORT } from './sticker-art.js';

export function setupStickers(root) {
  const g = $('.grid', root);
  if (!g || !MOUSE || CALM) return;
  const P = [0, 1, 2].map((i) => {
    const p = document.createElement('div');
    p.className = 'pop';
    p.setAttribute('aria-hidden', 'true');
    p.innerHTML =
      '<i><svg viewBox="0 0 136 136" stroke="#1F4DB8" stroke-width="2.6" stroke-linejoin="round"></svg><b></b></i>';
    g.append(p);
    return { p, x: 0, y: 0, k: [0.05, 0.09, 0.065][i] };
  });
  let cur = null,
    tm = 0;
  const hide = () => {
    clearTimeout(tm);
    cur = null;
    P.forEach((o) => o.p.classList.remove('in'));
  };
  const show = (c) => {
    const e = byId[c.dataset.slug],
      w = c.offsetWidth,
      l = c.offsetLeft,
      t = c.offsetTop,
      W = g.clientWidth,
      s = status(e),
      day = s === 'upcoming' || s === 'later' || !e.end ? e.start : e.end;
    const data = [
      [
        SHAPE[e.type],
        '#FFE58A',
        '#132F78',
        SHORT[e.type],
        '-12deg',
        l - 14,
        t + c.offsetHeight - 6,
      ],
      [DISC, '#1F4DB8', '#fff', md(day), '10deg', l + w + 6, t + 72],
      [
        PLACE,
        '#DCE8FB',
        '#132F78',
        e.vshort.length > 3
          ? e.vshort.slice(0, Math.ceil(e.vshort.length / 2)) +
            '\n' +
            e.vshort.slice(Math.ceil(e.vshort.length / 2))
          : e.vshort,
        '7deg',
        l + w + 2,
        t + c.offsetHeight - 14,
      ],
    ];
    P.forEach((o, i) => {
      const [sv, f, col, txt, r, x, y] = data[i],
        el = $('i', o.p);
      $('svg', el).setAttribute('fill', f);
      $('svg', el).innerHTML = sv;
      const b = $('b', el);
      b.textContent = txt;
      b.className = i === 1 ? 'd' : '';
      el.style.setProperty('--r', r);
      el.style.setProperty('--c', col);
      el.style.transitionDelay = i * 45 + 'ms';
      o.hx = Math.max(-12, Math.min(W + 8, x));
      o.hy = y;
      o.x = o.hx;
      o.y = o.hy;
      o.p.style.transform = `translate(${o.x}px,${o.y}px)`;
      o.p.classList.add('in');
    });
  };
  g.addEventListener('pointermove', (e) => {
    const c = e.target.closest('.card');
    if (c === cur) return;
    hide();
    cur = c;
    if (c && !c.classList.contains('ended')) tm = setTimeout(() => show(c), 130);
  });
  g.addEventListener('pointerleave', hide);
  g.addEventListener('refresh', hide);
  onFrame(() => {
    if (!g.isConnected) return null;
    if (!cur) return false;
    const r = cur.getBoundingClientRect(),
      dx = mouse.x - r.left - r.width / 2,
      dy = mouse.y - r.top - r.height / 2;
    P.forEach((o, i) => {
      if (o.hx == null) return;
      const f = [0.16, -0.12, 0.2][i];
      o.x = mix(o.x, o.hx + dx * f, o.k * 1.6);
      o.y = mix(o.y, o.hy + dy * f, o.k * 1.6);
      o.p.style.transform = `translate(${o.x.toFixed(1)}px,${o.y.toFixed(1)}px)`;
    });
    return true;
  });
}
