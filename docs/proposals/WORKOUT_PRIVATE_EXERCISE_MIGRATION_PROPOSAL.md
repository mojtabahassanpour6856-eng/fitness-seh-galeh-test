# پیشنهاد مرحله پانزدهم: پشتیبانی امن از حرکات اختصاصی مربی در برنامه شاگرد

**وضعیت: فقط پیشنهاد و طرح بازبینی — اجرا نشده است**  
**مخزن:** `fitness-seh-galeh-test`  
**شاخه:** `proposal/workout-private-exercise-v2`  
**پروژه Supabase آزمایشی:** `udptdznbvewkublvzmtm`

> این سند مجوز اجرای SQL نیست. هیچ DDL، migration، تغییر مجوز، یا عملیات داده‌ای در Supabase اجرا نشده است. Production خارج از محدوده است.

## 1. یافته‌های تأییدشده از دیتابیس

تعریف واقعی توابع با `pg_get_functiondef` خوانده شد:

- `public.experimental_workout_snapshot(p_trainee_id uuid) returns jsonb`
- `public.experimental_save_trainee_workout(p_trainee_id uuid, p_expected_plan_id bigint, p_expected_fingerprint text, p_plan jsonb, p_exercises jsonb) returns jsonb`
- `public.save_trainee_workout_plan_atomic(p_plan_id bigint, p_plan jsonb, p_exercises jsonb) returns jsonb`

هر سه در حال حاضر `SECURITY DEFINER` و دارای search_path محدودشده هستند. ACL فعلی هر سه فقط `postgres` و `service_role` را در EXECUTE دارد؛ بنابراین نشست عادی `authenticated` نمی‌تواند wrapperها را فراخوانی کند. دو تابع experimental در بدنه خود `auth.uid()`، `private.is_coach()` و `private.can_access_trainee(p_trainee_id)` را کنترل می‌کنند.

تابع ذخیره اتمی فعلی:
- شناسه شاگرد را از `p_plan.trainee_id` می‌گیرد و دسترسی مربی را کنترل می‌کند.
- فهرست حرکت‌ها را در همان تراکنش جایگزین می‌کند.
- در حال حاضر برای هر حرکت `exercise_id` عمومی اجباری است و `trainer_exercise_id` را نمی‌شناسد.
- فیلدهای فعلی ذخیره‌شده شامل sets، reps، rest_seconds، notes، sort_order، training_system، group_key، training_day و is_completed هستند.

ساختار تأییدشده:
- `trainee_workout_plans.trainee_id` از نوع UUID و FK به `trainees(id)`.
- `trainee_workout_exercises.exercise_id` از نوع bigint و NOT NULL با FK به `exercises(id)`.
- `trainer_exercises.id` از نوع bigint؛ `coach_user_id` از نوع UUID و FK به `auth.users(id)`.
- فیلدهای منبع اختصاصی شامل `name`, `target_muscle`, `equipment`, و `coach_note` هستند.
- ستون tempo در جدول حرکت‌های برنامه وجود ندارد.
- RLS فعلی برای trainer_exercises مالکیت را با `coach_user_id = auth.uid()` و `private.is_coach()` کنترل می‌کند. سیاست‌های برنامه شاگرد نیز دسترسی شاگرد/مربی را از طریق `private.can_access_trainee` محدود می‌کنند.

## 2. طرح تغییر ساختار — پیش‌نویس غیرقابل اجرا تا زمان تأیید

پس از بررسی شمارش داده‌ها و قیود در زمان اجرای واقعی، طرح پیشنهادی:

```sql
begin;

alter table public.trainee_workout_exercises
  alter column exercise_id drop not null;

alter table public.trainee_workout_exercises
  add column trainer_exercise_id bigint,
  add column exercise_name_snapshot text,
  add column target_muscle_snapshot text,
  add column equipment_snapshot text;

alter table public.trainee_workout_exercises
  add constraint trainee_workout_exercises_trainer_exercise_id_fkey
  foreign key (trainer_exercise_id)
  references public.trainer_exercises(id)
  on delete restrict;

alter table public.trainee_workout_exercises
  add constraint trainee_workout_exercises_exactly_one_source_check
  check (num_nonnulls(exercise_id, trainer_exercise_id) = 1);

create index trainee_workout_exercises_trainer_exercise_id_idx
  on public.trainee_workout_exercises(trainer_exercise_id)
  where trainer_exercise_id is not null;

commit;
```

این قطعه صرفاً پیش‌نویس است. قبل از اجرا باید روی نسخه پشتیبان/محیط خالی آزمایش شود؛ همچنین بررسی شود که تمام ردیف‌های فعلی `exercise_id` معتبرند و هیچ constraint یا trigger خارج از ممیزی حاضر به تغییر وابسته نیست. افزودن FK با RESTRICT عمدی است: حذف حرکت اختصاصی که در برنامه استفاده شده باید رد شود تا تاریخچه برنامه شکسته نشود.

