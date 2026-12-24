/* 結果的每一塊畫面：總結、圖例、票券、同區排在一起 */
import { el } from '../dom.js';
import { md } from '../dates.js';

const READ = { ok: '沒問題：', todo: '還要確認：', info: '', no: '' };
const ORDER = { todo: 0, no: 0, ok: 1, info: 2 };

function eventLink(e, text) {
  const a = el('a', '', text);
  a.href = window.PREVIEW ? '#events-' + e.slug : '../events/' + e.slug + '/';
  return a;
}

export function emptyBox(onSample) {
  const x = el('div', 'empty', '清單還是空的。先去挑幾個想去的活動，或直接載入範例。'),
    b = el('button', 'btn hot', '載入範例清單');
  b.style.margin = '16px auto 0';
  b.style.display = 'flex';
  b.onclick = onSample;
  x.append(b);
  return x;
}

export function summary(res, day, to) {
  const c = (k) => res.filter((r) => r[1] === k).length,
    one = day === to,
    h = el('div', 'day' + (one ? '' : ' rng'));
  h.append(
    el('b', '', one ? md(day) : md(day) + '–' + md(to)),
    el('span', '', `${c('ok')} 個可以直接去・${c('warn')} 個要先處理・${c('no')} 個去不了`),
  );
  return h;
}

export function legend() {
  const p = el('p', 'legend');
  p.append(el('span', 'it ok', '沒問題'), el('span', 'it todo', '還要確認'), el('span', 'it info', '參考'));
  return p;
}

/* 一張結果票券。k 是 ok／warn／no，why 是原因清單 */
export function ticket(e, k, why, { one, booked, onBooked, onRemove }) {
  const verdict = {
    ok: '可以直接去',
    warn: '出發前要先處理',
    no: one ? '這天去不了' : '這幾天都去不了',
  }[k];
  const b = el('article', 'chk ' + k),
    hd = el('div', 'ch'),
    vr = el('div', 'vr'),
    h3 = el('h3'),
    ul = el('ul'),
    row = el('div', 'row');
  vr.append(el('span', 'verdict', verdict), el('i'));
  h3.append(eventLink(e, e.name));
  [...why]
    .sort((x, y) => ORDER[x[0]] - ORDER[y[0]])
    .forEach(([t, w]) => {
      const li = el('li', 'it ' + t);
      if (READ[t]) li.append(el('span', 'sr', READ[t]));
      li.append(w);
      ul.append(li);
    });
  if (k !== 'no' && e.rule !== 'free') {
    const on = booked.includes(e.slug),
      t = el(
        'button',
        on ? 'chip' : 'chip act',
        on ? '取消標記' : e.rule === 'ticket' ? '我買好票了' : '我確認好了',
      );
    t.onclick = () => onBooked(e, on);
    row.append(t);
  }
  const rm = el('button', 'chip', '移出清單');
  rm.onclick = () => onRemove(e);
  row.append(rm);
  hd.append(vr, h3, el('p', 'where', e.vname + ' ' + e.spot), row);
  b.append(hd, ul);
  return b;
}

/* 同一區的活動排在一起，少跑一點路 */
export function routes(go) {
  const by = {};
  go.forEach((e) => (by[e.district] ??= []).push(e));
  const x = el('section', 'routes'),
    w = el('div', 'areas');
  Object.entries(by)
    .sort((a, b) => b[1].length - a[1].length)
    .forEach(([d, l]) => {
      const a = el('div'),
        o = el('ul');
      l.sort((p, q) => (p.venue < q.venue ? -1 : 1)).forEach((e) => {
        const li = el('li'),
          bb = el('b');
        bb.append(eventLink(e, e.word));
        li.append(bb, el('span', '', e.vshort));
        o.append(li);
      });
      a.append(el('h3', '', d), o);
      w.append(a);
    });
  x.append(el('h2', '', '同區排在一起'), w, el('p', '', '交通時間請用地圖 App 查。'));
  return x;
}
