# دفتر ثبت عضلات و دروازه پذیرش — Smart Anatomy Master V1

تاریخ: 2026-12-01  
شاخه: `experiment/anatomy-mesh-preflight-20261201`  
صفحه مرجع محفوظ: `smart-anatomy-master-v1/index.html`

> این سند یک رجیستری کاری و معیار پذیرش است، نه ادعای تکمیل هندسه. هیچ شناسه علمی یا زوج چپ/راست از روی حدس ساخته نمی‌شود. هر رکورد تا زمان تطبیق با conceptId/sourceId اطلس، وضعیت «در انتظار تأیید» دارد.

## 1) قواعد ثابت مدل داده

| فیلد | الزام |
|---|---|
| group_id | شناسه پایدار و مستقل از نام نمایشی |
| concept_id / source_id | شناسه واقعی اطلس؛ خالی ماندن تا دریافت و تطبیق منبع مجاز است |
| name_fa / name_latin | نام فارسی و لاتین استاندارد |
| region | ناحیه آناتومیک |
| layer | superficial / intermediate / deep |
| side | left / right / midline / paired |
| pair_key | کلید زوجی مشترک فقط پس از اثبات زوج بودن در منبع |
| view_coverage | نمایی که هندسه واقعاً در آن دیده شده است |
| exercise_relation | ارتباط دقیق، ناحیه‌ای یا بدون نگاشت |
| selection_status | locked / candidate / approved |
| evidence | فایل منبع، شناسه و نتیجه بررسی |

## 2) فهرست عضلات هدف بدنسازی برای بررسی

نام‌های زیر دامنه بررسی هستند. «وجود در فهرست» به معنی وجود هندسه یا تأیید زوج‌سازی نیست.

| گروه | نام فارسی | نام علمی | لایه مورد انتظار | وضعیت هندسه در این مرحله |
|---|---|---|---|---|
| chest_upper | بخش ترقوه‌ای سینه | Pectoralis major, clavicular part | superficial | در انتظار تطبیق concept/source |
| chest_sternal | بخش جناغی سینه | Pectoralis major, sternocostal part | superficial | در انتظار تفکیک معتبر از بخش‌های مجاور |
| chest_lower | بخش دنده‌ای/تحتانی سینه | Pectoralis major, abdominal part | superficial | در انتظار تفکیک معتبر |
| deltoid_anterior | دلتوئید قدامی | Deltoid, anterior part | superficial | در انتظار تطبیق |
| deltoid_lateral | دلتوئید میانی | Deltoid, lateral part | superficial | در انتظار تطبیق |
| deltoid_posterior | دلتوئید خلفی | Deltoid, posterior part | superficial | در انتظار تطبیق |
| biceps_brachii | دوسربازویی | Biceps brachii | superficial | در انتظار تطبیق |
| brachialis | بازویی | Brachialis | deep | لایه عمقی؛ انتخاب سطحی قفل |
| triceps_brachii | سه‌سربازویی | Triceps brachii | superficial | در انتظار تطبیق |
| trapezius | ذوزنقه‌ای | Trapezius | superficial | در انتظار تفکیک بخش‌ها |
| latissimus_dorsi | پشتی بزرگ | Latissimus dorsi | superficial | در انتظار تطبیق |
| rhomboids | لوزی‌ها | Rhomboid major/minor | intermediate | زیر ذوزنقه‌ای؛ انتخاب سطحی قفل |
| erector_spinae | راست‌کننده ستون مهره‌ها | Erector spinae | intermediate | در انتظار منبع/نمای معتبر |
| rectus_abdominis | راست شکمی | Rectus abdominis | superficial | در انتظار تطبیق |
| external_oblique | مایل خارجی شکم | External oblique | superficial | در انتظار تطبیق |
| gluteus_maximus | سرینی بزرگ | Gluteus maximus | superficial | در انتظار تطبیق |
| gluteus_medius | سرینی میانی | Gluteus medius | deep-to-superficial | پوشش منبع/نمای زن و مرد باید جداگانه اثبات شود |
| quadriceps | چهارسر ران | Quadriceps femoris | superficial | در انتظار تفکیک سرها |
| hamstrings | همسترینگ | Hamstring group | superficial | در انتظار تفکیک سرها |
| adductors | نزدیک‌کننده‌های ران | Hip adductors | intermediate | در انتظار تطبیق |
| gastrocnemius | دوقلوی ساق | Gastrocnemius | superficial | در انتظار تطبیق |
| soleus | نعلی | Soleus | deep | انتخاب سطحی قفل |
| tibialis_anterior | درشت‌نی قدامی | Tibialis anterior | superficial | در انتظار تطبیق؛ ارتباط تمرینی محدودتر |