## 3. قرارداد تابع ذخیره نسخه ۲

تابع جدید `public.save_trainee_workout_plan_atomic_v2(p_plan_id bigint, p_plan jsonb, p_exercises jsonb)` پیشنهاد می‌شود؛ تابع فعلی حذف یا بازنویسی نشود.

الزامات پیاده‌سازی نسخه ۲:

1. تمام اعتبارسنجی‌های تابع فعلی حفظ شود: احراز هویت، coach بودن، دسترسی به همان شاگرد، عنوان برنامه، تاریخ معتبر، حداکثر ۱۲۰ حرکت و جایگزینی اتمی فهرست.
2. هر آیتم دقیقاً یکی از `exercise_id` یا `trainer_exercise_id` را داشته باشد؛ مقدار صفر/خالی یا ارسال هر دو رد شود.
3. برای `exercise_id`: ردیف عمومی `exercises` خوانده و FK عمومی استفاده شود.
4. برای `trainer_exercise_id`: ردیف از `trainer_exercises` با شرط `id = supplied_id AND coach_user_id = auth.uid()` و کنترل `private.is_coach()` خوانده شود. وجود شناسه به‌تنهایی مجوز نیست.
5. مقادیر snapshot فقط از رکورد دیتابیس ساخته شوند؛ هرگز از نام/عضله/تجهیزات ارسالی مرورگر اعتماد نشود.
6. `coach_note` هرگز در snapshot، برنامه شاگرد یا خروجی قابل مشاهده شاگرد قرار نگیرد.
7. فیلد `notes` مربوط به خود آیتم برنامه از payload برنامه‌ساز قابل ذخیره باشد، اما با `coach_note` منبع حرکت اختصاصی اشتباه نشود.
8. تابع نسخه ۲ جایگزین کامل حرکت‌ها را داخل یک تراکنش انجام دهد؛ هر خطا باید درج/حذف/به‌روزرسانی‌های همان فراخوانی را rollback کند.
9. تابع wrapper فعلی `experimental_save_trainee_workout` در نسخه بعدی به نسخه ۲ وصل شود، پس از آنکه تعریف و رفتار wrapper کامل بازبینی شد. تابع snapshot باید source ID و snapshot fields را بازگرداند تا fingerprint شامل هر دو نوع منبع شود.
10. نام حرکت عمومی نیز بهتر است به snapshot تبدیل شود تا اگر عنوان کتابخانه بعداً عوض شد، نسخه برنامه قبلی برای شاگرد قابل فهم بماند.

## 4. مجوزهای RPC پیشنهادی

در وضعیت فعلی هیچ EXECUTE برای `authenticated` وجود ندارد. پس از تکمیل نسخه ۲ و تست بدنه، تنها wrapperهای لازم برای اپ باید قابل اجرا شوند؛ تابع داخلی ذخیره اتمی همچنان برای `authenticated` غیرقابل اجرا باقی بماند.

طرح مجوز (فقط بعد از بازبینی نهایی تابع و تأیید کاربر):

```sql
revoke all on function public.experimental_workout_snapshot(uuid) from public, anon;
revoke all on function public.experimental_save_trainee_workout(uuid, bigint, text, jsonb, jsonb) from public, anon;

grant execute on function public.experimental_workout_snapshot(uuid) to authenticated;
grant execute on function public.experimental_save_trainee_workout(uuid, bigint, text, jsonb, jsonb) to authenticated;

revoke all on function public.save_trainee_workout_plan_atomic(bigint, jsonb, jsonb) from public, anon, authenticated;
```

نکته امنیتی: wrapperهای فعلی SECURITY DEFINER هستند؛ بازکردن EXECUTE فقط زمانی قابل قبول است که کنترل‌های درون تابع و تمام مسیرهای فراخوانی مجدداً بررسی شوند. از `SECURITY DEFINER` برای توابع جدید به‌صورت پیش‌فرض استفاده نشود. اگر برای دسترسی محدود به عملیات چندجدولی ضرورت داشت، سطح دسترسی، مالک تابع، search_path ثابت، کنترل صریح `auth.uid()` و عدم افشای تابع داخلی باید مستند و ممیزی شود. از اتکا به user_metadata برای مجوزدهی استفاده نشود.

## 5. snapshot و مشاهده شاگرد

