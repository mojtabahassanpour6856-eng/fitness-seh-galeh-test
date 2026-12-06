# مستند فنی تحویل پروژه — باشگاه فیتنس سه‌قلعه (نسخه ۲ رابط احراز هویت)

این سند وضعیت دقیق فنی، معماری فایل‌ها، جریان صفحات، قراردادهای TypeScript و نحوه اتصال نسخه فعلی (**Standalone Frontend Auth Prototype V2**) به اپلیکیشن اصلی **باشگاه فیتنس سه‌قلعه** را مستند می‌کند.

---

## ۱. ساختار کامل پوشه‌ها و فایل‌های پروژه

```text
.
├── .env.example                           # الگوی متغیرهای محیطی (بدون کلید یا مقدار محرمانه)
├── .gitignore                             # قوانین نادیده‌گرفتن فایل‌ها در Git
├── bun.lock                               # فایل قفل وابستگی‌های Bun (موجود از قالب پایه)
├── index.html                             # نقطه ورود HTML با lang="fa"، dir="rtl" و تنظیمات viewport موبایل
├── INTEGRATION_NOTES.md                   # راهنمای اتصال به نسخه آینه و Supabase
├── metadata.json                          # فراداده اپلیکیشن
├── package-lock.json                      # قفل دقیق نسخه‌های npm
├── package.json                           # اسکریپت‌ها و وابستگی‌های پروژه
├── public/
│   └── fitness-seh-galeh-auth-v2.zip      # آرشیو کامل قابل دانلود سورس پروژه
├── README.md                              # معرفی کلی پروژه
├── TECHNICAL_HANDOFF.md                   # مستند فنی تحویل پروژه (همین فایل)
├── tsconfig.json                          # تنظیمات TypeScript
├── vite.config.ts                         # تنظیمات Vite، Tailwind v4 و کپی دارایی‌های src/assets در بیلد
└── src/
    ├── App.tsx                            # کنترل وضعیت ناوبری (Hash Router سبک) و تزریق AuthServiceAdapter
    ├── index.css                          # ایمپورت فونت‌های محلی @fontsource/vazirmatn، Tailwind CSS v4 و انیمیشن‌ها
    ├── main.tsx                           # مانت کردن کامپوننت App در DOM
    ├── assets/
    │   └── images/
    │       ├── coach_entry_1796475961756.jpg    # تصویر اختصاصی کارت ورود مربیان
    │       └── trainee_entry_1796475961687.jpg  # تصویر اختصاصی کارت ورود شاگردان
    ├── components/
    │   ├── auth/
    │   │   ├── AuthLandingScreen.tsx      # صفحه اصلی انتخاب مسیر (ورود شاگردان / ورود مربیان / درخواست عضویت)
    │   │   ├── CoachLoginScreen.tsx       # صفحه ورود مربیان (ایمیل + رمز عبور)
    │   │   ├── TraineeLoginScreen.tsx     # صفحه ورود شاگردان (شماره موبایل + رمز عبور)
    │   │   ├── TraineeRecoveryScreen.tsx  # سیستم سه‌مرحله‌ای بازیابی رمز عبور شاگردان
    │   │   └── TraineeRegisterScreen.tsx  # فرم جامع درخواست عضویت و ثبت‌نام شاگردان (۷ بخش)
    │   └── ui/
    │       ├── ActionButton.tsx           # دکمه استاندارد با ارتفاع لمسی حداقل 44px و حالت loading
    │       ├── AuthShell.tsx              # پوسته کلی صفحه، هدر داخلی با دکمه بازگشت و فوتر همراه لینک ZIP
    │       ├── BrandLogo.tsx              # لوگوی برداری SVG اختصاصی «سه قلعه» + عنوان برند
    │       ├── FormField.tsx              # فیلد ورودی راست‌به‌چپ با نمایش خطا و دکمه نمایش/پنهان رمز
    │       └── PrototypeNotice.tsx        # کارت نمایش نتیجه عملیات شبیه‌سازی‌شده در حالت پیش‌نمایش
    ├── services/
    │   └── mockAuthAdapter.ts             # پیاده‌سازی شبیه‌سازی‌شده AuthServiceAdapter و ذخیره محلی درخواست عضویت
    ├── theme/
    │   └── tokens.ts                      # توکن‌های رنگ (مشکی/طلایی)، برند و مسیر تصاویر
    ├── types/
    │   └── auth.ts                        # تمام تایپ‌ها، Payloadها و قرارداد AuthServiceAdapter
    └── utils/
        └── validation.ts                  # اعتبارسنجی شماره موبایل ایران، ایمیل، رمز، سن، قد، وزن و ارقام فارسی/عربی
```