## 3) قواعد زوج‌سازی چپ و راست

1. جفت فقط با شناسه منبع/مفهوم و بررسی مختصات تأیید می‌شود؛ تطبیق رشته‌هایی مثل LEFT/RIGHT به‌تنهایی کافی نیست.
2. سمت آناتومیک از دید خود فرد تعریف می‌شود، نه سمت چپ/راست تصویر برای بیننده. تبدیل mirror باید در لایه نمایش مستند شود.
3. یک کلیک روی هر عضو زوج، هر دو عضو را انتخاب می‌کند؛ اما این رفتار تا وقتی هر دو هندسه در همان نما/نمای مکمل تأیید نشده‌اند فعال نمی‌شود.
4. عضلات خط میانی مانند راست شکمی می‌توانند midline باشند و نباید به‌اجبار به دو عضو مستقل تقسیم شوند.
5. بخش‌های یک عضله (مثلاً سرهای دلتوئید یا بخش‌های سینه) فقط وقتی جداگانه انتخاب می‌شوند که مرز هندسی و شناسه منبع واقعاً آن تفکیک را پشتیبانی کند.

## 4) سطح عضله و رنگ

- هدف اصلی: قرمز.
- عضله کمکی: کهربایی روشن.
- بدون ارتباط/غیرفعال: سفید یا خاکستری روشن.
- عضله عمقیِ پوشیده‌شده نباید با رنگ‌کردن سطح بدن وانمود شود که هندسه سطحی مستقل دارد؛ باید در حالت لایه‌ای جدا یا فهرست عمقی نمایش داده شود.
- رنگ فقط پس از انتخاب رکورد تأییدشده اعمال می‌شود؛ رکورد candidate نباید مانند عضو کامل و آماده تعامل نمایش داده شود.

## 5) دروازه پذیرش هندسه

برای هر گروه، این موارد باید ثبت شوند:
- conceptId و sourceId واقعی از manifest؛
- شمار pathها و سمت هر path؛
- bounds هندسه و bounds بدن مرجع در همان viewBox؛
- فاصله/هم‌پوشانی با silhouette و بررسی خروج‌زدگی؛
- وضعیت visibility در front/back؛
- بررسی بصری مرز عضله توسط انسان؛
- تست انتخاب دوطرفه و حذف انتخاب؛
- پوشش مستقل مرد و زن.

تا عبور از تمام موارد بالا، `selection_status=approved` ممنوع است.

## 6) وضعیت فعلی منبع

- اطلس مرد: 402 مش در manifest انتخاب‌شده؛ شامل ساختارهایی که برای انتخاب بدنسازی مناسب نیستند و باید allowlist شوند.
- اطلس زن: 76 مش donor-muscle و پوشش گزارش‌شده محدود به لگن/اندام تحتانی؛ بالاتنه زن در این منبع موجود نیست.
- چهار SVG نامزد واقعی در artifact قبلی تولید شده‌اند؛ این‌ها هندسه خام‌اند، نه دارایی پذیرفته‌شده گالری.
- هیچ‌یک از این محدودیت‌ها با پرکردن مصنوعی مسیر یا کپی هندسه مرد روی زن حل نمی‌شود.

## 7) محدوده تغییر این مرحله

این سند به‌صورت مستقل اضافه می‌شود. فایل مرجع `smart-anatomy-master-v1/index.html`، داده‌های اصلی برنامه، Supabase و اطلاعات شاگردان نباید تغییر کنند.
