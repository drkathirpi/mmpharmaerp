/* update.js: version page. Updates come from the private store app on the VPS (Dr. Kathiravan's apps). */
let APPV = { build: 0, name: '' };
async function appInfo() {
  try { const A = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.App; if (A && A.getInfo) { const i = await A.getInfo(); APPV = { build: parseInt(i.build, 10) || 0, name: i.version || '' }; } } catch (e) { /* browser */ }
  return APPV;
}
on(/^\/about$/, async () => {
  await appInfo();
  view.innerHTML = `<div class="pad"><div class="mid">MM Pharma</div><div class="t2">Version ${esc(APPV.name || 'in browser')}</div><div class="t2">${esc(S.company || '')}</div></div><div class="pad t2">New versions arrive in your store app, Dr. Kathiravan’s apps. Open it to update.</div>`;
}, { title: 'About' });
