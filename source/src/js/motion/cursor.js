/* 外圈游標，和會被滑鼠吸過去的按鈕 */
import { $ } from '../dom.js';
import { CALM, MOUSE, mix, mouse, onFrame, wake } from './frame.js';

const DARK = '.mq,footer,.board,.routes,.ck .hero,.answer,.chip,.btn,.stub';

/* 游標是不是在深色底上（是的話外圈要變白） */
function onDark(t) {
  if (!document.body.classList.contains('ev')) return !!t.closest(DARK);
  const hero = $('.ev .hero');
  const white =
    hero &&
    mouse.y > $('header').getBoundingClientRect().bottom &&
    mouse.y < hero.getBoundingClientRect().bottom;
  return !white && !t.closest('.btn,.chip,.answer,.qa');
}

export function setupCursor() {
  if (!MOUSE || CALM) return;
  const ring = document.createElement('div');
  ring.id = 'ring';
  ring.className = 'off';
  ring.setAttribute('aria-hidden', 'true');
  ring.innerHTML = '<i></i>';
  document.body.append(ring);
  let rx = 0,
    ry = 0,
    mag = null,
    target = null;

  const free = () => {
    if (!mag) return;
    mag.style.transform = '';
    mag.style.transition = '';
    mag = null;
  };
  const pull = () => {
    const r = mag.getBoundingClientRect(),
      m = new DOMMatrix(getComputedStyle(mag).transform),
      cx = r.left - m.m41 + r.width / 2,
      cy = r.top - m.m42 + r.height / 2;
    mag.style.transition = 'transform .12s ease-out,background-color .18s,color .18s';
    mag.style.transform = `translate(${((mouse.x - cx) * 0.2).toFixed(1)}px,${((mouse.y - cy) * 0.3).toFixed(1)}px)`;
  };
  /* 滑鼠一秒可能動上百次，每個畫面只算一次就好 */
  const look = (t) => {
    ring.classList.toggle('off', !!t.closest('input'));
    ring.classList.toggle('dot', !!t.closest('a,button'));
    ring.classList.toggle('inv', onDark(t));
    const b = t.closest('.btn,.chip,.logo');
    if (b !== mag) {
      free();
      mag = b;
    }
    if (mag) pull();
  };

  addEventListener('pointermove', (e) => {
    const n = performance.now();
    if (mouse.on) mouse.v = mix(mouse.v, (e.clientX - mouse.x) / Math.max(8, n - mouse.t), 0.4);
    else {
      rx = e.clientX;
      ry = e.clientY;
    }
    Object.assign(mouse, { x: e.clientX, y: e.clientY, t: n, on: true });
    target = e.target.closest ? e.target : document.body;
    wake();
  });
  document.documentElement.addEventListener('pointerleave', () => {
    ring.classList.add('off');
    free();
    target = null;
    mouse.on = false;
  });
  onFrame(() => {
    if (target) {
      look(target);
      target = null;
    }
    rx = mix(rx, mouse.x, 0.2);
    ry = mix(ry, mouse.y, 0.2);
    ring.style.transform = `translate(${rx}px,${ry}px)`;
    return Math.abs(rx - mouse.x) + Math.abs(ry - mouse.y) > 0.2;
  });
}
