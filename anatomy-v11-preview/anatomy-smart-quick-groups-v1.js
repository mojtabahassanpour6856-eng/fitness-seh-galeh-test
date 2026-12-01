(()=> {
'use strict';

/*
 * V11 quick muscle cards.
 * Uses the exact geometry already rendered by the V11 DATA object.
 * No second anatomy model and no guessed geometry are introduced.
 */
const groups=[
 {cat:'سینه',items:[
  ['chest_upper','بالاسینه','سینه‌ای بزرگ · بخش ترقوه‌ای',['CHEST_CLAVICULAR'],'independent'],
  ['chest_mid','سینه میانی','سینه‌ای بزرگ · بخش جناغی میانی',['CHEST_STERNOCOSTAL_MID'],'independent'],
  ['chest_lower','زیرسینه','سینه‌ای بزرگ · بخش جناغی پایینی',['CHEST_STERNOCOSTAL_LOWER'],'independent']
 ]},
 {cat:'سرشانه',items:[
  ['front_delt','دلتوئید قدامی','سرشانه جلویی',['SHOULDERS_FRONT'],'independent'],
  ['side_delt','دلتوئید میانی','سرشانه کناری',['SHOULDERS_SIDE'],'independent'],
  ['rear_delt','دلتوئید خلفی','سرشانه پشتی',['SHOULDERS_REAR'],'independent']
 ]},
 {cat:'بازو و ساعد',items:[
  ['biceps_long','دوسر بازویی · سر بلند','جلو بازو · تأکید سر بلند',['BICEPS'],'emphasis'],
  ['biceps_short','دوسر بازویی · سر کوتاه','جلو بازو · تأکید سر کوتاه',['BICEPS'],'emphasis'],
  ['brachialis','براکیالیس','عضله زیر دوسر بازویی',[],'missing'],
  ['triceps_long','سه‌سر بازویی · سر بلند','پشت بازو · سر بلند',['TRICEPS'],'emphasis'],
  ['triceps_lateral','سه‌سر بازویی · سر خارجی','پشت بازو · سر خارجی',['TRICEPS'],'emphasis'],
  ['forearm_flex','خم‌کننده‌های ساعد','ساعد · بخش خم‌کننده',['FOREARMS'],'emphasis'],
  ['forearm_ext','بازکننده‌های ساعد','ساعد · بخش بازکننده',['FOREARMS'],'emphasis']
 ]},
 {cat:'شکم و پهلو',items:[
  ['rectus_flex','راست شکمی','عضله شش‌تکه شکم',['CORE'],'independent'],
  ['obliques','مایل شکمی','پهلو',['OBLIQUES'],'independent']
 ]},
 {cat:'ران و ساق',items:[
  ['quads','چهارسر ران','جلوی ران',['QUADS'],'independent'],
  ['adductors','نزدیک‌کننده‌های ران','داخل ران',['ADDUCTORS'],'independent'],
  ['abductors','دورکننده‌های ران','خارج ران',['ABDUCTORS'],'independent'],
  ['hamstrings','همسترینگ','پشت ران',['HAMSTRINGS'],'independent'],
  ['gastrocnemius','دوقلو (Gastrocnemius)','عضله سطحی و برجسته ساق · شامل سر داخلی و خارجی',['CALVES'],'emphasis'],
  ['soleus','نعلی (Soleus)','عضله عمقی زیر دوقلو',['CALVES'],'emphasis']
 ]},
 {cat:'پشت و کول',items:[
  ['traps','ذوزنقه‌ای','کول',['TRAPEZIUS'],'independent'],
  ['lats','پشتی بزرگ','زیربغل',['LATS'],'independent'],
  ['mid_back','لوزی‌ها و پشت میانی','میانه پشت',['RHOMBOIDS','TRAPEZIUS'],'region'],
  ['lower_back','راست‌کننده‌های ستون مهره','فیله کمر',['BACK_LOWER'],'independent']
 ]},
 {cat:'باسن',items:[
  ['glute_max','سرینی بزرگ','باسن بزرگ',['GLUTES'],'emphasis'],
  ['glute_med','سرینی میانی','باسن کناری',['GLUTES'],'emphasis']
 ]}
];
const all=groups.flatMap(g=>g.items.map(x=>({id:x[0],label:x[1],common:x[2],maps:x[3],kind:x[4],cat:g.cat})));
const host=document.querySelector('main.wrap .layout');
if(!host || typeof selectedMap!=='function' || typeof draw!=='function' || typeof keyFor!=='function' || typeof DATA==='undefined') return;

const box=document.createElement('section');
box.className='quick-groups';
box.innerHTML=
 '<div class="quick-head"><h2>انتخاب سریع عضلات</h2><span class="badge">۲۷ کارت هدف عضلانی</span></div>'+
 '<p class="quick-sub">از کارت یا مستقیماً از روی بدن عضله را انتخاب کن. کارت‌هایی که هنوز هندسه مستقل ندارند، با برچسب مشخص شده‌اند.</p>'+
 '<div class="quick-role" aria-label="نقش عضله"><button type="button" data-qrole="primary" class="active" aria-pressed="true">عضله اصلی</button><button type="button" data-qrole="secondary" aria-pressed="false">عضله کمکی</button></div>'+
 '<input class="quick-search" type="search" placeholder="جست‌وجوی نام علمی یا رایج عضله…" aria-label="جست‌وجوی عضله">'+
 '<nav class="quick-cats" aria-label="دسته‌بندی عضلات"></nav>'+
 '<div class="arms-audit" hidden style="margin:10px 0;padding:12px;border:1px solid #c8c1df;border-radius:14px;background:linear-gradient(135deg,#f5f1ff,#eef5ff);color:#332e49;font-size:12px;line-height:1.9"><strong style="display:block;font-size:14px;margin-bottom:4px">ممیزی هندسه بازو و ساعد در V11</strong><div><b>دوسر بازویی (BICEPS):</b> دو مسیر چپ/راست فقط در نمای جلوی مرد و زن موجود است؛ در نماهای پشت هندسه‌ای برای این گروه ثبت نشده است.</div><div><b>سه‌سر بازویی (TRICEPS):</b> دو مسیر چپ/راست در هر چهار نما موجود است؛ در هر نما یک جفت نام‌گذاری‌شده ثبت شده است.</div><div><b>گروه ساعد (FOREARMS):</b> دو مسیر چپ/راست در هر چهار نما موجود است؛ یک جفت در هر نما.</div><div><b>براکیالیس (Brachialis):</b> در کاتالوگ V11 گروه هندسی مستقلی برای آن وجود ندارد؛ کارت فعلی صرفاً مورد نیاز برای تکمیل را نشان می‌دهد و انتخاب هندسی انجام نمی‌دهد.</div><div><b>سرهای دوسر و سه‌سر، خم‌کننده و بازکننده ساعد:</b> کارت‌های این بخش فعلاً تأکید تمرینی روی گروه مادر هستند؛ هندسه مستقل برای سر بلند/کوتاه دوسر، سر بلند/خارجی سه‌سر یا کمپارتمان‌های ساعد در کاتالوگ فعلی ثبت نشده است.</div><div style="margin-top:5px;color:#625d79">تمام هندسه‌های موجود در کاتالوگ «بازبینی‌نشده» هستند و جفت‌سازی خودکار در خود کاتالوگ فعال نیست. این ممیزی فقط موجودی و شناسه مسیرها را گزارش می‌کند؛ مرزهای علمی نیازمند بازبینی دیداری‌اند. هیچ هندسه تازه‌ای اضافه نشده است.</div></div>'+'<div class="shoulder-audit" hidden style="margin:10px 0;padding:12px;border:1px solid #c8b8e8;border-radius:14px;background:linear-gradient(135deg,#f5f0ff,#edf5ff);color:#302747;font-size:12px;line-height:1.9"><strong style="display:block;font-size:14px;margin-bottom:4px">تفکیک سه سر دلتوئید در V11</strong><div>قدامی: هندسه مستقل در نمای جلو · میانی: هندسه مستقل در هر چهار نما · خلفی: هندسه مستقل در نمای پشت.</div><div style="margin-top:5px;color:#665b7d">این‌ها گروه‌های هندسی جداگانه موجود در فایل فعلی‌اند؛ تأیید نهایی مرزهای آناتومیک نیازمند بازبینی دیداری و علمی است. هیچ هندسه تازه یا فرضی اضافه نشده.</div></div>'+
 '<div class="core-audit" hidden style="margin:10px 0;padding:12px;border:1px solid #b8cbe8;border-radius:14px;background:linear-gradient(135deg,#eff5ff,#f4f0ff);color:#26334b;font-size:12px;line-height:1.9"><strong style="display:block;font-size:14px;margin-bottom:4px">بررسی شکم و میان‌تنه در V11</strong><div><b>راست شکمی (Rectus abdominis):</b> گروه هندسی CORE در نمای جلوی مرد و زن موجود است.</div><div><b>مایل شکمی (Obliques):</b> گروه هندسی مستقل در هر چهار نما موجود است.</div><div><b>عرضی شکم (Transversus abdominis):</b> در کاتالوگ فعلی هندسه مستقل و تأییدشده‌ای برای انتخاب ندارد؛ فعلاً به‌صورت کارت یا عضله مستقل نمایش داده نمی‌شود.</div><div style="margin-top:5px;color:#5c6680">این گزارش فقط موجودی هندسه‌های فعلی V11 را توصیف می‌کند؛ مرزهای آناتومیک همچنان نیازمند بازبینی علمی هستند. هیچ هندسه تازه یا فرضی اضافه نشده.</div></div>'+
 '<div class="lowerbody-audit" hidden style="margin:10px 0;padding:12px;border:1px solid #b9d4c5;border-radius:14px;background:linear-gradient(135deg,#effaf3,#f1f6ff);color:#263d31;font-size:12px;line-height:1.9"><strong style="display:block;font-size:14px;margin-bottom:4px">ممیزی هندسه ران و ساق در V11</strong><div><b>نزدیک‌کننده‌ها (ADDUCTORS):</b> دو مسیر چپ/راست در هر چهار نما؛ جفت مسیرها در کاتالوگ قابل تشخیص‌اند.</div><div><b>دورکننده‌ها (ABDUCTORS):</b> دو مسیر چپ/راست در هر چهار نما؛ جفت مسیرها در کاتالوگ قابل تشخیص‌اند.</div><div><b>گروه ساق (CALVES):</b> دو مسیر چپ/راست در هر چهار نما موجود است؛ اما کاتالوگ هندسه‌های مستقل جداگانه برای دوقلو (Gastrocnemius) و نعلی (Soleus) ندارد. هر دو کارت هدف تمرینی به همان هندسه مادر CALVES متصل‌اند و فعلاً تفکیک بصری/انتخاب هندسی مستقل انجام نمی‌شود.</div><div><b>همسترینگ (HAMSTRINGS):</b> دو مسیر چپ/راست فقط در نماهای پشت مرد و زن.</div><div><b>چهارسر ران (QUADS):</b> در نمای جلوی هر دو بدن موجود است؛ اما کاتالوگ چهار مسیر برای هر نما ثبت کرده: در مرد دو مسیر شناسه‌گذاری‌نشده و در زن دو جفت شناسه تکراری دیده می‌شود. بنابراین وجود گروه تأیید می‌شود، ولی پاکیزگی مسیرها و مرزبندی آن برای انتخاب دقیق هنوز نیازمند بازبینی دیداری است.</div><div style="margin-top:5px;color:#587064">این‌ها شمارش مسیرهای کاتالوگ هستند، نه تأیید علمی مرز عضلات. هیچ مسیر یا هندسه تازه‌ای ساخته نشده است.</div></div>'+
 '<div class="back-audit" hidden style="margin:10px 0;padding:12px;border:1px solid #c5c9df;border-radius:14px;background:linear-gradient(135deg,#f1f3ff,#f4f0ff);color:#30334b;font-size:12px;line-height:1.9"><strong style="display:block;font-size:14px;margin-bottom:4px">ممیزی هندسه پشت و کول در V11</strong><div><b>ذوزنقه‌ای / کول (TRAPEZIUS):</b> در هر چهار نما موجود است؛ جلو مرد و زن هرکدام ۲ مسیر چپ/راست دارند، اما پشت مرد و زن هرکدام ۴ مسیر (۲ چپ و ۲ راست) ثبت شده است. به‌دلیل چندمسیره بودن نمای پشت، جفت‌سازی یکتای چپ/راست تأیید نشده و کاتالوگ pairing را مسدود کرده است.</div><div><b>پشتی بزرگ / زیربغل (LATS):</b> دو مسیر چپ/راست فقط در نمای پشت مرد و زن؛ هر نما یک جفت نام‌گذاری‌شده دارد.</div><div><b>لوزی‌ها (RHOMBOIDS):</b> دو مسیر چپ/راست فقط در نمای پشت مرد و زن؛ یک جفت در هر نما.</div><div><b>فیله کمر / پشت پایین (BACK_LOWER):</b> دو مسیر چپ/راست فقط در نمای پشت مرد و زن؛ یک جفت در هر نما.</div><div><b>پشت میانی:</b> کارت فعلی ناحیه ترکیبی لوزی‌ها و ذوزنقه‌ای است، نه هندسه مستقل یک عضله واحد. تقسیم کول به سه بخش یا زیربغل به بخش‌های جداگانه در این مرحله انجام نشده است.</div><div style="margin-top:5px;color:#626681">تمام گروه‌ها در کاتالوگ «موجود اما بازبینی‌نشده» هستند؛ جفت‌سازی خودکار در کاتالوگ فعال نیست و تأیید مرزهای علمی به بازبینی دیداری نیاز دارد. هیچ هندسه تازه‌ای اضافه نشده است.</div></div>'+'<div class="glute-audit" hidden style="margin:10px 0;padding:12px;border:1px solid #c9c0e5;border-radius:14px;background:linear-gradient(135deg,#f6f1ff,#eef4ff);color:#342d49;font-size:12px;line-height:1.9"><strong style="display:block;font-size:14px;margin-bottom:4px">ممیزی باسن در V11</strong><div><b>گروه سرینی (GLUTES):</b> دو مسیر چپ/راست فقط در نمای پشت مرد و زن موجود است.</div><div><b>سرینی بزرگ و سرینی میانی:</b> در کاتالوگ فعلی دو هندسه مستقل جداگانه برای این دو عضله وجود ندارد. هر دو کارت فعلی صرفاً تأکید تمرینی روی همان گروه مادر GLUTES هستند؛ انتخاب آن‌ها نباید به‌عنوان تفکیک واقعی سرینی بزرگ/میانی تلقی شود.</div><div style="margin-top:5px;color:#665b7d">هیچ مرز فرضی برای سرینی بزرگ یا میانی اضافه نشده است؛ تفکیک دقیق‌تر به منبع هندسی مستقل و بازبینی علمی نیاز دارد.</div></div>'+
 '<div class="quick-grid"></div>'+
 '<div class="quick-status" role="status" aria-live="polite">یک کارت را انتخاب کن تا عضله متناظر در همین نمای بدن مشخص شود.</div>';
host.appendChild(box);


const exercise=document.createElement('section');
exercise.className='exercise-panel';
exercise.innerHTML='<h2>بانک حرکات</h2><p class="exercise-intro">حرکات مرتبط با عضله انتخاب‌شده در این بخش نمایش داده می‌شوند.</p><div class="exercise-tools"><button class="exercise-filter" type="button" disabled>همه تجهیزات</button><button class="exercise-filter" type="button" disabled>دمبل</button><button class="exercise-filter" type="button" disabled>هالتر</button><button class="exercise-filter" type="button" disabled>دستگاه</button></div><div class="exercise-empty"><strong>آماده اتصال به بانک حرکات</strong>در مرحله بعد، حرکات واقعی موجود در بانک اپلیکیشن را همراه تصویر کوچک، عضله اصلی و عضلات کمکی اینجا نمایش می‌دهیم. فعلاً حرکت ساختگی یا نمونه غیرواقعی نشان داده نمی‌شود.</div><div class="exercise-foot">چیدمان فعلی: کارت‌های عضلات · آناتومی مرکزی · بانک حرکات</div>';
const selectionPanel=host.querySelector('aside.card');
if(selectionPanel) host.insertBefore(exercise,selectionPanel);
const nav=box.querySelector('.quick-cats');
const grid=box.querySelector('.quick-grid');
const status=box.querySelector('.quick-status');
const search=box.querySelector('.quick-search');
let activeCat='همه';
let activeId=null;
let activeCombo=null;
let activeKeys=[];
let previousValues={};
let role='primary';

const combo=()=>state.sex+'-'+state.view;
const categories=['همه',...groups.map(g=>g.cat)];
nav.innerHTML=categories.map(c=>'<button class="quick-cat" type="button" data-cat="'+c+'" aria-pressed="'+(c==='همه')+'">'+c+'</button>').join('');

function clearCardSelection(){
 if(activeCombo && state.selectedByMap[activeCombo]){
  const map=state.selectedByMap[activeCombo];
  activeKeys.forEach(k=>{
   if(previousValues[k] && previousValues[k].had) map[k]=previousValues[k].value;
   else delete map[k];
  });
 }
 activeKeys=[];
 previousValues={};
 activeCombo=null;
}
function render(){
 const q=search.value.trim().toLocaleLowerCase();
 const armsAudit=box.querySelector('.arms-audit');
 armsAudit.hidden=activeCat!=='بازو و ساعد';
 const shoulderAudit=box.querySelector('.shoulder-audit');
 shoulderAudit.hidden=activeCat!=='سرشانه';
 const coreAudit=box.querySelector('.core-audit');
 coreAudit.hidden=activeCat!=='شکم و پهلو';
 const lowerAudit=box.querySelector('.lowerbody-audit');
 lowerAudit.hidden=activeCat!=='ران و ساق';
 const gluteAudit=box.querySelector('.glute-audit');
 gluteAudit.hidden=activeCat!=='باسن';
 const backAudit=box.querySelector('.back-audit');
 backAudit.hidden=activeCat!=='پشت و کول';
 const rows=all.filter(x=>(activeCat==='همه'||x.cat===activeCat)&&(!q||x.label.toLocaleLowerCase().includes(q)||x.common.toLocaleLowerCase().includes(q)||x.cat.toLocaleLowerCase().includes(q)));
 grid.innerHTML=rows.map(x=>{
  const mark=x.kind==='missing'?'هندسه موجود نیست':x.kind==='emphasis'?'تأکید تمرینی':x.kind==='region'?'ناحیه ترکیبی':x.id==='quads'?'هندسه موجود · نیازمند بازبینی':'هندسه موجود';
  return '<button type="button" class="quick-muscle" data-id="'+x.id+'" data-kind="'+x.kind+'" aria-pressed="'+(x.id===activeId)+'"><span class="quick-label"><strong>'+x.label+'</strong><small>'+x.common+'</small></span><span class="qmark">'+mark+'</span></button>';
 }).join('');
 grid.querySelectorAll('[data-id]').forEach(b=>b.addEventListener('click',()=>select(b.dataset.id)));
}
function select(id){
 const item=all.find(x=>x.id===id);
 if(!item)return;
 if(activeId===id){
  clearCardSelection();
  activeId=null;
  status.textContent='انتخاب کارت پاک شد؛ انتخاب‌های دستی دیگر حفظ شدند.';
  render();
  draw();
  return;
 }
 clearCardSelection();
 activeId=id;
 activeCombo=combo();
 const data=DATA[activeCombo];
 const map=selectedMap();
 if(item.maps.length && data){
  data.muscles.forEach((m,i)=>{
   if(item.maps.includes(m.group)){
    const k=keyFor(m,i);
    activeKeys.push(k);
    previousValues[k]={had:Object.prototype.hasOwnProperty.call(map,k),value:map[k]};
    map[k]=role;
   }
  });
 }
 let message='';
 if(item.kind==='missing') message='برای این عضله هنوز هندسه مستقل و قابل انتخاب در V11 نداریم؛ آن را به‌عنوان مورد نیاز برای تکمیل ثبت می‌کنیم.';
 else if(!activeKeys.length) message='برای این عضله در نمای فعلی هندسه‌ای وجود ندارد؛ نمای دیگر بدن را امتحان کن.';
 else if(item.kind==='emphasis') message='هندسه مستقل این بخش هنوز ساخته نشده؛ فعلاً گروه مادر رنگی می‌شود و آن را تفکیک مستقل حساب نمی‌کنیم.';
 else if(item.kind==='region') message='این انتخاب یک ناحیه ترکیبی است و مرزبندی مستقل یک عضله محسوب نمی‌شود.';
 else if(item.id==='quads') message='گروه QUADS در نمای جلو وجود دارد؛ اما کاتالوگ مسیرهای تکراری/بدون شناسه دارد. فعلاً کل گروه موجود انتخاب می‌شود و این انتخاب تفکیک دقیق سرهای چهارسر یا مرز علمی تأییدشده نیست.';
 else if(item.cat==='باسن') message='فقط گروه مادر GLUTES در نمای پشت موجود است. سرینی بزرگ و میانی هندسه مستقل جداگانه ندارند؛ این کارت صرفاً تأکید تمرینی روی گروه مادر را اعمال می‌کند.';
 else if(item.id==='gastrocnemius') message='هدف تمرینی دوقلو انتخاب شد؛ در V11 فقط هندسه مادر CALVES موجود است و دوقلو هنوز هندسه مستقل از نعلی ندارد. بنابراین فعلاً همان گروه کامل ساق مشخص می‌شود.';
 else if(item.id==='soleus') message='هدف تمرینی نعلی انتخاب شد؛ نعلی عضله‌ای عمقی است، اما V11 برای آن هندسه مستقل ندارد. فعلاً همان گروه کامل CALVES مشخص می‌شود و تفکیک بصری انجام نمی‌شود.';
 else if(item.cat==='سرشانه') message='گروه هندسی مستقل '+item.label+' در این نما انتخاب شد. انتخاب از روی گروه موجود V11 انجام شده؛ مرز آناتومیک هنوز نیازمند بازبینی علمی نهایی است.';
 else if(item.cat==='شکم و پهلو') message='ناحیه '+item.label+' از هندسه موجود V11 انتخاب شد؛ برای راست شکمی فقط نمای جلو و برای مایل شکمی هر چهار نما هندسه دارند. مرزبندی علمی نهایی هنوز در حال بازبینی است.';
 else message='عضله متناظر با هندسه موجود در همین نمای V11 انتخاب شد؛ سمت چپ و راست با هم مشخص شده‌اند.';
 status.textContent=message;
 render();
 draw();
}
nav.querySelectorAll('[data-cat]').forEach(b=>b.addEventListener('click',()=>{
 activeCat=b.dataset.cat;
 nav.querySelectorAll('[data-cat]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
 render();
}));
search.addEventListener('input',render);
box.querySelectorAll('[data-qrole]').forEach(b=>b.addEventListener('click',()=>{
 role=b.dataset.qrole;
 box.querySelectorAll('[data-qrole]').forEach(x=>{
  x.classList.toggle('active',x===b);
  x.setAttribute('aria-pressed',String(x===b));
 });
 if(activeKeys.length && activeCombo===combo()){
  const map=selectedMap();
  activeKeys.forEach(k=>map[k]=role);
  draw();
 }
}));
['sex','view'].forEach(id=>document.getElementById(id).addEventListener('change',()=>{
 clearCardSelection();
 activeId=null;
 render();
 status.textContent='نمای بدن تغییر کرد؛ کارت موردنظر را در نمای جدید دوباره انتخاب کن.';
}));
render();
})();