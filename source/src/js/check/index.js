/* 這天想去哪：選日期、算出清單裡哪些能去，再把結果畫出來 */
import { $, $$, el } from '../dom.js';
import { dow, iso, md, num, today, weekend } from '../dates.js';
import { byId } from '../events.js';
import { list, load, save, toggle, track } from '../store.js';
import { paint } from '../page.js';
import { judgeRange } from './judge.js';
import { picker } from './picker.js';
import { emptyBox, legend, routes, summary, ticket } from './results.js';
import { shareButton } from './share.js';

const SAMPLE = [
  'chiikawa-clinic-huashan-2026',
  'haikyu-10th-exhibition-songshan-2026',
  'ufotable-popup-a11-2026',
  'pokemon-craft-exhibition-songshan-2027',
];

/* 從分享連結或上次的選擇決定日期，預設這週末 */
function firstRange(wk) {
  const q = new URLSearchParams(location.search),
    ok = (d) => /^\d{4}-\d\d-\d\d$/.test(d || '');
  if (q.get('events')) {
    save(
      'list',
      q
        .get('events')
        .split(',')
        .filter((s) => byId[s]),
    );
    track('shared_check_open');
  }
  let a, b;
  if (ok(q.get('date'))) {
    a = q.get('date');
    b = ok(q.get('to')) ? q.get('to') : a;
  } else {
    a = load('day', wk[0]);
    b = load('dayTo', a === wk[0] ? wk[1] : a);
  }
  if (a < today) a = today;
  return [a, b < a ? a : b];
}

export function setupCheck(root) {
  const wk = weekend(),
    out = $('#out', root),
    box = $('#days', root),
    cal = $('#cal', root);
  let [day, to] = firstRange(wk);

  const draw = () => {
    save('day', day);
    save('dayTo', to);
    mark();
    out.textContent = '';
    const l = list().map((s) => byId[s]),
      booked = load('booked', []);
    if (!l.length) {
      out.append(
        emptyBox(() => {
          save('list', SAMPLE);
          draw();
        }),
      );
      return paint(root);
    }
    const res = l.map((e) => [e, ...judgeRange(e, day, to, booked)]),
      cards = el('div', 'cks'),
      go = res.filter((r) => r[1] !== 'no').map((r) => r[0]);
    const onBooked = (e, on) => {
      save('booked', on ? booked.filter((x) => x !== e.slug) : [...booked, e.slug]);
      draw();
    };
    const onRemove = (e) => {
      toggle(e.slug);
      draw();
    };
    ['ok', 'warn', 'no'].forEach((k) =>
      res
        .filter((r) => r[1] === k)
        .forEach(([e, , why]) =>
          cards.append(ticket(e, k, why, { one: day === to, booked, onBooked, onRemove })),
        ),
    );
    out.append(summary(res, day, to), legend(), cards);
    if (go.length > 1) out.append(routes(go));
    out.append(shareButton(l, go, day, to));
    paint(root);
    track('check_view');
  };

  const choose = (a, b) => {
    day = a;
    to = b;
    draw();
  };
  const P = picker(cal, () => [day, to], choose),
    pick = el('button', 'chip cal'),
    nx = iso(num(today) + ((6 - dow(today) + 7) % 7) + (dow(today) === 0 ? 0 : 7));

  /* 日期按鈕：選到哪一顆就亮哪一顆，都不是就亮「選日期」 */
  function mark() {
    let hit = false;
    $$('[data-day]', box).forEach((x) => {
      const y = !hit && cal.hidden && x.dataset.day === day && x.dataset.to === to;
      if (y) hit = true;
      x.setAttribute('aria-pressed', y);
    });
    pick.textContent = hit ? '選日期' : '選日期 ';
    if (!hit) pick.append(el('small', '', day === to ? md(day) : md(day) + '–' + md(to)));
    pick.setAttribute('aria-pressed', !hit);
    pick.setAttribute('aria-expanded', !cal.hidden);
  }

  box.textContent = '';
  [
    ['今天', today, today],
    ['這週末', ...wk],
    ['下週末', nx, iso(num(nx) + 1)],
  ].forEach(([t, a, b]) => {
    const x = el('button', 'chip', t + ' ');
    x.append(el('small', '', a === b ? md(a) : md(a) + '–' + md(b)));
    x.dataset.day = a;
    x.dataset.to = b;
    x.onclick = () => {
      cal.hidden = true;
      choose(a, b);
    };
    box.append(x);
  });
  pick.setAttribute('aria-controls', 'cal');
  pick.onclick = () => {
    if (cal.hidden) P.open();
    else cal.hidden = true;
    mark();
  };
  box.append(pick);
  draw();
}
