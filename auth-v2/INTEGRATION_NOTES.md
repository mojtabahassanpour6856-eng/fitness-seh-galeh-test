# یادداشت‌های اتصال به نسخه آینه اپلیکیشن اصلی (`INTEGRATION_NOTES.md`)

این سند راهنمای عملی برای انتقال رابط کاربری جدید احراز هویت و درخواست عضویت **باشگاه فیتنس سه‌قلعه** به پروژه اصلی (نسخه آینه متصل به Supabase) است؛ به‌طوری که ظاهر و تجربه کاربری جدید حفظ شود و منطق احراز هویت و داده‌های قبلی اپلیکیشن آسیب نبینند.

---

## ۱. دسته‌بندی بخش‌های پروژه

### الف) بخش‌های مستقل و آماده انتقال بدون تغییر (Portable UI & Utilities)
این فایل‌ها کاملاً به طراحی و اعتبارسنجی کلاینت مربوط‌اند و بدون تغییر ظاهری می‌توانند مستقیماً به پروژه اصلی منتقل شوند:
- **تم و استایل:** `src/theme/tokens.ts` و `src/index.css` (توکن‌های مشکی/طلایی، چیدمان RTL، فونت محلی `@fontsource/vazirmatn` و کلاس `.fsg-screen-enter`).
- **دارایی‌های گرافیکی:** `src/assets/images/trainee_entry_1796475961687.jpg` و `src/assets/images/coach_entry_1796475961756.jpg`.
- **کامپوننت‌های پایه UI:** `src/components/ui/AuthShell.tsx`، `BrandLogo.tsx`، `FormField.tsx` و `ActionButton.tsx` *(در پروژه اصلی می‌توان لینک فوتر دانلود ZIP را از `AuthShell.tsx` حذف کرد)*.
- **ابزارهای اعتبارسنجی فارسی:** `src/utils/validation.ts` (`normalizeDigits`، `normalizeIranianMobile`، `validateIranianMobile`، `validateEmail`، `validatePassword`، `validateConfirmPassword`، `validateFullName`، `validateRecoveryCode`، `validateAge`، `validateHeightCm`، `validateWeightKg`).

### ب) بخش‌هایی که صرفاً رابط کاربری (UI Layer) هستند
- `src/components/auth/AuthLandingScreen.tsx`
- `src/components/auth/CoachLoginScreen.tsx`
- `src/components/auth/TraineeLoginScreen.tsx`
- `src/components/auth/TraineeRegisterScreen.tsx`
- `src/components/auth/TraineeRecoveryScreen.tsx`
- `src/components/ui/PrototypeNotice.tsx` (صرفاً برای نمایش نتیجه در پیش‌نمایش؛ در نسخه آینه پس از ورود موفق، کاربر مستقیماً وارد پنل می‌شود).
- `src/App.tsx` (در نسخه فعلی فقط وظیفه سوییچ بین ۵ صفحه احراز هویت را دارد؛ در پروژه اصلی این صفحات زیر روتر یا گارد احراز هویت اصلی قرار می‌گیرند).

---

## ۲. منطق‌هایی که باید از سیستم قبلی نسخه آینه حفظ شوند

هنگام جایگزینی صفحه ورود قدیمی با این طراحی جدید، **منطق‌های زیر از پروژه اصلی نباید تغییر یا بازنویسی شوند**:
1. **مدیریت نشست و توکن‌ها (`Supabase Auth Session`):** نحوه نگهداری Session، رفرش خودکار توکن و `onAuthStateChange`.
2. **کنترل دسترسی بر اساس نقش (RBAC):** تشخیص نقش `coach` در برابر `trainee` از جدول پروفایل‌ها/متادیتای کاربر و هدایت هر نقش به پنل مجاز خودش (و جلوگیری از ورود شاگرد به پنل مربی یا برعکس).
3. **الگوریتم احراز هویت با شماره موبایل:** اگر سیستم قبلی شاگردان را با ایمیل مجازی مبتنی بر شماره موبایل (مثلاً `09123456789@domain`) یا با `phone` در Supabase Auth و جداول مرتبط ثبت و لاگین می‌کند، همان الگوی ساخت شناسه و رمزنگاری حفظ شود.
4. **قوانین امنیت ردیفی (RLS) و تریگرهای پایگاه داده:** تریگرهای ساخت پروفایل خودکار، قوانین خواندن/نوشتن برنامه تمرینی و ارتباط شاگرد با مربی مربوطه.
5. **فرآیند واقعی بازیابی رمز و تأیید مربی:** منطق تولید کد امن سمت سرور (Edge Function / RPC)، اعتبار زمانی، محدودیت تلاش و ثبت وضعیت تأیید مربی در دیتابیس.

---

## ۳. بخش‌هایی که نیاز به اتصال به Supabase دارند

