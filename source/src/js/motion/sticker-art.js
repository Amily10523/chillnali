/* 貼紙的形狀，依活動類型 */
export const SHAPE = {
  exhibition:
    '<path d="M8 24q0-8 8-8h104q8 0 8 8v24a20 20 0 000 40v24q0 8-8 8H16q-8 0-8-8V88a20 20 0 000-40z"/>',
  popup:
    '<path d="M44 42V30a24 24 0 0148 0v12" fill="none"/><path d="M16 40h104l8 78q1 10-9 10H17q-10 0-9-10z"/>',
  cafe: '<path d="M110 56h8a16 16 0 010 40h-10" fill="none"/><path d="M12 36h100v50q0 36-36 36H48q-36 0-36-36z"/>',
  convention:
    '<path d="M68 4l14 16 20-8 4 21 21 4-8 20 16 14-16 14 8 20-21 4-4 21-20-8-14 16-14-16-20 8-4-21-21-4 8-20L1 71l16-14-8-20 21-4 4-21 20 8z"/>',
};
export const SHORT = { exhibition: '展覽', popup: '快閃', cafe: '咖啡', convention: '展會' };
export const DISC = '<circle cx="68" cy="68" r="54"/>';
export const PLACE = '<path d="M68 134C44 108 16 88 16 56a52 52 0 01104 0c0 32-28 52-52 78z"/>';
