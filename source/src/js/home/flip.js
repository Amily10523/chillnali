/* 翻牌：上半片往下翻、下半片接上；中間先閃過幾個別的字 */
import { $, $$ } from '../dom.js';
import { CALM } from '../motion/frame.js';

export function flip(f, to, wait, via) {
  const seq = [...via, to],
    one = () => {
      const n = seq.shift();
      if (n === undefined || !f.isConnected) return;
      const [a, b] = f.children,
        old = a.textContent;
      if (old === n) return one();
      const A = a.cloneNode(true),
        B = b.cloneNode(true);
      $('u', a).textContent = n;
      $('u', B).textContent = n;
      f.append(A, B);
      const t = seq.length ? 90 : 170;
      B.style.transform = 'rotateX(90deg)';
      A.animate([{ transform: 'rotateX(0)' }, { transform: 'rotateX(-90deg)' }], {
        duration: t,
        easing: 'ease-in',
        fill: 'forwards',
      }).onfinish = () => {
        A.remove();
        B.animate([{ transform: 'rotateX(90deg)' }, { transform: 'rotateX(0)' }], {
          duration: t,
          easing: seq.length ? 'linear' : 'cubic-bezier(.3,1.5,.6,1)',
          fill: 'forwards',
        }).onfinish = () => {
          $('u', b).textContent = n;
          B.remove();
          one();
        };
      };
    };
  clearTimeout(f.t);
  f.getAnimations({ subtree: true }).forEach((x) => x.cancel());
  [...f.children].slice(2).forEach((x) => x.remove());
  f.children[1].firstChild.textContent = f.children[0].textContent;
  if (CALM) {
    $$('u', f).forEach((u) => (u.textContent = to));
    return;
  }
  f.t = setTimeout(one, wait);
}
