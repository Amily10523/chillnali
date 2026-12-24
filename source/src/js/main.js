/* 入口：每一頁都從這裡開始 */
import { $ } from './dom.js';
import { paint, setupPage } from './page.js';
import { resetDrawer, setupDrawer } from './drawer.js';
import { setupUp } from './up.js';
import { setupBoard } from './home/board.js';
import { setupFilters } from './home/filters.js';
import { setupCheck } from './check/index.js';
import { setupCursor } from './motion/cursor.js';
import { setupMarquee } from './motion/marquee.js';
import { setupPin } from './motion/pin.js';
import { setupStickers } from './motion/stickers.js';

function init(root) {
  setupPage(root);
  resetDrawer();
  if ($('#filters', root)) {
    setupBoard(root);
    setupFilters(root);
  }
  if ($('#check', root)) setupCheck(root);
  paint(root);
  setupPin(root);
  setupMarquee(root);
  setupStickers(root);
}

setupCursor();
setupDrawer();
setupUp();
window.NALI = { init };
if (!window.PREVIEW) init(document);
