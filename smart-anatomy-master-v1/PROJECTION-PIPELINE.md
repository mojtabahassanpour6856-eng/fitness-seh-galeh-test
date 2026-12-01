# مسیر تولید SVG از مش‌های اطلس — نسخه آزمایشی

این ابزار فقط یک مرحله آفلاین آماده‌سازی دارایی است. در برنامه هیچ نمایشگر سه‌بعدی اضافه نمی‌کند؛ خروجی آن مسیرهای SVG دوبعدی قابل کلیک است.

## منابع و پوشش واقعی

### مرد
- manifest: `mostischmidbauer/human-atlas/public/models/atlas.json`
- منبع هندسه: BodyParts3D 4.0، مدل مرجع مرد بالغ
- ۲٬۲۳۴ مش در کل اطلس؛ ۴۰۲ مش در گروه عضلانی manifest
- ۱۵ بسته باینری `body-0.bin` تا `body-14.bin`
- مجوز هندسه: CC BY 4.0؛ انتساب اجباری DBCLS

### زن
- manifest: `slorksmo/Human-Atlas/public/models/atlas-female.json`
- منبع هندسه: Visible Human Female donor-muscle، با ثبت/برازش به چارچوب HRA
- ۷۶ مش عضله پایین‌تنه (۳۸ گروه دوطرفه)
- ۱۵ بسته باینری `female-0.bin` تا `female-14.bin`
- مجوز داده‌های مرجع: CC BY 4.0؛ انتساب منبع و توضیح تغییر/برازش لازم است
- پوشش این منبع برای پایین‌تنه است؛ بالاتنه زن از این داده ساخته نمی‌شود.

## دریافت داده‌های منبع

فایل‌های زیر باید از پوشه `public/models` دو مخزن منبع دریافت شوند و در پوشه‌های جداگانه قرار گیرند:

- مرد: manifest با نام `atlas.json` و تمام `body-*.bin`ها
- زن: manifest با نام `atlas-female.json` و تمام `female-*.bin`ها

لینک‌های منبع:
- https://github.com/mostischmidbauer/human-atlas/tree/main/public/models
- https://github.com/slorksmo/Human-Atlas/tree/main/public/models
- انتساب مرد: https://github.com/mostischmidbauer/human-atlas/blob/main/public/ATTRIBUTION.md
- انتساب زن: https://github.com/slorksmo/Human-Atlas/blob/main/public/ATTRIBUTION.md

## نصب وابستگی‌ها

در محیط Python دارای VTK off-screen rendering:

```bash
python -m pip install -r tools/requirements-projection.txt
```

در Linux سرور بدون نمایشگر، باید VTK با EGL/OSMesa یا Xvfb در دسترس باشد. اگر off-screen renderer در محیط اجرا بالا نیاید، اسکریپت باید متوقف شود؛ نباید خروجی جعلی یا مسیرهای جایگزین تولید کند.

## اجرای projection

```bash
python tools/project_muscle_meshes.py --kind male --atlas source/male/atlas.json --chunks source/male --out generated/male
python tools/project_muscle_meshes.py --kind female --atlas source/female/atlas-female.json --chunks source/female --out generated/female
```

چهار فایل خروجی مورد انتظار:
- `generated/male/male-front.svg`
- `generated/male/male-back.svg`
- `generated/female/female-front.svg`
- `generated/female/female-back.svg`

## منطق و محدودیت projection

- دوربین orthographic و محور بالا Y است؛ نمای جلو از +Z و نمای پشت از -Z گرفته می‌شود.
- کادر دوربین از bounds مش‌های `integumentary` (سطح بدن) محاسبه می‌شود، نه از bounds عضلات. این نکته برای داده زن ضروری است، چون مش‌های زن فعلاً فقط پایین‌تنه را پوشش می‌دهند.
- عمق‌سنجی renderer سطوح پنهان را حذف می‌کند؛ بنابراین خروجی فقط سطح عضله قابل‌دید از آن زاویه را نشان می‌دهد.
- عضلات عمقی که پشت عضلات سطحی پنهان‌اند، نباید به‌عنوان مسیر مستقل قابل مشاهده جا زده شوند. برای آن‌ها باید بعداً حالت لایه/عمقی جدا طراحی شود.
- مرزهای حاصل از raster contour هستند و باید پیش از ادغام با شکل بدن فعلی، از نظر دقت، هم‌پوشانی، سمت چپ/راست و خوانایی موبایل بازبینی شوند.
- خروجی خام هنوز روی چهار نمای فعال برنامه اعمال نشده است.

## معیار پذیرش قبل از انتقال به صفحه فعال