1. **ورود شاگردان (`loginTrainee`):** احراز هویت با موبایل + رمز عبور + بررسی نقش شاگرد و وضعیت فعال بودن عضویت.
2. **ورود مربیان (`loginCoach`):** `supabase.auth.signInWithPassword({ email, password })` + بررسی اینکه حساب واقعاً دارای نقش مربی (`coach`) باشد.
3. **ثبت‌نام و درخواست عضویت شاگرد (`registerTrainee`):** ثبت درخواست جدید همراه با اطلاعات کامل پروفایل ورزشی/فیزیکی شاگرد برای بررسی مربی (و ایجاد حساب کاربری در وضعیت در انتظار یا پس از تأیید مربی، مطابق منطق فعلی نسخه آینه).
4. **بازیابی رمز عبور شاگردان (`requestTraineeRecovery` و `completeTraineeRecovery`):**
   - ثبت درخواست بازیابی در جدول درخواست‌های بازیابی.
   - بررسی وضعیت واقعی درخواست (`pending` / `approved` / `expired` / `rejected`).
   - ارسال کد بازیابی و رمز عبور جدید به سرور برای تغییر واقعی رمز عبور بدون افشای رمز یا کلید ادمین در کلاینت.
5. **پنل مربیان (در نسخه آینه):** نمایش لیست درخواست‌های عضویت (`TraineeMembershipRequestRecord`) و درخواست‌های بازیابی رمز برای تأیید یا رد توسط مربی.

---

## ۴. وضعیت فعلی فرم درخواست عضویت

- **آیا فرم درخواست عضویت به Backend واقعی متصل است؟**  
  **خیر.** در نسخه فعلی، فرم `TraineeRegisterScreen.tsx` داده‌ها را به `mockAuthAdapter.registerTrainee` می‌فرستد و رکورد نتیجه فقط در `localStorage` مرورگر (`fsg_prototype_membership_requests_v1`) و حافظه موقت جاوااسکریپت ذخیره می‌شود تا رابط کاربری و خلاصه پرونده مربی قابل تست باشد.
- **نکته امنیتی مهم درباره رمز عبور:** فیلد رمز عبور در پیش‌نمایش فعلی در `localStorage` ذخیره نمی‌شود. هنگام اتصال به Supabase، رمز عبور باید صرفاً از طریق API امن احراز هویت (`signUp` یا Edge Function اختصاصی) ارسال شود و **هرگز** به عنوان ستون متنی در جدول درخواست عضویت ذخیره نگردد.

---

## ۵. روش اتصال طراحی جدید بدون بازنویسی سیستم احراز هویت قبلی (الگوی Adapter)

تمام صفحات رابط کاربری (`TraineeLoginScreen`، `CoachLoginScreen`، `TraineeRegisterScreen`، `TraineeRecoveryScreen`) به جای تماس مستقیم با `supabase` یا `localStorage`، فقط به پراپ `authService: AuthServiceAdapter` وابسته‌اند.

برای اتصال تمیز به نسخه آینه:
1. سیستم احراز هویت و توابع فعلی نسخه آینه را **دست‌نخورده** نگه دارید.
2. یک فایل پل (Bridge) با نام مثلاً `src/services/mirrorAuthAdapter.ts` بسازید که اینترفیس `AuthServiceAdapter` را پیاده‌سازی کند و در هر متد فقط توابع موجود نسخه آینه را صدا بزند:
   - `loginTrainee` -> فراخوانی تابع ورود شاگرد نسخه آینه با `normalizeIranianMobile(payload.mobile)`
   - `loginCoach` -> فراخوانی تابع ورود مربی نسخه آینه
   - `registerTrainee` -> فراخوانی ثبت‌نام + درج اطلاعات تکمیلی در جدول درخواست عضویت
   - `requestTraineeRecovery` و `completeTraineeRecovery` -> فراخوانی RPC یا Edge Function بازیابی رمز نسخه آینه
3. در روت احراز هویت اپلیکیشن اصلی، کامپوننت‌های پوشه `src/components/auth/*` را رندر کرده و `mirrorAuthAdapter` را به جای `mockAuthAdapter` پاس دهید.
4. تنها تغییرات کوچک موردنیاز در UI هنگام اتصال:
   - جایگزینی نمایش `PrototypeNotice` در صفحه ورود با کال‌بک موفقیت (`onLoginSuccess`) که کاربر را به داشبورد اصلی ببرد.
   - حذف کد آزمایشی `'4829'` و دکمه «مشاهده وضعیت پس از تأیید مربی (پیش‌نمایش)» از `TraineeRecoveryScreen.tsx` و دریافت وضعیت/نتیجه از Backend.

---

## ۶. جدول‌ها، APIها و قراردادهای موردنیاز برای اتصال نهایی به Supabase

