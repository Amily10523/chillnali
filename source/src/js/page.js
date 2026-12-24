/* 每一頁都會跑的部分：狀態、日期、加入清單 */
import { $, $$ } from './dom.js';
import { md, today } from './dates.js';
import { byId, status, STATUS } from './events.js';
import { list, toggle, track } from './store.js';
import { downloadCalendar } from './calendar-file.js';

/* 清單有變動時，更新數量和每顆按鈕 */
export function paint(root) {
  const l = list();
  $$('[data-count]').forEach((x) => (x.textContent = l.length));
  $$('[data-add]', root).forEach((b) => {
    const on = l.includes(b.dataset.add);
    b.setAttribute('aria-pressed', on);
    b.textContent = on ? '已加入 ✓' : '＋ 加入清單';
    const c = b.closest('.card');
    if (c) {
      c.classList.toggle('on', on);
      b.setAttribute('aria-label', (on ? '移出清單：' : '加入清單：') + byId[b.dataset.add].name);
    }
  });
}

export function setupPage(root) {
  $$('[data-st]', root).forEach((x) => {
    const s = status(byId[x.dataset.st]);
    x.textContent = STATUS[s];
    x.className = 'tag st s-' + (s === 'later' ? 'upcoming' : s);
  });
  $$('.card,.big', root).forEach((c) => {
    const e = byId[c.dataset.slug],
      t = $('time', c),
      x = e.start > today || !e.end ? e.start : e.end;
    t.dateTime = x;
    t.innerHTML = `<b>${md(x)}</b> ${x === e.start && (e.start > today || !e.end) ? '開始' : '結束'}`;
  });
  $$('.grid', root).forEach((g) => {
    $$('.card', g)
      .filter((c) => status(byId[c.dataset.slug]) === 'ended')
      .forEach((c) => {
        c.classList.add('ended');
        g.append(c);
      });
  });
  $$('[data-add]', root).forEach(
    (b) =>
      (b.onclick = () => {
        toggle(b.dataset.add);
        paint(root);
      }),
  );
  $$('[data-out]', root).forEach((a) =>
    a.addEventListener('click', () => track('official_click', { event_slug: a.dataset.out })),
  );
  const ics = $('[data-ics]', root);
  if (ics) ics.onclick = () => downloadCalendar(byId[ics.dataset.ics]);
}
