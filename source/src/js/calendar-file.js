/* 加到行事曆：產生 .ics 檔 */
import { iso, num, today } from './dates.js';
import { track } from './store.js';

export function downloadCalendar(e) {
  const c = (s) => s.replaceAll('-', ''),
    end = iso(num(e.end || e.start) + 1),
    esc = (s) => s.replace(/([,;\\])/g, '\\$1');
  const t = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//Chill Nali//TW',
    'BEGIN:VEVENT',
    'UID:' + e.slug + '@chillnali',
    'DTSTAMP:' + c(today) + 'T000000Z',
    'DTSTART;VALUE=DATE:' + c(e.start),
    'DTEND;VALUE=DATE:' + c(end),
    'SUMMARY:' + esc(e.name),
    'LOCATION:' + esc(e.vname + ' ' + e.spot),
    'END:VEVENT',
    'END:VCALENDAR',
  ].join('\r\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([t], { type: 'text/calendar' }));
  a.download = e.slug + '.ics';
  a.click();
  track('calendar_add', { event_slug: e.slug });
}
