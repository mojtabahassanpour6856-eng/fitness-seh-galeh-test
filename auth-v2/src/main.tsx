import {createRoot} from 'react-dom/client';
import App from './App.tsx';
import authCssUrl from './index.css?url';

// Embedded Auth V2 entry: stylesheet and media resolve relative to this bundle.
const HOST_ID = 'seh-auth-v2-host';
const BRIDGE_ID = 'seh-auth-v2-legacy-bridge';
type AuthHostWindow = Window & {__sehAuthRedesignConnected?: boolean; __sehAuthV2SkippedAfterSessionRestore?: boolean};

function createLegacyCoachBridge(authScreen: HTMLElement): void {
  if (document.getElementById(BRIDGE_ID)) return;
  const bridge = document.createElement('div');
  bridge.id = BRIDGE_ID;
  bridge.setAttribute('aria-hidden', 'true');
  bridge.style.cssText = [
    'position:fixed!important','left:-10000px!important','top:0!important',
    'width:1px!important','height:1px!important','overflow:hidden!important',
    'opacity:0!important','pointer-events:none!important','z-index:-1!important'
  ].join(';');
  bridge.innerHTML = `<div id="coachLoginBox" data-auth-role="coach">
    <input id="loginEmail" type="email" autocomplete="username" />
    <input id="loginPassword" type="password" autocomplete="current-password" />
    <button type="button">ورود مربی</button>
  </div><div id="authError" role="alert"></div>`;
  authScreen.appendChild(bridge);
}

function stylesheetUrl(): string {
  return new URL(authCssUrl, import.meta.url).href;
}