### الف) متغیرهای محیطی سمت کلاینت (بدون قرار دادن در ZIP یا Git)
- `VITE_SUPABASE_URL`
- `VITE_SUPABASE_ANON_KEY`
*(تذکر امنیتی: کلید `SUPABASE_SERVICE_ROLE_KEY` فقط باید در Supabase Edge Functions یا سرور امن نگهداری شود و هرگز در کد فرانت‌اند یا فایل‌های `.env` سمت کلاینت قرار نگیرد.)*

### ب) ساختار پیشنهادی جدول درخواست عضویت (`trainee_membership_requests`)
برای نگهداری کامل اطلاعات فرم جدید درخواست عضویت جهت نمایش در پنل مربی:

| ستون | نوع پیشنهادی | توضیح |
| --- | --- | --- |
| `id` | `uuid` (PK) | شناسه یکتای درخواست |
| `request_code` | `text` (Unique) | کد خوانای درخواست (مشابه `FSG-REQ-...`) |
| `user_id` | `uuid` (Nullable, FK) | ارجاع به `auth.users.id` در صورت ثبت همزمان حساب |
| `coach_id` | `uuid` (Nullable, FK) | مربی هدف یا تخصیص‌یافته |
| `status` | `text` | `'pending_coach_review'` \| `'approved'` \| `'rejected'` |
| `full_name` | `text` (NOT NULL) | نام و نام خانوادگی شاگرد |
| `mobile` | `text` (NOT NULL) | شماره موبایل نرمال‌سازی‌شده (`09xxxxxxxxx`) |
| `age` | `smallint` (NOT NULL) | سن (۱۲ تا ۹۰) |
| `height_cm` | `numeric(5,1)` (NOT NULL) | قد به سانتی‌متر |
| `weight_kg` | `numeric(5,1)` (NOT NULL) | وزن فعلی به کیلوگرم |
| `training_goal` | `text` (NOT NULL) | یکی از ۵ هدف تمرینی تعریف‌شده |
| `training_experience` | `text` (NOT NULL) | یکی از ۴ سطح سابقه تمرینی |
| `preferred_days` | `text[]` (NOT NULL) | آرایه روزهای انتخابی هفته |
| `preferred_time_slot` | `text` (NOT NULL) | `'صبح'` \| `'ظهر'` \| `'عصر'` \| `'شب'` |
| `custom_time_range` | `text` (Nullable) | بازه زمانی دلخواه شاگرد |
| `notes` | `text` (Nullable) | توضیحات تکمیلی و سابقه آسیب‌دیدگی |
| `created_at` | `timestamptz` | زمان ثبت درخواست |
| `reviewed_at` | `timestamptz` (Nullable) | زمان بررسی توسط مربی |

### ج) APIها / RPC / Edge Functions موردنیاز
1. **ثبت درخواست عضویت (`submit-membership-request` یا `signUp` + `insert`):**
   - ورودی: تمام فیلدهای `TraineeRegisterPayload` (بدون ذخیره رمز عبور متنی در جدول عمومی).
   - خروجی: `TraineeMembershipRequestRecord` با `requestId` واقعی از دیتابیس.
2. **ثبت و بررسی وضعیت بازیابی رمز (`request-trainee-recovery` / `get-recovery-status`):**
   - ورودی: شماره موبایل نرمال‌سازی‌شده.
   - خروجی: `{ status: 'pending' | 'approved' | 'expired' | 'rejected', expiresAt?: string, message: string }` — **توجه:** در وضعیت `'pending'` هیچ کد بازیابی نباید توسط API برگردانده شود.
   - در صورت نیاز به حفظ دقیق جریان نمایش کد پس از تأیید مربی، کد بازیابی (یا توکن یک‌بارمصرف) فقط زمانی صادر و نمایش داده شود که درخواست واقعاً در دیتابیس توسط مربی تأیید شده باشد و دارای زمان انقضای محدود و یک‌بارمصرف باشد.
3. **نهایی‌سازی تغییر رمز (`complete-trainee-recovery` Edge Function با Service Role در سرور):**
   - ورودی پیشنهادی در اتصال نهایی: `{ mobile, recoveryCode, newPassword }` (با افزودن `recoveryCode` به `RecoveryResetPayload` در `src/types/auth.ts`).
   - سرور هش کد بازیابی، انقضا، تطابق شماره موبایل و وضعیت `approved` را بررسی کرده و رمز عبور کاربر را در `auth.users` به‌روزرسانی و درخواست را مصرف‌شده (`used`) ثبت می‌کند.
4. **قوانین RLS پیشنهادی:**
   - **شاگرد (یا درخواست ثبت‌نام):** فقط اجازه ثبت درخواست جدید و مشاهده وضعیت درخواست متعلق به خودش؛ عدم دسترسی به لیست سایر شاگردان.
   - **مربی احراز هویت‌شده (`role = 'coach'`):** دسترسی مشاهده و تغییر وضعیت (`approved` / `rejected`) درخواست‌های عضویت و بازیابی مربوط به باشگاه/شاگردان خود.
