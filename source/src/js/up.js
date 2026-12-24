/* 右邊的「回頂部」：往下捲超過大約一個畫面才出現 */
import { $ } from './dom.js';
import { CALM } from './motion/frame.js';

export function setupUp() {
  const b = $('.up');
  if (!b) return;
  const show = () => b.classList.toggle('on', scrollY > innerHeight * 0.8);
  addEventListener('scroll', show, { passive: true });
  b.onclick = () => {
    scrollTo({ top: 0, behavior: CALM ? 'auto' : 'smooth' });
    $('.logo').focus({ preventScroll: true });
  };
  show();
}