> **نکته درباره تنظیمات PWA و Manifest:** در نسخه مستقل فعلی، فایل `manifest.webmanifest` یا Service Worker وجود ندارد و صرفاً در `index.html` تگ‌های موبایل (`viewport-fit=cover`، `interactive-widget=resizes-content` و `meta[name="theme-color"]="#09090B"`) قرار دارند.

---

## ۲. نحوه عملکرد ورود مربی (`CoachLoginScreen`)

- **فایل:** `src/components/auth/CoachLoginScreen.tsx`
- **مسیر دسترسی:** از صفحه فرود (`AuthLandingScreen`) با کلیک روی کارت «ورود مربیان» (`#coach-login`).
- **ورودی‌ها:**
  - `email`: نوع `email` با جهت `ltr` و مثال `coach@sehgaleh.ir`. اعتبارسنجی با `validateEmail(email)`.
  - `password`: نوع `password` با دکمه چشم برای نمایش/مخفی کردن رمز. اعتبارسنجی با `validatePassword(password)` (حداقل ۶ کاراکتر).
- **ایزوله‌سازی:** جریان مربی هیچ لینک ثبت‌نام عمومی یا سیستم بازیابی کد شاگردان را نمایش نمی‌دهد.
- **رفتار ارسال فرم:** پس از تایید اعتبارسنجی سمت کلاینت، متد `authService.loginCoach({ email, password })` فراخوانی می‌شود. در حالت Mock با رمز `error123` خطای آزمایشی برمی‌گردد و در غیر این صورت نتیجه داخل `PrototypeNotice` نمایش داده می‌شود.

---

## ۳. نحوه عملکرد ورود شاگرد با شماره موبایل و رمز عبور (`TraineeLoginScreen`)

- **فایل:** `src/components/auth/TraineeLoginScreen.tsx`
- **مسیر دسترسی:** از صفحه فرود با کلیک روی کارت «ورود شاگردان» (`#trainee-login`).
- **ورودی‌ها و نرمال‌سازی:**
  - `mobile`: توسط `validateIranianMobile` و `normalizeIranianMobile` در `src/utils/validation.ts` پردازش می‌شود. ارقام فارسی (`۰-۹`) و عربی (`٠-٩`) به انگلیسی تبدیل شده، فاصله/خط تیره حذف می‌شود و پیش‌شماره‌های `+98`، `0098`، `98` یا شماره ۱۰ رقمی شروع‌شده با `9` به فرمت استاندارد `09xxxxxxxxx` تبدیل می‌شوند.
  - `password`: اعتبارسنجی با `validatePassword(password)` (حداقل ۶ کاراکتر).
- **لینک‌های جانبی:**
  - دکمه «فراموشی رمز عبور» -> هدایت به `#trainee-recovery`
  - دکمه «ثبت‌نام شاگرد جدید» -> هدایت به `#trainee-register`
  - دکمه «بازگشت به صفحه اصلی ورود» -> هدایت به صفحه فرود
- **رفتار ارسال فرم:** فراخوانی `authService.loginTrainee({ mobile, password })` و نمایش نتیجه آزمایشی در `PrototypeNotice` (با رمز `error123` خطای شبیه‌سازی‌شده تولید می‌شود).

