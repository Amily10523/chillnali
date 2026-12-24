/* 清單存在使用者自己的瀏覽器；不能存的時候先放記憶體 */
import { byId } from './events.js';

const mem = {};
export const load = (k, d) => {
  try {
    const v = localStorage.getItem('nali-' + k);
    return v ? JSON.parse(v) : (mem[k] ?? d);
  } catch (e) {
    return mem[k] ?? d;
  }
};
export const save = (k, v) => {
  mem[k] = v;
  try {
    localStorage.setItem('nali-' + k, JSON.stringify(v));
  } catch (e) {}
};

export const track = (name, data) => {
  if (window.gtag) gtag('event', name, data || {});
};
export const list = () => load('list', []).filter((s) => byId[s]);

export function toggle(slug) {
  const l = list(),
    on = l.includes(slug);
  save('list', on ? l.filter((x) => x !== slug) : [...l, slug]);
  if (!on) track('list_add', { event_slug: slug });
}
