/* 判斷某天（或某段期間）能不能去。每一項都標狀態：ok 沒問題、todo 還要確認、info 參考 */
import { label, md, num, span, today } from '../dates.js';
import { onDay } from '../events.js';

function judge(e, d, booked) {
  const r = [],
    add = (k, t) => r.push([k, t]);
  let lv = 'ok';
  const todo = (t) => {
    lv = 'warn';
    add('todo', t);
  };
  if (d < e.start) return ['no', [['no', '還沒開始，' + md(e.start) + ' 才開始']]];
  if (e.end && d > e.end) return ['no', [['no', '已經在 ' + md(e.end) + ' 結束']]];
  if (e.closed.includes(d)) return ['no', [['no', '這天休館']]];
  if (e.rule === 'free') add('ok', e.entry.replace(/；來源沒有提到需要預約$/, '，目前查到不用預約'));
  else if (booked.includes(e.slug)) add('ok', e.rule === 'ticket' ? '票買好了' : '入場方式確認好了');
  else todo(e.entry === '需購票入場' ? '要先買票' : e.entry);
  if (/\d|^依/.test(e.hours)) add('ok', '時間 ' + e.hours);
  else todo('開放時間還沒查到，出發前先確認');
  if (!e.end) todo('結束日還沒公布，出發前先確認');
  if (e.note) todo(e.note);
  if (e.age) todo(e.age);
  if (num(today) - num(e.checked) > 14) todo('資料超過 14 天沒更新，請再看官方公告');
  if (e.end && num(e.end) - num(d) <= 7) add('info', md(e.end) + ' 就結束，要去請把握');
  if (e.rule === 'ticket') add('info', '票價 ' + e.price);
  if (e.bonus) add('info', '贈品 ' + e.bonus);
  return [lv, r];
}

/* 一段期間：只要其中一天能去就算能去，並列出是哪幾天 */
export function judgeRange(e, a, b, booked) {
  if (a === b) return judge(e, a, booked);
  const all = span(a, b),
    ok = all.filter((d) => onDay(e, d)),
    [lv, r] = judge(e, ok[0] || a, booked);
  if (!ok.length) return [lv, r];
  const g = [];
  ok.forEach((d) => {
    const l = g[g.length - 1];
    if (l && num(d) - num(l[1]) === 1) l[1] = d;
    else g.push([d, d]);
  });
  r.unshift([
    'ok',
    ok.length === all.length
      ? '這幾天都能去'
      : '能去的日子 ' + g.map(([x, y]) => (x === y ? label(x) : md(x) + '–' + md(y))).join('、'),
  ]);
  return [lv, r];
}