---

## ۴. نحوه عملکرد ثبت‌نام شاگرد (`TraineeRegisterScreen`)

- **فایل:** `src/components/auth/TraineeRegisterScreen.tsx`
- **مسیر دسترسی:** از دکمه پایین صفحه فرود («درخواست عضویت و ثبت‌نام شاگرد جدید») یا دکمه «ثبت‌نام شاگرد جدید» در صفحه ورود شاگرد (`#trainee-register`).
- ثبت‌نام شاگرد به صورت یک فرم کامل **درخواست عضویت + تعیین رمز عبور حساب** طراحی شده است تا مربی پیش از تایید عضویت و طراحی برنامه، اطلاعات فردی، فیزیکی، هدف، سابقه و زمان‌بندی حضور شاگرد را دریافت کند.
- جزئیات کامل بخش‌های ۷گانه و نحوه ذخیره‌سازی در بندهای **۸** و **۹** آمده است.

---

## ۵. نحوه عملکرد کامل بازیابی رمز در هر سه مرحله (`TraineeRecoveryScreen`)

- **فایل:** `src/components/auth/TraineeRecoveryScreen.tsx`
- **وضعیت‌ها (`RecoveryStage`):** `'request' | 'pending' | 'approved' | 'reset' | 'completed'`

### مرحله ۱ — درخواست کد بازیابی (`stage === 'request'`)
- شاگرد شماره موبایل ثبت‌شده خود را وارد می‌کند.
- با ارسال فرم، `validateIranianMobile(mobile)` اجرا شده و سپس `authService.requestTraineeRecovery({ mobile })` فراخوانی می‌شود.
- در حالت پیش‌نمایش، شماره `09000000000` خطای آزمایشی برمی‌گرداند و سایر شماره‌های معتبر به مرحله `'pending'` منتقل می‌شوند.

### مرحله ۲ — انتظار برای تأیید مربی (`stage === 'pending'`)
- پیام وضعیت مبنی بر ثبت درخواست برای شماره نرمال‌سازی‌شده و قرار گرفتن در صف بررسی و تأیید مربی نمایش داده می‌شود.
- **نکته طراحی:** در این مرحله هیچ کد بازیابی نمایش داده نمی‌شود.
- دکمه آزمایشی **«مشاهده وضعیت پس از تأیید مربی (پیش‌نمایش)»** وضعیت UI را به `'approved'` تغییر می‌دهد و دکمه «ویرایش شماره موبایل» به مرحله `'request'` برمی‌گرداند.
- *(نکته فنی: در نسخه فعلی برای سهولت پیش‌نمایش رابط، تب‌های بالای نوار سه‌مرحله‌ای نیز در صورت معتبر بودن موبایل قابل کلیک هستند؛ هنگام اتصال به Backend واقعی باید تغییر مرحله ۲ به ۳ فقط با تایید واقعی سرور انجام شود.)*

### مرحله ۳ — نمایش کد تأییدشده و ثبت رمز جدید (`stage === 'approved'` و `stage === 'reset'`)
- **گام ۳ الف (`'approved'`):**
  - یک باکس مجزا با تم زمردی-تیره (برای تفکیک بصری کامل از کارت‌های مشکی/طلایی) کد بازیابی ۴ رقمی نمایشی (`PROTOTYPE_DISPLAY_CODE = '4829'`) را با عبارت اعتبار ۲۴ ساعته نشان می‌دهد.
  - بلافاصله زیر آن فیلد «کد بازیابی را وارد کنید» قرار دارد که ارقام فارسی/عربی را به انگلیسی تبدیل کرده و حداکثر ۴ رقم را با `validateRecoveryCode(recoveryCodeInput, PROTOTYPE_DISPLAY_CODE)` بررسی می‌کند.
