/* 滑鼠互動共用的部分。純裝飾：文字都在 HTML 裡，手機和「減少動態」時不啟用。
   畫面上沒有東西在動時，迴圈會自己停下來，不佔用電腦效能 */
export const CALM = matchMedia('(prefers-reduced-motion:reduce)').matches;
export const MOUSE = matchMedia('(hover:hover) and (pointer:fine)').matches;
export const mix = (a, b, k) => a + (b - a) * k;
export const mouse = { x: 0, y: 0, v: 0, t: 0, on: false };

const jobs = new Set();
let running = false;
let last = 0;

function tick(now) {
  const dt = Math.min(50, Math.max(0, now - last));
  last = now;
  if (now - mouse.t > 40) mouse.v *= 0.86;
  let busy = false;
  jobs.forEach((job) => {
    const r = job(dt);
    if (r === null) jobs.delete(job);
    else if (r) busy = true;
  });
  running = busy;
  if (busy) requestAnimationFrame(tick);
}

export function wake() {
  if (running || !jobs.size) return;
  running = true;
  last = performance.now();
  requestAnimationFrame(tick);
}

/* job 回傳 true 還在動、false 先休息、null 不用再跑 */
export function onFrame(job) {
  jobs.add(job);
  wake();
}
