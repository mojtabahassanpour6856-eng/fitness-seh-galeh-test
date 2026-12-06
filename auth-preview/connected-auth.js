(function(){
'use strict';
function init(){
if(window.__sehAuthRedesignConnected)return true;
const root=document.getElementById('authScreen'),card=root&&root.querySelector('.auth-card');
const coach=document.getElementById('coachLoginBox'),trainee=document.getElementById('traineeLoginBox'),error=document.getElementById('authError'),tabs=document.getElementById('authTabs');
if(!root||!card||!coach||!trainee||!error)return false;
const st=document.createElement('style');st.id='seh-auth-redesign-connected-style';
st.textContent='html:has(#authScreen:not([style*="display: none"])){overflow:hidden!important}body.locked{overflow:hidden!important}#authScreen{position:fixed!important;inset:0!important;display:block!important;box-sizing:border-box!important;height:100vh!important;height:100dvh!important;max-height:100vh!important;max-height:100dvh!important;z-index:2147483000!important;overflow-x:hidden!important;overflow-y:auto!important;-webkit-overflow-scrolling:touch!important;overscroll-behavior-y:contain!important;touch-action:pan-y!important;background:radial-gradient(ellipse at 50% -15%,#1a2b3b 0,transparent 48%),#070b11!important;padding:0!important}#authScreen .auth-card{position:relative!important;flex:0 0 auto!important;width:min(100%,480px)!important;max-width:100%!important;min-height:100dvh!important;max-height:none!important;height:auto!important;overflow:visible!important;touch-action:pan-y!important;margin:0 auto!important;padding:clamp(16px,4vw,26px)!important;border:0!important;border-radius:0!important;background:transparent!important;box-shadow:none!important;display:flex!important;flex-direction:column!important}#authScreen .seh-top{display:flex;justify-content:space-between;align-items:center;color:#aeb9c5;font-size:11px;margin-bottom:25px}#authScreen .seh-tag{border:1px solid #66501b;color:#ffd46a;border-radius:30px;padding:6px 10px}#authScreen .seh-brand{text-align:center;margin:4px 0 28px}#authScreen .seh-mark{width:82px;height:82px;margin:0 auto 13px;border-radius:23px;display:grid;place-items:center;background:linear-gradient(145deg,#ffcf4d,#d99500);padding:7px;box-shadow:0 9px 30px #ffbd1626;overflow:hidden}#authScreen .seh-mark img{display:block;width:100%;height:100%;object-fit:contain;border-radius:17px}#authScreen .seh-choice{position:relative;overflow:hidden;min-height:116px;padding:14px 13px}#authScreen .seh-choice:after{content:"";position:absolute;width:120px;height:120px;left:-22px;bottom:-55px;border-radius:50%;background:radial-gradient(circle,#ffbd1622,transparent 68%);pointer-events:none}#authScreen .seh-art{width:88px;height:88px;flex:0 0 88px;display:grid;place-items:center;border-radius:16px;background:linear-gradient(145deg,#1d3041,#101a25);border:1px solid #34495a;overflow:hidden}#authScreen .seh-art svg{width:100%;height:100%;display:block}#authScreen .seh-art{width:112px;height:112px;flex-basis:112px;border-radius:17px;box-shadow:0 9px 22px #0005}#authScreen .seh-art svg{filter:drop-shadow(0 5px 5px #0005)}#authScreen .seh-art img{display:block;width:100%;height:100%;object-fit:cover;object-position:center;border-radius:16px;pointer-events:none}#authScreen[data-seh-view=register] #sehRegisterMount .seh-reg-block{display:block!important}#authScreen .seh-choice.primary .seh-art{background:linear-gradient(145deg,#3a3016,#18202a);border-color:#9c771f}#authScreen .seh-choice .seh-ico{display:none}#authScreen .seh-copy{position:relative;z-index:1}#authScreen .seh-arrow{position:relative;z-index:1}#authScreen .seh-brand h2{font-size:23px!important;margin:0!important;color:#f7f8fa}#authScreen .seh-brand p{margin:8px 0 0!important;color:#aeb9c5;font-size:12px;line-height:1.8;text-align:center}#authScreen .seh-view{display:none}#authScreen[data-seh-view=home] #sehAuthHome,#authScreen[data-seh-view=trainee] #sehAuthTrainee,#authScreen[data-seh-view=coach] #sehAuthCoach,#authScreen[data-seh-view=register] #sehAuthRegister,#authScreen[data-seh-view=recovery] #sehAuthRecovery{display:block}#authScreen .seh-welcome{margin-bottom:19px}#authScreen .seh-eyebrow{color:#ffbd16;font-size:11px;font-weight:bold}#authScreen .seh-welcome h3,#authScreen .seh-heading h3{font-size:21px;margin:8px 0 7px;color:#f7f8fa}#authScreen .seh-welcome p,#authScreen .seh-heading p{font-size:12px;line-height:1.9;color:#aeb9c5;margin:0}#authScreen .seh-choices{display:grid;gap:12px}#authScreen .seh-choice{display:flex;align-items:center;gap:14px;width:100%;padding:17px 15px;text-align:right;background:linear-gradient(115deg,#152332,#101923);border:1px solid #2c4052;border-radius:17px;color:#f7f8fa;cursor:pointer}#authScreen .seh-choice.primary{border-color:#b88614;background:linear-gradient(115deg,#252313,#141b22)}#authScreen .seh-ico{width:48px;height:48px;flex:0 0 48px;border-radius:14px;display:grid;place-items:center;background:#ffbd161a;color:#ffbd16;font-size:23px}#authScreen .seh-choice.primary .seh-ico{background:#ffbd16;color:#17120a}#authScreen .seh-copy{flex:1}#authScreen .seh-copy b{display:block;font-size:15px;margin-bottom:6px}#authScreen .seh-copy small{display:block;color:#aeb9c5;font-size:11px;line-height:1.8}#authScreen .seh-arrow{font-size:22px;color:#c6a24a}#authScreen .seh-register{margin-top:22px;text-align:center;padding:14px 10px;border:1px dashed #35485a;border-radius:14px;background:#0c141e}#authScreen .seh-register p{margin:0 0 5px;color:#aeb9c5;font-size:11px}#authScreen .seh-link{border:0;background:none;color:#d7b34d;padding:8px;font-size:12px;cursor:pointer}#authScreen .seh-back{border:1px solid #2b3e50;border-radius:11px;background:#142130;color:#dce3e9;padding:9px 13px;font-size:12px;margin-bottom:20px;cursor:pointer}#authScreen .seh-form{padding:18px;border:1px solid #29394a;border-radius:18px;background:linear-gradient(145deg,#111d29,#0c141e);box-shadow:0 14px 35px #0004}#authScreen .seh-form label{display:block;font-size:12px;font-weight:bold;margin:0 0 8px;color:#e5e9ed}#authScreen .seh-form input,#authScreen .seh-form select{width:100%;border:1px solid #34495d;border-radius:11px;background:#0a131d;color:white;padding:13px;outline:none;font-size:14px;margin:0 0 15px;min-height:45px}#authScreen .seh-form button:not(.seh-back){width:100%;min-height:46px;border:0;border-radius:12px;background:linear-gradient(100deg,#ffd04b,#ffb900);color:#17120a;font-weight:900;cursor:pointer}#authScreen #coachLoginBox,#authScreen #traineeLoginBox{display:block!important;margin:0!important;padding:0!important;border:0!important;background:transparent!important}#authScreen #authTabs{display:none!important}#authScreen #traineeLoginBox .seh-login-block,#authScreen #traineeLoginBox .seh-reg-block{padding:0!important;margin:0!important;border:0!important;background:transparent!important}#authScreen[data-seh-view=trainee] #traineeLoginBox .seh-reg-block,#authScreen[data-seh-view=register] #traineeLoginBox .seh-login-block{display:none!important}#authScreen[data-seh-view=trainee] #traineeLoginBox .seh-login-block,#authScreen[data-seh-view=register] #traineeLoginBox .seh-reg-block{display:block!important}#authScreen #sehRecoveryStudentPanel{display:none!important;margin-top:12px!important;padding:15px!important;border:1px solid #29394a!important;border-radius:15px!important;background:#101923!important}#authScreen[data-seh-view=recovery] #sehRecoveryStudentPanel{display:block!important}#authScreen #authError{margin-top:12px;white-space:pre-wrap;line-height:1.8}#authScreen .seh-foot{margin-top:auto;padding-top:26px;text-align:center;color:#718091;font-size:10px;line-height:2}';
document.head.appendChild(st);
st.textContent += '@media (max-height:760px){#authScreen .auth-card{min-height:0!important;height:100dvh!important;max-height:100dvh!important;overflow:hidden!important;padding:8px 16px!important}#authScreen .seh-top{margin-bottom:7px!important;font-size:9px!important}#authScreen .seh-brand{margin:0 0 8px!important}#authScreen .seh-mark{width:48px!important;height:48px!important;border-radius:14px!important;margin:0 auto 5px!important}#authScreen .seh-brand h2{font-size:18px!important}#authScreen .seh-brand p{font-size:10px!important;margin-top:3px!important}#authScreen .seh-welcome{margin-bottom:8px!important}#authScreen .seh-welcome h3{font-size:17px!important;margin:4px 0!important}#authScreen .seh-welcome p{font-size:10px!important;line-height:1.5!important}#authScreen .seh-choices{gap:7px!important}#authScreen .seh-choice{min-height:0!important;padding:7px 10px!important;gap:10px!important;border-radius:12px!important}#authScreen .seh-art{width:58px!important;height:58px!important;flex-basis:58px!important;border-radius:11px!important}#authScreen .seh-copy b{font-size:13px!important;margin-bottom:2px!important}#authScreen .seh-copy small{font-size:9px!important;line-height:1.4!important}#authScreen .seh-register{margin-top:8px!important;padding:5px 8px!important;border-radius:10px!important}#authScreen .seh-register p{font-size:9px!important;margin-bottom:0!important}#authScreen .seh-link{padding:4px!important;font-size:10px!important}#authScreen .seh-foot{padding-top:7px!important;font-size:8px!important;line-height:1.3!important}}@media (max-height:620px){#authScreen .seh-art{width:46px!important;height:46px!important;flex-basis:46px!important}#authScreen .seh-mark{width:40px!important;height:40px!important}#authScreen .seh-brand{margin-bottom:4px!important}#authScreen .seh-register{margin-top:5px!important}}#authScreen{display:block!important;position:fixed!important;inset:0!important;height:100vh!important;height:100dvh!important;max-height:100dvh!important;overflow-x:hidden!important;overflow-y:auto!important;-webkit-overflow-scrolling:touch!important;overscroll-behavior-y:contain!important;touch-action:pan-y!important}#authScreen .auth-card{display:flex!important;flex-direction:column!important;flex:0 0 auto!important;min-height:100dvh!important;height:auto!important;max-height:none!important;overflow:visible!important;touch-action:pan-y!important}';
st.textContent += '@media (max-height:760px){#authScreen .auth-card{min-height:100dvh!important;height:auto!important;max-height:none!important;overflow:visible!important;padding:10px 16px!important}#authScreen .seh-art{width:88px!important;height:88px!important;flex-basis:88px!important;border-radius:15px!important}#authScreen .seh-choice{min-height:96px!important;padding:10px 12px!important}}@media (max-height:620px){#authScreen .seh-art{width:76px!important;height:76px!important;flex-basis:76px!important}}';
const shell=document.createElement('div');
shell.innerHTML='<div class="seh-top"><span>FITNESS SEH GALEH</span><span class="seh-tag">ورود امن اعضا</span></div><div class="seh-brand"><div class="seh-mark"><img src="./icon.svg" alt="نشان فیتنس سه‌قلعه"></div><h2>باشگاه فیتنس سه‌قلعه</h2><p>مربی من | همراه شما در مسیر تناسب اندام</p></div>'+
'<section id="sehAuthHome" class="seh-view"><div class="seh-welcome"><span class="seh-eyebrow">به جمع فیتنس سه‌قلعه خوش آمدید</span><h3>برای ادامه، مسیر خود را انتخاب کنید</h3><p>ورود اعضای فعلی و درخواست عضویت جدید در مسیرهای جداگانه انجام می‌شود.</p></div><div class="seh-choices"><button type="button" class="seh-choice primary" onclick="window.sehAuthNavigate(\'trainee\')"><span class="seh-art seh-art-trainee" aria-hidden="true"><img src="./assets/auth/coach-entry.png" alt="تصویر شاگرد ورزشکار" loading="eager"></span><span class="seh-copy"><b>ورود شاگردان</b><small>برای اعضایی که قبلاً ثبت‌نام کرده‌اند</small></span><span class="seh-arrow">‹</span></button><button type="button" class="seh-choice" onclick="window.sehAuthNavigate(\'coach\')"><span class="seh-art seh-art-coach" aria-hidden="true"><img src="./assets/auth/trainee-entry.png" alt="تصویر مربی عینکی" loading="eager"></span><span class="seh-copy"><b>ورود مربیان</b><small>ورود به پنل مدیریت و برنامه‌ریزی</small></span><span class="seh-arrow">‹</span></button></div><div class="seh-register"><p>هنوز عضو باشگاه نیستید؟</p><button class="seh-link" type="button" onclick="window.sehAuthNavigate(\'register\')">درخواست عضویت شاگرد جدید ←</button></div></section>'+
'<section id="sehAuthTrainee" class="seh-view"><button class="seh-back" type="button" onclick="window.sehAuthNavigate(\'home\')">→ بازگشت</button><div class="seh-heading"><span class="seh-eyebrow">حساب اعضای فعلی</span><h3>ورود به حساب شاگرد</h3><p>شماره موبایل ثبت‌شده و رمز شخصی خود را وارد کنید.</p></div><div class="seh-form" id="sehTraineeMount"></div><div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-top:12px"><button class="seh-link" type="button" onclick="window.sehAuthNavigate(\'recovery\')">رمز عبور را فراموش کرده‌ام</button><button class="seh-link" type="button" onclick="window.sehAuthNavigate(\'register\')">عضویت جدید</button></div></section>'+
'<section id="sehAuthCoach" class="seh-view"><button class="seh-back" type="button" onclick="window.sehAuthNavigate(\'home\')">→ بازگشت</button><div class="seh-heading"><span class="seh-eyebrow">دسترسی مدیریت</span><h3>ورود مربیان</h3><p>برای ورود به پنل مربی، ایمیل و رمز عبور خود را وارد کنید.</p></div><div class="seh-form" id="sehCoachMount"></div></section>'+
'<section id="sehAuthRegister" class="seh-view"><button class="seh-back" type="button" onclick="window.sehAuthNavigate(\'home\')">→ بازگشت</button><div class="seh-heading"><span class="seh-eyebrow">شروع مسیر ورزشی</span><h3>درخواست عضویت جدید</h3><p>اطلاعات اولیه را وارد کنید تا درخواست برای بررسی مربی ارسال شود.</p></div><div class="seh-form" id="sehRegisterMount"></div></section>'+
'<section id="sehAuthRecovery" class="seh-view"><button class="seh-back" type="button" onclick="window.sehAuthNavigate(\'trainee\')">→ بازگشت به ورود شاگرد</button><div class="seh-heading"><span class="seh-eyebrow">بازیابی دسترسی</span><h3>بازیابی رمز عبور</h3><p>درخواست بازیابی با تأیید مربی انجام می‌شود.</p></div><div id="sehRecoveryMount"></div></section><div class="seh-foot">FITNESS SEH GALEH<br>همراه شما در مسیر تناسب اندام</div>';
card.replaceChildren(shell,coach,trainee,error);
if(tabs)tabs.remove();
coach.classList.remove('hide');trainee.classList.remove('hide');
const blocks=[...trainee.querySelectorAll('.trainee-auth-block')];
for(const b of blocks){const h=b.querySelector('h3')?.textContent||'';if(h.includes('ورود شاگرد'))b.classList.add('seh-login-block');if(h.includes('درخواست ثبت‌نام'))b.classList.add('seh-reg-block');}
document.getElementById('sehTraineeMount').appendChild(trainee);
document.getElementById('sehCoachMount').appendChild(coach);
const registration=trainee.querySelector('.seh-reg-block');if(registration){document.getElementById('sehRegisterMount').appendChild(registration);registration.style.display='block';}
function moveRecovery(){const p=document.getElementById('sehRecoveryStudentPanel'),m=document.getElementById('sehRecoveryMount');if(p&&m&&p.parentElement!==m)m.appendChild(p);}
window.sehAuthNavigate=function(v){root.dataset.sehView=v;if(v==='recovery'&&!document.getElementById('sehRecoveryStudentPanel')){root.dataset.sehView='trainee';error.textContent='بخش بازیابی رمز هنوز بارگذاری نشده است؛ چند لحظه بعد دوباره تلاش کنید.';error.style.display='block';}else{error.style.display='none';}moveRecovery();};
root.dataset.sehView='home';root.dataset.sehReady='true';const firstPaintGuard=document.getElementById('seh-auth-first-paint-guard');if(!window.__sehAuthV2Pending){if(firstPaintGuard)firstPaintGuard.remove();root.style.visibility='visible';}window.__sehAuthRedesignConnected=true;
new MutationObserver(moveRecovery).observe(trainee,{childList:true,subtree:true});
document.addEventListener('DOMContentLoaded',moveRecovery,{once:true});setTimeout(moveRecovery,900);

/* TEST MIRROR ONLY: single delegated coach-login owner with visible diagnostics.
   This handler is attached to document because the auth redesign moves the original
   coachLoginBox into a new shell; delegation survives later DOM reparenting. */
(function installCoachLoginClickBridge(){
  if(window.__sehCoachLoginClickBridge && window.__sehCoachLoginClickBridge.version===2) return;
  const state=window.__sehCoachLoginClickBridge={version:2,installedAt:new Date().toISOString(),calls:0,lastError:null,lastState:'installed'};
  function notice(message,kind){
    let node=document.getElementById('sehCoachLoginRuntimeNotice');
    if(!node){
      node=document.createElement('div');node.id='sehCoachLoginRuntimeNotice';
      node.setAttribute('role','status');node.setAttribute('aria-live','polite');
      node.style.cssText='position:fixed;left:12px;right:12px;top:12px;z-index:2147483647;display:block;padding:13px 15px;border-radius:12px;font: bold 13px/1.9 Tahoma,Arial,sans-serif;direction:rtl;text-align:right;box-shadow:0 8px 28px #0008;max-width:560px;margin:0 auto;';
      document.body.appendChild(node);
    }
    node.textContent=String(message||'خطای نامشخص');
    node.style.background=kind==='error'?'#4a1717':'#162b3b';
    node.style.color=kind==='error'?'#fff':'#ffe08a';
    node.style.border='1px solid '+(kind==='error'?'#d65b5b':'#b88b25');
    node.style.display='block';
    return node;
  }
  function successVisible(){
    const screen=document.getElementById('authScreen');
    const bar=document.getElementById('authUserBar');
    const label=document.getElementById('authUserText');
    return !!(screen && screen.style.display==='none' && bar &&
      getComputedStyle(bar).display!=='none' && /مربی/.test(label&&label.textContent||''));
  }
  async function invoke(event){
    const raw=event.target;
    const target=raw&&raw.nodeType===1?raw:raw&&raw.parentElement;
    const button=target&&target.closest?target.closest('#coachLoginBox button, #coachLoginBox input[type="submit"]'):null;
    const isCoachSubmit=event.type==='submit' && target && target.closest && target.closest('#coachLoginBox');
    if(!button&&!isCoachSubmit)return;
    if(event.type==='click' && button && button.disabled)return;
    event.preventDefault();
    event.stopPropagation();
    if(event.stopImmediatePropagation)event.stopImmediatePropagation();
    if(window.__sehCoachLoginBridgeBusy)return;
    window.__sehCoachLoginBridgeBusy=true;
    state.calls++;state.lastCallAt=new Date().toISOString();state.lastState='started';
    const box=button&&button.closest?button.closest('#coachLoginBox'):document.getElementById('coachLoginBox');
    const activeEmail=box&&box.querySelector('input[type="email"],input[autocomplete="username"]');
    const activePassword=box&&box.querySelector('input[type="password"],input[autocomplete="current-password"]');
    const emailValue=String(activeEmail&&activeEmail.value||'').trim();
    const passwordValue=String(activePassword&&activePassword.value||'');
    if(!emailValue || emailValue.indexOf('@')<1 || emailValue.lastIndexOf('.')<emailValue.indexOf('@')+2 || !passwordValue){
      state.lastState='invalid-fields';
      throw new Error('فیلدهای ورود مربی از کادر فعال خوانده نشدند. ایمیل: '+(emailValue||'خالی')+'؛ رمز: '+(passwordValue?'وارد شده':'خالی')+'.');
    }
    // loginApp historically reads document.getElementById(), while the page has
    // duplicate legacy login forms. Mirror the active visible values into the
    // canonical first IDs that loginApp reads.
    const canonicalEmail=document.getElementById('loginEmail');
    const canonicalPassword=document.getElementById('loginPassword');
    if(canonicalEmail)canonicalEmail.value=emailValue;
    if(canonicalPassword)canonicalPassword.value=passwordValue;
    state.lastFields={emailFound:!!activeEmail,passwordFound:!!activePassword,emailValid:true,passwordPresent:true,boxId:box&&box.id};
    const submit=button|| (box&&box.querySelector('button'));
    const oldText=submit&&(submit.innerText||submit.textContent);
    if(submit){submit.disabled=true;submit.textContent='⏳ در حال ورود…';}
    notice('دکمه ورود دریافت شد؛ در حال بررسی حساب مربی…','info');
    try{
      const run=window.loginApp;
      if(typeof run!=='function')throw new Error('تابع ورود مربی در صفحه بارگذاری نشده است (loginApp).');
      const result=await run();
      await new Promise(resolve=>setTimeout(resolve,250));
      if(result===false)throw new Error('تابع ورود، عملیات را کامل نکرد. لطفاً پیام داخل فرم را بررسی کنید.');
      if(!successVisible()){
        const inner=document.getElementById('authError');
        const detail=inner&&inner.textContent.trim();
        throw new Error(detail||'درخواست ورود اجرا شد اما پنل مربی فعال نشد. برای جلوگیری از نمایش صفحه خالی، وضعیت ورود متوقف شد.');
      }
      state.lastState='success';
      const n=document.getElementById('sehCoachLoginRuntimeNotice');if(n)n.remove();
    }catch(error){
      const message=String(error&&error.message||error||'خطای نامشخص');
      state.lastError=message;state.lastState='error';
      console.error('[coach-login-bridge-v2]',error);
      notice('ورود مربی کامل نشد: '+message,'error');
    }finally{
      if(submit){submit.disabled=false;submit.textContent=oldText||'🔐 ورود مربی';}
      window.__sehCoachLoginBridgeBusy=false;
    }
  }
  document.addEventListener('click',invoke,true);
  document.addEventListener('submit',invoke,true);
  console.info('[coach-login-bridge-v2] delegated document capture installed');
})();
return true;
}
let observer=null;
function boot(){
 if(window.__sehAuthRedesignConnected){if(observer)observer.disconnect();return;}
 if(init()){if(observer)observer.disconnect();return;}
 if(!observer&&document.documentElement){
  observer=new MutationObserver(function(){
   if(init()||window.__sehAuthRedesignConnected){observer.disconnect();observer=null;}
  });
  observer.observe(document.documentElement,{childList:true,subtree:true});
 }
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});
else boot();
})();