- **گام ۳ ب (`'reset'`):**
  - پس از تایید صحیح کد، فرم «رمز عبور جدید» و «تکرار رمز عبور جدید» با اعتبارسنجی حداقل ۶ کاراکتر و انطباق رمز نمایش داده می‌شود.
  - با ارسال فرم، `authService.completeTraineeRecovery({ mobile, newPassword, confirmPassword })` اجرا شده و `stage` به `'completed'` (نمایش `PrototypeNotice`) می‌رود.

---

## ۶. قرارداد کامل `AuthServiceAdapter` و متدهای آن

تعریف‌شده در `src/types/auth.ts`:

```ts
export interface AuthServiceAdapter {
  loginTrainee(payload: TraineeLoginPayload): Promise<PrototypeAuthResult>;
  loginCoach(payload: CoachLoginPayload): Promise<PrototypeAuthResult>;
  registerTrainee(payload: TraineeRegisterPayload): Promise<PrototypeAuthResult>;
  requestTraineeRecovery(payload: RecoveryRequestPayload): Promise<{
    success: boolean;
    stage: 'pending' | 'approved';
    message: string;
    referenceCode?: string;
  }>;
  completeTraineeRecovery(payload: RecoveryResetPayload): Promise<PrototypeAuthResult>;
}
```

| متد | ورودی | خروجی | توضیح |
| --- | --- | --- | --- |
| `loginTrainee` | `TraineeLoginPayload` | `Promise<PrototypeAuthResult>` | ورود شاگرد با شماره موبایل و رمز عبور |
| `loginCoach` | `CoachLoginPayload` | `Promise<PrototypeAuthResult>` | ورود مربی با ایمیل و رمز عبور |
| `registerTrainee` | `TraineeRegisterPayload` | `Promise<PrototypeAuthResult>` | ثبت درخواست عضویت کامل + اطلاعات حساب و برگرداندن `membershipRequest` |
| `requestTraineeRecovery` | `RecoveryRequestPayload` | وضعیت `'pending' \| 'approved'`، پیام و `referenceCode` اختیاری | ثبت درخواست بازیابی رمز شاگرد |
| `completeTraineeRecovery` | `RecoveryResetPayload` | `Promise<PrototypeAuthResult>` | نهایی‌سازی تغییر رمز عبور پس از تایید |

---

## ۷. ساختار تمام Typeها و Payloadها (`src/types/auth.ts`)

```ts
export type AuthScreen =
  | 'landing'
  | 'trainee-login'
  | 'coach-login'
  | 'trainee-register'
  | 'trainee-recovery';

export type RecoveryStage = 'request' | 'pending' | 'approved' | 'reset' | 'completed';

export type TrainingGoal =
  | 'افزایش حجم عضلانی'
  | 'کاهش وزن و چربی‌سوزی'
  | 'عضله‌سازی و تناسب اندام'
  | 'افزایش قدرت'
  | 'آمادگی جسمانی و سلامت عمومی';

export type TrainingExperience =
  | 'تازه‌کار'
  | 'کمتر از ۶ ماه سابقه'
  | '۶ ماه تا ۲ سال سابقه'
  | 'بیشتر از ۲ سال سابقه';

export type WeekDay =
  | 'شنبه'
  | 'یکشنبه'
  | 'دوشنبه'
  | 'سه‌شنبه'
  | 'چهارشنبه'
  | 'پنجشنبه'
  | 'جمعه';

export type PreferredTimeSlot = 'صبح' | 'ظهر' | 'عصر' | 'شب';

export interface TraineeMembershipRequestRecord {
  requestId: string;
  submittedAt: string;
  status: 'pending_coach_review';
  fullName: string;
  mobile: string;
  age: number;
  heightCm: number;
  weightKg: number;
  trainingGoal: TrainingGoal;
  trainingExperience: TrainingExperience;
  preferredDays: WeekDay[];
  preferredTimeSlot: PreferredTimeSlot;
  customTimeRange?: string;
  notes?: string;
}

export interface PrototypeAuthResult {
  success: boolean;
  isPrototype: true;
  title: string;
  message: string;
  accountSummary?: {
    role: 'trainee' | 'coach';
    identifier: string;
    fullName?: string;
  };
  membershipRequest?: TraineeMembershipRequestRecord;
}

export interface TraineeLoginPayload {
  mobile: string;
  password: string;
}

export interface CoachLoginPayload {
  email: string;
  password: string;
}

export interface TraineeRegisterPayload {
  fullName: string;
  mobile: string;
  age: string;
  heightCm: string;
  weightKg: string;
  trainingGoal: TrainingGoal | '';
  trainingExperience: TrainingExperience | '';
  preferredDays: WeekDay[];
  preferredTimeSlot: PreferredTimeSlot | '';
  customTimeRange?: string;
  notes?: string;
  password: string;
  confirmPassword: string;
}

export interface RecoveryRequestPayload {
  mobile: string;
}

export interface RecoveryResetPayload {
  mobile: string;
  newPassword: string;
  confirmPassword: string;
}
```

