/* 左側滑出的更多篩選。首頁可以複選；其他頁點了就去該分類的頁面 */
import { $, $$ } from './dom.js';
import { CALM } from './motion/frame.js';

let pickFilter = null;
export const setFilter = (f) => (pickFilter = f);

/* 換頁時把側邊選單恢復成沒選 */
export function resetDrawer() {
  $$('[data-fn]').forEach((x) => (x.hidden = true));
  pickFilter = null;
  $$('#drawer [data-g]').forEach((x) => x.removeAttribute('aria-pressed'));
}

export function setupDrawer() {
  const d = $('#drawer');
  if (!d) return;
  const shut = () => {
    if (!d.open) return;
    if (CALM) return d.close();
    d.classList.add('out');
    setTimeout(() => {
      d.classList.remove('out');
      d.close();
    }, 220);
  };
  /* part 是 venue 或 ip 時，打開後直接捲到那一段 */
  const open = (part) => {
    if (d.open) return;
    d.classList.toggle('nav', !pickFilter);
    d.showModal();
    const box = $('.db', d),
      to = part && $('[data-part="' + part + '"]', d);
    box.scrollTop = to ? to.getBoundingClientRect().top - box.getBoundingClientRect().top + box.scrollTop - 16 : 0;
  };
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-open]');
    if (b) open(b.dataset.open);
  });
  /* 拉籤也可以用手指或滑鼠往右拉 */
  const tb = $('.tab');
  let x0 = null;
  tb.addEventListener('pointerdown', (e) => {
    x0 = e.clientX;
    tb.setPointerCapture(e.pointerId);
  });
  tb.addEventListener('pointermove', (e) => {
    if (x0 !== null && e.clientX - x0 > 24) {
      x0 = null;
      open();
    }
  });
  ['pointerup', 'pointercancel'].forEach((n) => tb.addEventListener(n, () => (x0 = null)));
  d.addEventListener('cancel', (e) => {
    e.preventDefault();
    shut();
  });
  d.addEventListener('click', (e) => {
    if (e.target === d || e.target.closest('[data-close]')) return shut();
    if (e.target.closest('[data-clear]')) return pickFilter && pickFilter.clear();
    const a = e.target.closest('[data-g]');
    if (!a) return;
    if (pickFilter) {
      e.preventDefault();
      pickFilter.toggle(a.dataset.g, a.dataset.v);
    } else d.close();
  });
}