خروجی snapshot برای شاگرد باید فقط شامل داده‌های لازم برای اجرای برنامه باشد:
- source type و source ID
- نام حرکت snapshot
- عضله هدف snapshot
- تجهیزات snapshot
- ست، تکرار، استراحت، ترتیب، سیستم تمرینی، روز و یادداشت اختصاصی همان آیتم

موارد ممنوع در خروجی شاگرد:
- `trainer_exercises.coach_note`
- شناسه/اطلاعات مربی دیگر
- هر داده متعلق به برنامه شاگرد دیگر

RLS موجود روی برنامه‌ها باید حفظ شود؛ به‌روزرسانی policy بدون نیاز و بدون تست مستقل انجام نشود.

## 6. تست‌های امنیتی و سازگاری الزامی

این‌ها موارد آزمون هستند، نه تست اجراشده. اجرای آنها باید در پروژه تست ایزوله و با دو حساب مربی آزمایشی و حداقل دو شاگرد آزمایشی انجام شود.

| # | آزمون | نتیجه مورد انتظار |
|---|---|---|
| 1 | فراخوانی هر wrapper با نقش anon | رد دسترسی |
| 2 | مربی authenticated با JWT خودش و شاگرد مجاز | موفق |
| 3 | مربی دوم شناسه حرکت اختصاصی مربی اول را ارسال کند | رد دسترسی |
| 4 | مربی برای شاگرد نامرتبط درخواست ذخیره/خواندن کند | رد دسترسی |
| 5 | هر دو source ID تهی، یا هر دو پر باشند | رد به‌علت exactly-one |
| 6 | trainer_exercise_id به‌جای exercise_id یا برعکس جعل/جابجا شود | رد؛ هیچ تبدیل ضمنی شناسه انجام نشود |
| 7 | نام/عضله/تجهیزات جعلی از کلاینت و coach_note محرمانه ارسال شود | snapshot از DB ساخته شود و coach_note به شاگرد نرسد |
| 8 | حذف trainer_exercise دارای استفاده در برنامه | FK با ON DELETE RESTRICT حذف را رد کند |
| 9 | خطا در حرکت شماره n پس از حذف/درج‌های قبلی | کل عملیات rollback شود و برنامه قبلی دست‌نخورده بماند |
| 10 | برنامه‌های قدیمی با exercise_id عمومی | همچنان خوانده و ذخیره شوند |
| 11 | شاگرد فقط برنامه خودش را بخواند | برنامه شاگرد دیگر قابل مشاهده نباشد |
| 12 | ارسال tempo قبل از وجود ستون و پشتیبانی نسخه RPC | نادیده‌گرفتن یا رد روشن؛ هرگز وانمود به ذخیره نشود |

تست‌های 2 تا 4 باید با JWT واقعی نقش‌ها و حساب‌های آزمایشی انجام شوند؛ تغییر دستی `request.jwt.claim.sub` در یک SQL ساده به‌تنهایی جای تست واقعی API/RLS را نمی‌گیرد. تست rollback باید در تراکنش تستی با داده ساختگی انجام شود و بعد از تست rollback شود.

## 7. ترتیب اجرای امن پس از تأیید

1. گرفتن backup/اطمینان از امکان بازیابی محیط آزمایشی.
2. اجرای preflight فقط‌خواندنی برای شمارش ردیف‌ها، مقادیر NULL، orphanها و نام دقیق تمام قیود/triggerها.
3. ساخت migration نسخه‌دار فقط در مخزن آزمایشی.
4. بازبینی SQL و بدنه کامل RPC نسخه ۲.
5. اجرای migration فقط روی Supabase آزمایشی پس از تأیید صریح.
6. اجرای تست‌های جدول بالا با دو مربی و دو شاگرد آزمایشی.
7. بررسی خروجی شاگرد و snapshot، سپس اتصال برنامه‌ساز به RPC جدید.
8. تا زمان تأیید جداگانه، هیچ انتقالی به production انجام نشود.

## 8. محدودیت‌های باقی‌مانده

- این ممیزی تعریف توابع و ستون‌ها/قیود/RLS فعلی را خوانده است؛ هنوز تست end-to-end با دو حساب واقعی اجرا نشده.
- وجود ستون tempo تأیید نشده و در فهرست ستون‌های فعلی وجود ندارد.
- قبل از اجرای واقعی باید وابستگی‌های trigger، view و کد کلاینت به `exercise_id NOT NULL` جست‌وجو شوند.
- این سند migration اجرایی نیست و نباید مستقیماً در محیط production یا pipeline خودکار اعمال شود.

**وضعیت نهایی این مرحله:** فقط سند پیشنهاد در شاخه مستقل مخزن آزمایشی ایجاد می‌شود؛ هیچ SQL تغییردهنده‌ای به Supabase ارسال نشده و هیچ داده شاگردی تغییر نکرده است.