---

## ۸. نحوه عملکرد فرم درخواست عضویت و فهرست اطلاعات دریافتی

فرم در `src/components/auth/TraineeRegisterScreen.tsx` شامل ۷ بخش متوالی است و پیش از ارسال، تمامی فیلدهای اجباری بررسی می‌شوند:

1. **بخش ۰۱ — اطلاعات فردی (اجباری):**
   - نام و نام خانوادگی (`fullName` — حداقل ۳ کاراکتر)
   - شماره موبایل (`mobile` — فرمت معتبر `09xxxxxxxxx` پس از نرمال‌سازی)
   - سن (`age` — عدد صحیح بین `12` تا `90`)
   - قد به سانتی‌متر (`heightCm` — عدد یا اعشار معتبر بین `100` تا `235`)
   - وزن فعلی به کیلوگرم (`weightKg` — عدد یا اعشار معتبر بین `30` تا `250`)
2. **بخش ۰۲ — هدف تمرینی (اجباری، تک‌انتخابی):** یکی از ۵ گزینه `TrainingGoal`.
3. **بخش ۰۳ — سابقه تمرینی (اجباری، تک‌انتخابی):** یکی از ۴ گزینه `TrainingExperience`.
4. **بخش ۰۴ — روزهای حضور در باشگاه (اجباری، چندانتخابی):** حداقل یک روز از `شنبه` تا `جمعه` (`WeekDay[]`) به ترتیب استاندارد هفته مرتب می‌شود.
5. **بخش ۰۵ — ساعت ترجیحی تمرین:**
   - بازه کلی (`preferredTimeSlot` — اجباری): `صبح` | `ظهر` | `عصر` | `شب`
   - ساعت تقریبی یا بازه زمانی دلخواه (`customTimeRange` — اختیاری، حداکثر ۶۰ کاراکتر)
6. **بخش ۰۶ — توضیحات تکمیلی (`notes` — اختیاری):** متن آزاد حداکثر ۵۰۰ کاراکتر (آسیب‌دیدگی، درخواست خاص یا یادداشت برای مربی).
7. **بخش ۰۷ — تعیین رمز عبور حساب (اجباری):** `password` (حداقل ۶ کاراکتر) و `confirmPassword` (مطابق با رمز عبور).

---

## ۹. نحوه نگهداری اطلاعات درخواست عضویت و محل ذخیره آن‌ها

- هنگام فراخوانی `mockAuthAdapter.registerTrainee(payload)` در `src/services/mockAuthAdapter.ts`:
  - اطلاعات خام فرم پاک‌سازی و نرمال‌سازی می‌شوند (`mobile` به `09xxxxxxxxx`، و `age` / `heightCm` / `weightKg` به عدد تبدیل می‌شوند).
  - یک رکورد از نوع `TraineeMembershipRequestRecord` با `requestId` یکتا (`FSG-REQ-...`)، `submittedAt` (ISO timestamp) و `status: 'pending_coach_review'` ساخته می‌شود.
  - **رمز عبور عمداً در `TraineeMembershipRequestRecord` و `localStorage` ذخیره نمی‌شود.**
