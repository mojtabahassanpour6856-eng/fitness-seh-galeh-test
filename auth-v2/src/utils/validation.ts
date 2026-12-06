export function normalizeDigits(input:string):string{return input.replace(/[۰-۹]/g,d=>String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d))).replace(/[٠-٩]/g,d=>String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)));}
export function normalizeIranianMobile(input:string):string{const x=normalizeDigits(input).replace(/[\s\-().]/g,'');if(x.startsWith('+98'))return '0'+x.slice(3);if(x.startsWith('0098'))return '0'+x.slice(4);if(x.startsWith('98')&&x.length===12)return '0'+x.slice(2);if(x.startsWith('9')&&x.length===10)return '0'+x;return x;}
export function validateIranianMobile(input:string):string|null{return /^09\d{9}$/.test(normalizeIranianMobile(input.trim()))?null:'شماره موبایل معتبر نیست (مثال: 09123456789).';}
export function validatePassword(input:string,min=6):string|null{return !input?'لطفاً رمز عبور را وارد کنید.':input.length<min?'رمز عبور باید حداقل '+min+' کاراکتر باشد.':null;}
export function validateConfirmPassword(a:string,b:string):string|null{return !b?'لطفاً تکرار رمز عبور را وارد کنید.':a!==b?'رمز عبور و تکرار آن مطابقت ندارند.':null;}
export function validateRecoveryCode(input:string):string|null{return /^\d{4}$/.test(normalizeDigits(input).replace(/\s/g,''))?null:'کد بازیابی باید دقیقاً ۴ رقم باشد.';}
