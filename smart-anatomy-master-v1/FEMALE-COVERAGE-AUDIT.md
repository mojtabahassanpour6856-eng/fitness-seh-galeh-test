# ممیزی پوشش واقعی اطلس زن — Smart Anatomy Master V1

تاریخ ممیزی: 2026-12-01  
منبع manifest بررسی‌شده: `slorksmo/Human-Atlas/public/models/atlas-female.json`  
نسخه‌ای که خود manifest اعلام می‌کند: `Human Reference Atlas female v1.10`

## نتیجه قطعی از روی manifest

- تعداد کل ساختارهای manifest: **1,220**
- تعداد مش‌های دارای `system = donor-muscle`: **76**
- تعداد ساختارهای عضلانی نام‌گذاری‌شده: **38 گروه دوطرفه**
- chunkهای مورد استفاده مش‌های عضلانی: **female-13.bin** و **female-14.bin**
- پوشش عضلانی این manifest عمدتاً لگن، ران و ساق است؛ این داده، اطلس کامل عضلات زن نیست.
- manifest شامل ساختار `Skin` و سایر ساختارهای سطح بدن برای bounds کادر است، اما وجود Skin به معنی وجود مش عضلات بالاتنه نیست.

## موجودی واقعی ۳۸ گروه دوطرفه

| گروه عضلانی | وضعیت در manifest |
|---|---|
| Adductor brevis | چپ و راست |
| Adductor longus | چپ و راست |
| Adductor magnus | چپ و راست |
| Biceps femoris (long/short) | چپ و راست |
| Gastrocnemius (medial/lateral) | چپ و راست |
| Gracilis | چپ و راست |
| Plantaris | چپ و راست |
| Popliteus | چپ و راست |
| Rectus femoris | چپ و راست |
| Sartorius | چپ و راست |
| Semimembranosus | چپ و راست |
| Semitendinosus | چپ و راست |
| Vastus intermedius | چپ و راست |
| Vastus lateralis | چپ و راست |
| Vastus medialis | چپ و راست |
| Extensor digitorum longus | چپ و راست |
| Extensor hallucis longus | چپ و راست |
| Flexor digitorum longus | چپ و راست |
| Flexor hallucis longus | چپ و راست |
| Peroneus longus | چپ و راست |
| Soleus | چپ و راست |
| Tibialis anterior | چپ و راست |
| Tibialis posterior | چپ و راست |
| Gluteus maximus | چپ و راست |
| Gluteus medius | چپ و راست |
| Gluteus minimus | چپ و راست |
| Iliacus | چپ و راست |
| Inferior gemellus | چپ و راست |
| Obturator externus | چپ و راست |
| Obturator internus | چپ و راست |
| Pectineus | چپ و راست |
| Piriformis | چپ و راست |
| Psoas major | چپ و راست |
| Quadratus femoris | چپ و راست |
| Superior gemellus | چپ و راست |
| Tensor fasciae latae | چپ و راست |

> نام‌گذاری چند ساختار در سمت راست و چپ دقیقاً یکسان نیست (برای نمونه Biceps femoris و برخی concept IDها). نگاشت برنامه باید بر اساس شناسه و مفهوم منبع انجام شود، نه صرفاً مقایسه رشته نام.

## اثر این یافته بر چهار نمای نهایی

1. **زن جلو و زن پشت را نمی‌توان با این منبع به‌عنوان آناتومی کامل بدن تحویل داد.** خروجی حاصل از این manifest فقط نواحی عضلانی موجود در آن را پوشش خواهد داد.
2. بالاتنه زن، از جمله سینه، شانه، بازو، ساعد و بخش عمده عضلات تنه، در این ۷۶ مش تأمین نمی‌شود.
3. برخی مش‌ها عمقی‌اند. projection مستقیم از جلو/پشت به‌تنهایی برای قابل‌انتخاب‌کردن صحیح همه عضلات عمقی کافی نیست؛ باید عمق/لایه در metadata و UI حفظ شود.
4. عضلاتی که در اطلس زن وجود ندارند نباید با هندسه مردانه mirror شده و به‌عنوان داده مرجع زن معرفی شوند.
5. برای تکمیل زن باید منبع مستقل معتبر دیگری پیدا و پوشش هر عضله جداگانه راستی‌آزمایی شود. تا آن زمان نواحی فاقد هندسه باید صریحاً «در حال تکمیل» باقی بمانند.

## محدودیت اجرایی این مرحله

manifest زن قابل دریافت و تحلیل بود؛ اما محتوای باینری chunkها از مسیر اتصال فعلی قابل دریافت نبود (پاسخ فایل باینری بدون payload بود). بنابراین:
- هیچ mesh واقعی در این مرحله decode نشده است.
- تعداد vertex/face و bounding box باینری‌ها مستقلاً کنترل نشده است.
- هیچ SVG واقعی از این ۷۶ مش تولید یا تأیید نشده است.

## تصمیم

این گزارش مبنای کنترل کیفیت منبع زن است. pipeline باید نسخه منبع را از metadata خود manifest بخواند و وضعیت پوشش را «پایین‌تنه/لگن، جزئی» ثبت کند؛ نه «بدن کامل زن». هیچ تغییری در صفحه فعال، فایل‌های شاگردان، Supabase یا برنامه اصلی انجام نشده است.