- **محل ذخیره فعلی:**
  1. `window.localStorage` تحت کلید `MEMBERSHIP_REQUESTS_STORAGE_KEY = 'fsg_prototype_membership_requests_v1'` به صورت آرایه‌ای از درخواست‌ها (جدیدترین درخواست در ابتدا).
  2. آرایه پشتیبان داخل حافظه (`inMemoryMembershipRequests`) برای محیط‌هایی که دسترسی `localStorage` محدود باشد.
- **بازیابی خودکار:** هنگام باز شدن صفحه ثبت‌نام، `getSavedMembershipRequests()` آخرین درخواست ذخیره شده (`latestSaved`) را می‌خواند، مقادیر فرم را با آن پر می‌کند تا اطلاعات کاربر از بین نرود و بنر «مشاهده خلاصه» را نیز نمایش می‌دهد.

---

## ۱۰. نحوه نمایش درخواست شاگرد برای مربی و ساختار اطلاعات دریافتی

- در نسخه فعلی (چون پنل مدیریت مربیان خارج از این ماژول مستقل است)، بلافاصله پس از ثبت موفق یا کلیک روی «مشاهده خلاصه»، کارت ساختاریافته **«خلاصه پرونده ارسالی برای مربی»** رندر می‌شود که عین مدل داده‌ای قابل استفاده در پنل مربی را نمایش می‌دهد:
  - شناسه درخواست (`requestId`) و وضعیت (`در انتظار بررسی مربی`)
  - نام شاگرد و شماره موبایل (`LTR`)
  - نوار سه‌گانه فیزیکی: سن (سال)، قد (سانتی‌متر)، وزن فعلی (کیلوگرم)
  - هدف تمرینی، سابقه تمرینی، روزهای حضور (جداشده با `·`) و ساعت ترجیحی (+ بازه دلخواه در صورت ورود)
  - کادر مجزای توضیحات تکمیلی شاگرد (در صورت وجود)
- در انتقال به اپلیکیشن اصلی، مربی در پنل مدیریت خود دقیقاً همین ساختار `TraineeMembershipRequestRecord` را از جدول پایگاه داده می‌خواند و تایید/رد می‌کند.

---

## ۱۱. تفکیک بخش‌های Mock/آزمایشی در برابر بخش‌های متصل به Backend

- **متصل به Backend واقعی:** **هیچ بخشی (۰٪)** در این پروژه به سرور یا دیتابیس واقعی متصل نیست.
- **بخش‌های Mock و آزمایشی:**
  - تمامی متدهای `src/services/mockAuthAdapter.ts` با تاخیر مصنوعی ۶۵۰ میلی‌ثانیه (`PROTOTYPE_DELAY_MS`) شبیه‌سازی می‌شوند.
  - ورود با رمز `error123` خطای آزمایشی برمی‌گرداند.
  - بازیابی رمز با شماره `09000000000` خطای آزمایشی برمی‌گرداند؛ کد `4829` در `TraineeRecoveryScreen.tsx` به‌صورت ثابت (Hardcoded) برای پیش‌نمایش نمایش داده می‌شود و دکمه «مشاهده وضعیت پس از تأیید مربی (پیش‌نمایش)» جایگزین تأیید واقعی مربی از سرور است.
  - درخواست عضویت به جای ثبت در دیتابیس، در `localStorage` مرورگر ذخیره می‌شود.

---

## ۱۲. وابستگی‌های پروژه به Supabase یا سرویس‌های خارجی

