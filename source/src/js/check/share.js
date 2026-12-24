/* 複製清單分享給朋友：文字加上一條可以直接打開結果的網址 */
import { el } from '../dom.js';
import { label } from '../dates.js';
import { track } from '../store.js';

export function shareButton(l, go, day, to) {
  const one = day === to,
    s = el('button', 'btn hot', '複製清單分享給朋友');
  s.style.justifySelf = 'start';
  s.onclick = async () => {
    const q = '?date=' + day + (one ? '' : '&to=' + to) + '&events=' + l.map((e) => e.slug).join(','),
      url = window.PREVIEW ? '' : '\n' + location.origin + location.pathname + q,
      when = one ? label(day) : label(day) + '–' + label(to),
      t = when + ' 想去：\n' + go.map((e) => '・' + e.name + '（' + e.vshort + '）').join('\n') + url;
    try {
      await navigator.clipboard.writeText(t);
      s.textContent = '已複製，貼給朋友吧';
    } catch (e) {
      s.textContent = '這個瀏覽器不能自動複製';
    }
    track('check_share');
  };
  return s;
}