1. چهار SVG تولید شوند و ابعاد/نسبت بدن با viewBox فعلی `0 0 1024 1536` قابل تنظیم باشد.
2. هیچ مسیر از محدوده silhouette خارج نشود.
3. انتخاب یک عضله چپ/راست هر دو سمت متناظر را فعال کند.
4. عضلاتی که به دلیل عمق یا زاویه دیده نمی‌شوند، به‌عنوان هندسه سطحی معرفی نشوند.
5. هر مسیر source-id، concept-id و نام منبع داشته باشد.
6. انتساب CC BY 4.0 همراه دارایی‌های مشتق‌شده حفظ شود.
7. ابتدا گالری مستقل آزمایشی بررسی شود؛ بعد از تأیید، تازه درباره انتقال به صفحه اصلی آناتومی تصمیم می‌گیریم.

**وضعیت فعلی:** اسکریپت نوشته و syntax آن در Python AST بررسی شده است؛ هنوز binary chunkها را در محیط اجرا دریافت و projection واقعی تولید نکرده‌ایم. بنابراین هیچ ادعایی درباره کیفیت SVG خروجی وجود ندارد.


## وضعیت ابزار و آزمون‌های اولیه — 2026-12-01

اسکریپت `tools/project_muscle_meshes.py` اکنون از VTK مستقیم استفاده می‌کند (بدون PyVista) و به این وابستگی‌ها نیاز دارد: NumPy، VTK و OpenCV headless.

آزمون‌های انجام‌شده:
- Python AST syntax: PASS.
- بارگذاری یک مثلث مصنوعی در VTK off-screen: PASS.
- اجرای تابع projection روی مش آزمایشی مصنوعی: PASS؛ یک SVG با یک مسیر قابل‌خواندن تولید شد.
- دوربین و کادر از bounds سیستم integumentary گرفته می‌شود، تا مش‌های محدود پایین‌تنه زن در مختصات full-body باقی بمانند.
- فایل‌های واقعی binary اطلس هنوز در محیط اجرا دریافت نشده‌اند؛ بنابراین آزمون کامل روی ۴۰۲ مش مرد و ۷۶ مش زن انجام نشده است و هیچ SVG واقعی اطلس تولیدشده یا تأییدشده محسوب نمی‌شود.

### تعداد بسته‌های داده منبع

هر manifest پانزده chunk دارد:
- مرد: `body-0.bin` تا `body-14.bin`؛ ۴۰۲ مش عضلانی در manifest.
- زن: `female-0.bin` تا `female-14.bin`؛ ۷۶ مش donor-muscle.

فقط chunkهایی که مش‌های انتخاب‌شده به آن‌ها ارجاع می‌دهند خوانده می‌شوند. کادر دوربین از bounds مش‌های سطح بدن در manifest گرفته می‌شود و به دانلود chunkهای سطح بدن نیاز ندارد.


### حجم واقعی بسته‌های لازم برای مش‌های عضلانی

با توجه به chunk indexهای داخل manifest:
- مرد: ۱۰ chunk از ۱۵ chunk، در مجموع 41,198,928 بایت (حدود 39.3 MiB) برای ۴۰۲ مش عضلانی و دو مورد اصلاح طبقه‌بندی‌شده.
- زن: فقط ۲ chunk از ۱۵ chunk، در مجموع 6,122,012 بایت (حدود 5.84 MiB) برای ۷۶ مش donor-muscle.

بنابراین لازم نیست همه ۱۵ chunk هر اطلس دریافت شود. خود اسکریپت فقط chunkهای ارجاع‌شده توسط مش‌های انتخابی را می‌خواند.


## ممیزی پوشش منبع زن — اصلاح وضعیت منبع

بررسی مستقیم manifest زن در 2026-12-01 نشان داد نسخه واقعی آن **Human Reference Atlas female v1.10** است (نه اینکه صرفاً با اشاره کلی به HRA v1.5 معرفی شود). manifest شامل 1,220 ساختار در کل و 76 مش `donor-muscle` (38 گروه دوطرفه) است. این 76 مش عمدتاً لگن، ران و ساق را پوشش می‌دهند و برای ساخت آناتومی کامل زن کافی نیستند؛ بالاتنه زن در این بسته پوشش داده نشده است.

گزارش موجودی و محدودیت‌ها: [FEMALE-COVERAGE-AUDIT.md](FEMALE-COVERAGE-AUDIT.md).