- **Supabase:** در حال حاضر هیچ پکیج `@supabase/supabase-js` یا متغیر اتصال Supabase در پروژه نصب یا فراخوانی نشده است.
- **فونت‌ها و CDNهای خارجی:** صفر وابستگی خارجی در زمان اجرا. فونت فارسی **Vazirmatn** در اوزان 400 تا 800 از طریق پکیج محلی `@fontsource/vazirmatn` درون باندل نهایی پروژه قرار می‌گیرد.
- **نکته درباره `package.json`:** پکیج‌های `@google/genai`، `express` و `dotenv` از قالب پایه محیط ساخت در `package.json` باقی مانده‌اند اما در هیچ فایلی از `src/` استفاده یا ایمپورت نشده‌اند.

---

## ۱۳. فایل‌هایی که برای اتصال به Backend واقعی باید تغییر کنند

1. **ایجاد یک آداپتور جدید (مثلاً `src/services/supabaseAuthAdapter.ts`):** پیاده‌سازی کامل `AuthServiceAdapter` با توابع احراز هویت، ثبت درخواست عضویت و بازیابی رمز سیستم اصلی.
2. **`src/App.tsx`:** جایگزینی `mockAuthAdapter` با آداپتور واقعی در خطوط تزریق `authService={...}` و اتصال وضعیت نشست (Session) به مسیر داشبورد اصلی شاگرد/مربی پس از ورود موفق.
3. **`src/components/auth/TraineeLoginScreen.tsx` و `src/components/auth/CoachLoginScreen.tsx`:** جایگزینی نمایش `PrototypeNotice` پس از ورود موفق با ریدایرکت یا کال‌بک ورود به داشبورد واقعی (`onAuthenticated`).
4. **`src/components/auth/TraineeRecoveryScreen.tsx`:**
   - حذف ثابت آزمایشی `PROTOTYPE_DISPLAY_CODE = '4829'` و دکمه پیش‌نمایش تغییر وضعیت.
   - اتصال تایید کد بازیابی و وضعیت واقعی درخواست (`pending` / `approved` / `expired` / `rejected`) به خروجی Backend.
   - غیرفعال کردن پرش دستی روی تب‌های هدر به مراحل بعدی پیش از تایید سرور.
5. **`src/types/auth.ts`:** در صورت نیاز به شناسه‌های بیشتر در بازیابی رمز (مانند `requestId`، `otpCode` در `RecoveryResetPayload`، یا `expiresAt` در پاسخ بازیابی)، تایپ‌ها تکمیل شوند.
6. **`src/components/auth/TraineeRegisterScreen.tsx`:** اتصال دکمه نهایی یا پیام موفقیت به وضعیت واقعی ثبت در پایگاه داده (در صورت نیاز، حذف بنر/توضیح `Prototype Storage`).
7. **`.env` (ساخته شده خارج از گیت بر اساس `.env.example`):** افزودن متغیرهای عمومی سمت کلاینت (مانند `VITE_SUPABASE_URL` و `VITE_SUPABASE_ANON_KEY`).

---

## ۱۴. دستورات نصب وابستگی‌ها، اجرای پروژه و ساخت Build

### ۱. نصب وابستگی‌ها
```bash
npm install
```
> در صورتی که در محیط‌های جدید npm با تداخل peer dependency بین `esbuild` و `vite` مواجه شدید، دستور زیر را اجرا کنید:
```bash
npm install --legacy-peer-deps
```

### ۲. اجرای سرور توسعه (پورت ۳۰۰۰)
```bash
npm run dev
```

### ۳. بررسی خطاهای TypeScript
```bash
npm run lint
```

### ۴. ساخت خروجی نهایی (Production Build)
```bash
npm run build
```
خروجی نهایی در پوشه `dist/` ایجاد می‌شود (همراه با فونت‌های بسته‌بندی‌شده Vazirmatn و تصاویر کپی‌شده در `dist/src/assets/images/`).

### ۵. پیش‌نمایش نسخه Build شده
```bash
npm run preview
```