function mountIntoExistingAuthScreen(): boolean {
  const authScreen = document.getElementById('authScreen');
  if (!authScreen) return false;
  (window as AuthHostWindow).__sehAuthRedesignConnected = true;
  if (document.getElementById(HOST_ID)) return true;

  // Keep the legacy controls intact until the isolated stylesheet is ready.
  // The host page's first-paint guard prevents the old card from flashing.
  const host = document.createElement('div');
  host.id = HOST_ID;
  host.style.cssText = 'display:block;width:100%;min-height:100vh;position:relative;isolation:isolate;visibility:hidden;';
  // The legacy auth overlay is a flex container with 16px padding. Reset that
  // layout before inserting a full-viewport embedded app, otherwise the host
  // is centered as a flex item and can overflow/scale oddly on mobile browsers.
  authScreen.style.cssText += ';display:block!important;padding:0!important;align-items:initial!important;justify-content:initial!important;overflow-y:auto!important;overflow-x:hidden!important;';
  authScreen.appendChild(host);
  createLegacyCoachBridge(authScreen);

  const shadow = host.attachShadow({mode:'open'});
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = stylesheetUrl();
  shadow.appendChild(css);
  const mountPoint = document.createElement('div');
  mountPoint.id = 'root';
  mountPoint.style.cssText = 'display:block;width:100%;min-height:100vh;';
  shadow.appendChild(mountPoint);

  let settled = false;
  let retryStarted = false;
  let loadTimer: number | undefined;
  const clearLoadTimer = () => {
    if (loadTimer !== undefined) window.clearTimeout(loadTimer);
    loadTimer = undefined;
  };
  const showLoadError = () => {
    if (settled) return;
    settled = true;
    clearLoadTimer();
    // Never reveal the legacy login UI when Auth V2 assets fail. That creates
    // device-dependent authentication screens and can mislead trainees.
    authScreen.querySelectorAll('.auth-card,#authTabs,#coachLoginBox,#traineeLoginBox')
      .forEach(node => { if (!node.closest(`#${BRIDGE_ID}`)) node.remove(); });
    document.getElementById(BRIDGE_ID)?.remove();
    mountPoint.replaceChildren();
    const panel = document.createElement('div');
    panel.setAttribute('role', 'alert');
    panel.style.cssText = 'min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:24px;text-align:center;background:#09090b;color:#f4f4f5;font:14px Tahoma,Arial,sans-serif;direction:rtl;';
    const title = document.createElement('strong');
    title.textContent = 'بارگذاری صفحه ورود با مشکل روبه‌رو شد';
    title.style.cssText = 'font-size:17px;color:#f5d477';
    const detail = document.createElement('p');
    detail.textContent = 'رابط قدیمی به‌صورت خودکار جایگزین نمی‌شود. لطفاً اتصال اینترنت را بررسی و دوباره تلاش کنید.';
    detail.style.cssText = 'max-width:320px;line-height:2;color:#cbd5e1';
    const retryButton = document.createElement('button');
    retryButton.type = 'button';
    retryButton.textContent = 'تلاش دوباره';
    retryButton.style.cssText = 'border:0;border-radius:10px;padding:12px 24px;background:#d4af37;color:#17120a;font-weight:700;font:inherit;';
    retryButton.addEventListener('click', () => window.location.reload());
    panel.append(title, detail, retryButton);
    mountPoint.appendChild(panel);
    host.style.visibility = 'visible';
    authScreen.dataset.sehReady = 'error';
    document.getElementById('seh-auth-first-paint-guard')?.remove();
    document.getElementById('seh-startup-splash')?.remove();
    authScreen.style.visibility = 'visible';
  };
  const mountV2 = () => {
    if (settled) return;
    settled = true;
    clearLoadTimer();
    // Remove only visible legacy cards. The hidden bridge must retain its inputs,
    // button and authError node because legacy login handlers still resolve
    // these IDs through document.getElementById.
    authScreen.querySelectorAll('.auth-card,#authTabs,#coachLoginBox,#traineeLoginBox')
      .forEach(node => { if (!node.closest(`#${BRIDGE_ID}`)) node.remove(); });
    createRoot(mountPoint).render(<App />);
    host.style.visibility = 'visible';
    authScreen.dataset.sehReady = 'true';
    document.getElementById('seh-auth-first-paint-guard')?.remove();
    document.getElementById('seh-startup-splash')?.remove();
    authScreen.style.visibility = 'visible';
  };
  const retryStylesheet = () => {
    if (settled || retryStarted) {
      if (!settled) showLoadError();
      return;
    }
    retryStarted = true;
    clearLoadTimer();
    const retryCss = document.createElement('link');
    retryCss.rel = 'stylesheet';
    const retryUrl = stylesheetUrl();
    retryCss.href = retryUrl + (retryUrl.includes('?') ? '&' : '?') + 'seh-retry=' + Date.now();
    shadow.insertBefore(retryCss, mountPoint);
    retryCss.addEventListener('load', mountV2, {once:true});
    retryCss.addEventListener('error', showLoadError, {once:true});
    loadTimer = window.setTimeout(showLoadError, 12000);
    css.remove();
  };
  css.addEventListener('load', mountV2, {once:true});
  css.addEventListener('error', retryStylesheet, {once:true});
  // Give slower mobile connections one cache-busted retry before showing an
  // explicit error. Do not silently downgrade this device to the legacy UI.
  loadTimer = window.setTimeout(retryStylesheet, 12000);
  return true;
}
function mountStandalone(): void {
  const mountPoint = document.getElementById('root');
  if (!mountPoint || mountPoint.hasAttribute('data-seh-mounted')) return;
  mountPoint.setAttribute('data-seh-mounted','true');
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = stylesheetUrl();
  document.head.appendChild(css);
  createRoot(mountPoint).render(<App />);
}

function boot(): void {
  // A legacy session restore may finish just before this deferred module boots.
  // In that case the existing app is already authenticated: do not remount the
  // V2 login UI over the restored dashboard.
  const authScreen = document.getElementById('authScreen');
  if (authScreen && authScreen.style.display === 'none' && !document.body.classList.contains('locked')) {
    (window as AuthHostWindow).__sehAuthV2SkippedAfterSessionRestore = true;
    // The restored dashboard is now the intended first screen; release the
    // startup visibility guard instead of leaving the app hidden.
    document.getElementById('seh-auth-first-paint-guard')?.remove();
    return;
  }
  if (!mountIntoExistingAuthScreen()) mountStandalone();
}
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded',()=>window.setTimeout(boot,0),{once:true});
} else window.setTimeout(boot,0);
