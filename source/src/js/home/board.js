/* 精選看板：自己輪播，滑過名字就翻到那一檔，滑鼠停在上面會暫停；結束的活動自動收起 */
import { $, $$ } from '../dom.js';
import { num, today } from '../dates.js';
import { byId, status } from '../events.js';
import { CALM, MOUSE } from '../motion/frame.js';
import { flip } from './flip.js';

export function setupBoard(root) {
  const pk = $$('[data-pick]', root).filter((a) => {
    if (status(byId[a.dataset.pick]) !== 'ended') return true;
    $('.big[data-slug="' + a.dataset.pick + '"]', root).remove();
    a.parentNode.remove();
    return false;
  });
  const lead = $('.lead', root),
    tiles = $$('.word3 .fl', root),
    nums = $$('.num .fl', root),
    pool = pk.map((a) => byId[a.dataset.pick].word).join('');
  let at = -1,
    hold = false,
    picked = false;
  const sel = (n) => {
    if (n === at) return;
    at = n;
    const e = byId[pk[n].dataset.pick],
      w = [...e.word],
      soon = e.start > today,
      left = soon ? num(e.start) - num(today) : e.end ? num(e.end) - num(today) : 0;
    pk.forEach((a, i) => a.classList.toggle('now', i === n));
    $$('.big', root).forEach((x) => x.classList.toggle('now', x.dataset.slug === e.slug));
    tiles.forEach((t, i) =>
      flip(
        t,
        w[i] || '\u3000',
        i * 110,
        [0, 1].map((k) => pool[(i * 3 + k * 2 + n + 1) % pool.length]),
      ),
    );
    const s3 = String(left).padStart(3, '0');
    nums.forEach((t, i) =>
      flip(t, s3[i], 200 + i * 80, [String((+s3[i] + 7) % 10), String((+s3[i] + 9) % 10)]),
    );
    $('.count', root).hidden = !soon && !e.end;
    $('#unit', root).textContent = soon ? '天後開始' : '天後結束';
  };
  if (pk.length) {
    sel(0);
    pk.forEach((a, i) => {
      a.onpointerenter = a.onfocus = () => sel(i);
      if (!MOUSE)
        a.onclick = (e) => {
          e.preventDefault();
          picked = true;
          sel(i);
        };
    });
    lead.onpointerenter = lead.onfocus = () => (hold = true);
    lead.addEventListener('focusin', () => (hold = true));
    lead.onpointerleave = () => (hold = false);
    if (!CALM && pk.length > 1) {
      const tm = setInterval(() => {
        if (!lead.isConnected) return clearInterval(tm);
        const r = lead.getBoundingClientRect();
        if (!hold && !picked && !document.hidden && r.bottom > 0 && r.top < innerHeight)
          sel((at + 1) % pk.length);
      }, 5200);
    }
  } else lead.hidden = true;
}
