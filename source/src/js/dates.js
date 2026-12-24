/* 日期小工具。全部以台北時間計算，日期一律寫成 2026-12-25 這種格式 */
export const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Taipei' }).format(new Date());
export const num = (s) => Date.UTC(+s.slice(0, 4), s.slice(5, 7) - 1, +s.slice(8, 10)) / 864e5;
export const iso = (n) => new Date(n * 864e5).toISOString().slice(0, 10);
export const dow = (s) => new Date(num(s) * 864e5).getUTCDay();
export const md = (s) => +s.slice(5, 7) + '/' + +s.slice(8, 10);
export const label = (s) => md(s) + '（' + '日一二三四五六'[dow(s)] + '）';

/* 這週末：週日當天就只算週日 */
export function weekend() {
  const w = dow(today);
  if (w === 0) return [today, today];
  const s = iso(num(today) + (6 - w));
  return [s, iso(num(s) + 1)];
}

/* 一段期間裡的每一天 */
export function span(a, b) {
  const r = [];
  for (let i = num(a); i <= num(b); i++) r.push(iso(i));
  return r;
}
