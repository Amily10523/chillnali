/* 只給單檔預覽用：依網址的 # 換頁，正式網站是一頁一個檔案 */
{
  const view = document.getElementById('view');
  const swap = () => {
    const id = location.hash.slice(1) || 'home',
      t = document.getElementById('p-' + id) || document.getElementById('p-home');
    view.replaceChildren(t.content.cloneNode(true));
    document.body.classList.toggle('ev', id.startsWith('events-'));
    document.body.classList.toggle('ck', id === 'check');
    NALI.init(view);
    scrollTo(0, 0);
  };
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  addEventListener('hashchange', () =>
    document.startViewTransition && !calm ? document.startViewTransition(swap) : swap(),
  );
  swap();
}