**گیت پذیرش:** خروجی زن از این منبع فقط می‌تواند به‌عنوان لایه عضلات موجود در لگن/اندام تحتانی برچسب بخورد. تا زمانی که منبع مکمل معتبر برای تنه و اندام فوقانی پیدا و meshهای آن واقعاً استخراج و کنترل نشده‌اند، عنوان «چهار نمای کامل مرد و زن» یا «آناتومی کامل زن» مجاز نیست. در این مرحله فایل‌های باینری زن نیز هنوز در محیط پردازش دریافت نشده‌اند و هیچ SVG واقعی تأیید نشده است.


## گیت اعتبارسنجی باینری‌ها پیش از projection — 2026-12-01

پیش از اجرای VTK، فایل‌های اطلس باید با ابزار مستقل زیر اعتبارسنجی شوند:

```bash
python -m unittest discover -s tools -p 'test_validate_muscle_atlas.py' -v

python tools/validate_muscle_atlas.py \
  --kind male \
  --atlas source/male/atlas.json \
  --chunks source/male \
  --report reports/male-validation.json

python tools/validate_muscle_atlas.py \
  --kind female \
  --atlas source/female/atlas-female.json \
  --chunks source/female \
  --report reports/female-validation.json
```

این مرحله بدون VTK و بدون تغییر صفحه پیش‌نمایش، موارد زیر را کنترل می‌کند:

- وجود تمام chunkهای لازم و تطابق اندازه واقعی فایل با مقدار `bytes` در manifest؛
- معتبر بودن offsetها و اطمینان از اینکه بلوک رأس‌ها و indexها از محدوده فایل بیرون نمی‌زنند؛
- مضرب سه بودن تعداد indexها و قرار گرفتن همه indexها در بازه رأس‌های همان مش؛
- نبود NaN و بی‌نهایت در مختصات رأس‌ها؛
- شناسایی مثلث‌های تکراری (با نادیده گرفتن جهت winding) و مثلث‌های degenerate به‌عنوان هشدار؛
- تطابق تعداد مش‌های اعتبارسنجی‌شده با تعداد مش‌های انتخاب‌شده از manifest.

خروجی JSON هر جنسیت باید همراه گزارش تولید SVG نگهداری شود. اگر حتی یک مش انتخاب‌شده یا chunk لازم نامعتبر/مفقود باشد، ابزار با کد خروج غیرصفر متوقف می‌شود و projection نباید اجرا شود.

**مرز ادعا:** تست‌های این ابزار با fixture مصنوعی‌اند و جایگزین اعتبارسنجی روی باینری واقعی اطلس نیستند. تا وقتی گزارش واقعی هر دو منبع تولید نشده، هیچ SVG واقعی تأییدشده محسوب نمی‌شود. منبع زن فعلی فقط ۷۶ مش donor-muscle در ۳۸ گروه دوطرفه لگن و اندام تحتانی را دارد؛ بالاتنه زن هنوز منبع مستقل تأییدشده ندارد.


## دریافت خودکار chunkهای لازم — 2026-12-01

برای جلوگیری از دانلود تمام بسته‌های غیرضروری اطلس، ابزار زیر فقط chunkهایی را دریافت می‌کند که مش‌های عضلانی انتخاب‌شده در manifest به آن‌ها ارجاع می‌دهند:

```bash
python tools/fetch_atlas_chunks.py \
  --kind male \
  --atlas source/male/atlas.json \
  --out source/male

python tools/fetch_atlas_chunks.py \
  --kind female \
  --atlas source/female/atlas-female.json \
  --out source/female
```

آدرس پایه رسمی هر منبع به‌صورت پیش‌فرض در ابزار تنظیم شده و در صورت نیاز با `--base-url` قابل جایگزینی است؛ مقصد باید HTTPS روی `raw.githubusercontent.com` باشد. هر فایل ابتدا در حافظه دریافت می‌شود، اندازه‌اش با manifest تطبیق داده می‌شود و فقط پس از تطبیق کامل به‌صورت اتمیک در پوشه مقصد قرار می‌گیرد. دریافت فایل ناقص به‌عنوان chunk معتبر ذخیره نمی‌شود.

ترتیب الزامی اجرا اکنون چنین است:

1. دریافت chunkهای ارجاع‌شده با `fetch_atlas_chunks.py`.
2. اجرای تست‌های مصنوعی ابزارها با `python -m unittest discover -s tools -p 'test_*.py' -v`.
3. اجرای `validate_muscle_atlas.py` برای همان manifest و پوشه.
4. فقط در صورت موفقیت کامل گیت اعتبارسنجی، اجرای `project_muscle_meshes.py`.

این ابزار صرفاً آماده‌سازی آفلاین دارایی است؛ هیچ درخواست دانلودی به صفحه پیش‌نمایش، مرورگر شاگرد یا برنامه اصلی اضافه نمی‌کند.
