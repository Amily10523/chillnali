/* 跑馬燈：自己慢慢走，也跟著滑鼠左右滑；滑鼠越快，字越斜。捲出畫面就停 */
import { $ } from '../dom.js';
import { CALM, MOUSE, mix, mouse, onFrame, wake } from './frame.js';

export function setupMarquee(root) {
  const d = $('.mq div', root);
  if (!d || !MOUSE || CALM) return;
  d.style.animation = 'none';
  let base = 0,
    off = 0,
    skew = 0,
    start = null,
    half = 0,
    seen = true;
  /* 寬度只在改變時量一次，不用每個畫面都量 */
  new ResizeObserver(() => {
    half = d.scrollWidth / 2;
    wake();
  }).observe(d);
  new IntersectionObserver(([x]) => {
    seen = x.isIntersecting;
    wake();
  }).observe(d.parentNode);
  onFrame((dt) => {
    if (!d.isConnected) return null;
    if (!half || !seen) return false;
    base += dt * 0.045;
    if (mouse.on) {
      if (start === null) start = mouse.x;
      off = mix(off, (mouse.x - start) * 0.7, 0.05);
    }
    skew = mix(skew, Math.max(-16, Math.min(16, mouse.v * 9)), 0.08);
    const x = (((base + off) % half) + half) % half;
    d.style.transform = `translateX(${-x}px) skewX(${skew.toFixed(2)}deg)`;
    return true;
  });
}
