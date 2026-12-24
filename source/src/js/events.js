/* 活動資料（window.EV 由 data.js 提供）和活動狀態 */
import { num, today } from './dates.js';

export const EV = window.EV;
export const byId = Object.fromEntries(EV.map((e) => [e.slug, e]));
export const STATUS = {
  ended: '已結束',
  upcoming: '即將開始',
  ending: '快結束了',
  ongoing: '進行中',
  later: '未來活動',
};

export function status(e) {
  const t = num(today);
  if (e.end && num(e.end) < t) return 'ended';
  if (num(e.start) > t) return num(e.start) - t <= 14 ? 'upcoming' : 'later';
  return e.end && num(e.end) - t <= 7 ? 'ending' : 'ongoing';
}

export const onDay = (e, d) => e.start <= d && (!e.end || d <= e.end) && !e.closed.includes(d);
export const overlap = (e, a, b) => e.start <= b && (!e.end || e.end >= a);
