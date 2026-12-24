/* 圖釘：跳到你正在看的那張票上。純裝飾，不影響內容 */
import { $, $$ } from '../dom.js';
import { PIN } from './pin-art.js';

let io;
export function setupPin(root) {
  if (io) io.disconnect();
  const g = $('.grid', root);
  if (!g) return;
  const p = document.createElement('div');
  p.id = 'pin';
  p.setAttribute('aria-hidden', 'true');
  p.innerHTML = PIN;
  g.append(p);
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches,
    touch = !matchMedia('(hover:hover)').matches;
  let cur = null,
    X = 0,
    Y = 0,
    an = null,
    tm = 0,
    want = null;
  const look = $('.look', p),
    pupil = $('.pu', p);
  let zoom = null;
  /* 換到新的票：眼珠先縮小，落地時放大一下 */
  const widen = () => {
    if (zoom) zoom.cancel();
    zoom = pupil.animate(
      [
        { transform: 'scale(1)' },
        { transform: 'scale(.55)', offset: 0.3 },
        { transform: 'scale(.55)', offset: 0.55 },
        { transform: 'scale(1.14)', offset: 0.78 },
        { transform: 'scale(1)' },
      ],
      { duration: 1000, easing: 'ease-in-out' },
    );
  };
  const spot = (c) => [c.offsetLeft + c.offsetWidth - 78, c.offsetTop - 55];
  /* 換卡片才跳一次：從目前畫面上的位置起跳，拋物線落地，落地時壓一下 */
  const to = (c, jump = true) => {
    if (!c || c.hidden || (c === cur && jump)) return;
    const [nx, ny] = spot(c);
    let sx = X,
      sy = Y;
    if (an && an.playState === 'running') {
      const m = new DOMMatrix(getComputedStyle(p).transform);
      sx = m.m41;
      sy = m.m42;
    }
    if (an) an.cancel();
    p.style.transform = `translate(${nx}px,${ny}px)`;
    const d = Math.hypot(nx - sx, ny - sy);
    if (cur && jump && !calm && d > 4) {
      const h = Math.min(70, 26 + d * 0.09),
        k = [],
        N = 16,
        lean = Math.max(-10, Math.min(10, (nx - sx) / 30));
      for (let i = 0; i <= N; i++) {
        const t = i / N,
          q = 4 * t * (1 - t);
        k.push({
          offset: t * 0.82,
          transform: `translate(${sx + (nx - sx) * t}px,${sy + (ny - sy) * t - h * q}px) rotate(${lean * q}deg) scale(1,1)`,
        });
      }
      k.push(
        { offset: 0.9, transform: `translate(${nx}px,${ny}px) rotate(0deg) scale(1.1,.86)` },
        { offset: 1, transform: `translate(${nx}px,${ny}px) rotate(0deg) scale(1,1)` },
      );
      an = p.animate(k, { duration: Math.min(720, 430 + d * 0.35) });
      widen();
    }
    cur = c;
    X = nx;
    Y = ny;
  };
  const go = (c) => {
    if (!c || c === want) return;
    want = c;
    clearTimeout(tm);
    tm = setTimeout(() => to(c), 110);
  };
  const first = () => {
    cur = null;
    want = null;
    clearTimeout(tm);
    to(
      $$('.card', g).find((c) => !c.hidden),
      false,
    );
    p.hidden = !cur;
  };
  const place = () => {
    if (cur) to(cur, false);
  };
  first();
  g.addEventListener('refresh', first);
  addEventListener('resize', place);
  if (document.fonts) document.fonts.ready.then(place);
  if (!touch) {
    g.addEventListener('pointermove', (e) => {
      go(e.target.closest('.card'));
      const r = g.getBoundingClientRect(),
        dx = e.clientX - r.left - X - 23,
        dy = e.clientY - r.top - Y - 20,
        l = Math.hypot(dx, dy) || 1,
        n = Math.min(2.5, l / 18);
      look.style.transform = `translate(${(dx / l) * n}px,${(dy / l) * n}px)`;
    });
    g.addEventListener('pointerleave', () => {
      look.style.transform = '';
    });
  } else if ('IntersectionObserver' in window) {
    io = new IntersectionObserver(
      (x) =>
        x.forEach((n) => {
          n.target.classList.toggle('lit', n.isIntersecting);
          if (n.isIntersecting) go(n.target);
        }),
      { rootMargin: '-44% 0px -50% 0px' },
    );
    $$('.card', g).forEach((c) => io.observe(c));
  }
  g.addEventListener('focusin', (e) => to(e.target.closest('.card')));
}
