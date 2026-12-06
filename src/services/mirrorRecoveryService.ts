import {normalizeDigits, normalizeIranianMobile} from '../utils/validation';

const CLAIM_KEY = 'seh_trainee_recovery_claim_v1';
const FUNCTION_NAME = 'trainee-password-recovery-preauth';

type RecoveryClaim = {
  request_id: string;
  claim_token: string;
  phone: string;
};

type SupabaseFunctionResult<T> = {data: T | null; error: unknown | null};
type SupabaseFunctionsClient = {
  invoke<T = Record<string, unknown>>(
    name: string,
    options: {body: Record<string, unknown>}
  ): Promise<SupabaseFunctionResult<T>>;
};
type RecoveryHostWindow = Window & {
  AUTH_SUPABASE?: {functions?: SupabaseFunctionsClient};
};

export type RecoveryRequestResult = {
  message: string;
  requestId: string;
};

export type RecoveryCodeResult = {
  code: string;
  expiresAt?: string;
};

function getFunctionsClient(): SupabaseFunctionsClient {
  const client = (window as RecoveryHostWindow).AUTH_SUPABASE?.functions;
  if (!client?.invoke) {
    throw new Error('ارتباط با سامانه بازیابی آماده نیست؛ صفحه را تازه‌سازی کنید.');
  }
  return client;
}

function toE164IranianMobile(input: string): string {
  const normalized = normalizeIranianMobile(normalizeDigits(input));
  if (!/^09\d{9}$/.test(normalized)) {
    throw new Error('شماره موبایل معتبر نیست؛ مانند 09121234567 وارد کنید.');
  }
  return `+98${normalized.slice(1)}`;
}

function encodeBase64Url(bytes: Uint8Array): string {
  let binary = '';
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/g, '');
}

function readClaim(): RecoveryClaim | null {
  try {
    const value = JSON.parse(sessionStorage.getItem(CLAIM_KEY) || 'null') as unknown;
    if (!value || typeof value !== 'object') return null;
    const claim = value as Partial<RecoveryClaim>;
    if (
      typeof claim.request_id !== 'string' ||
      typeof claim.claim_token !== 'string' ||
      typeof claim.phone !== 'string'
    ) return null;
    return claim as RecoveryClaim;
  } catch {
    return null;
  }
}

function getOrCreateClaim(phone: string): RecoveryClaim {
  const current = readClaim();
  if (current?.phone === phone) return current;

  if (!globalThis.crypto?.getRandomValues || !globalThis.crypto?.randomUUID) {
    throw new Error('مرورگر شما از ساخت امن درخواست بازیابی پشتیبانی نمی‌کند.');
  }
  const random = crypto.getRandomValues(new Uint8Array(32));
  const claim: RecoveryClaim = {
    request_id: crypto.randomUUID(),
    claim_token: encodeBase64Url(random),
    phone,
  };
  // The claim is intentionally session-scoped and never placed in localStorage or a URL.
  sessionStorage.setItem(CLAIM_KEY, JSON.stringify(claim));
  return claim;
}

async function invoke<T>(body: Record<string, unknown>): Promise<T> {
  const {data, error} = await getFunctionsClient().invoke<T>(FUNCTION_NAME, {body});
  if (error) throw error;
  if (!data || (typeof data === 'object' && data !== null && 'error' in data && Boolean((data as {error?: unknown}).error))) {
    const message = data && typeof data === 'object' && data !== null && 'error' in data
      ? String((data as {error?: unknown}).error)
      : 'پاسخی از سرویس بازیابی دریافت نشد.';
    throw new Error(message);
  }
  return data;
}

/** Uses the existing same-browser, coach-approved, no-SMS recovery Edge Function. */
export const mirrorRecoveryService = {
  async request(mobile: string): Promise<RecoveryRequestResult> {
    const phone = toE164IranianMobile(mobile);
    const claim = getOrCreateClaim(phone);
    const result = await invoke<{message?: string}>({
      action: 'request',
      phone,
      request_id: claim.request_id,
      claim_token: claim.claim_token,
    });
    return {
      requestId: claim.request_id,
      message: result.message || 'درخواست ثبت شد؛ پس از بررسی مربی، کد را از همین مرورگر دریافت کنید.',
    };
  },

  async fetchApprovedCode(mobile: string): Promise<RecoveryCodeResult> {
    const phone = toE164IranianMobile(mobile);
    const claim = readClaim();
    if (!claim || claim.phone !== phone) {
      throw new Error('درخواست بازیابی این مرورگر پیدا نشد؛ ابتدا درخواست را دوباره ثبت کنید.');
    }
    const result = await invoke<{code?: string; expires_at?: string}>({
      action: 'code',
      request_id: claim.request_id,
      claim_token: claim.claim_token,
    });
    const code = normalizeDigits(String(result.code || '')).trim();
    if (!/^\d{4}$/.test(code)) {
      throw new Error('کد معتبر از سرویس دریافت نشد؛ دوباره وضعیت تأیید را بررسی کنید.');
    }
    return {code, expiresAt: result.expires_at};
  },

  async resetPassword(mobile: string, codeInput: string, newPassword: string): Promise<void> {
    const phone = toE164IranianMobile(mobile);
    const claim = readClaim();
    if (!claim || claim.phone !== phone) {
      throw new Error('درخواست بازیابی این مرورگر پیدا نشد؛ دوباره درخواست ثبت کنید.');
    }
    const code = normalizeDigits(codeInput).replace(/\s+/g, '');
    if (!/^\d{4}$/.test(code)) throw new Error('کد بازیابی باید دقیقاً ۴ رقم باشد.');
    if (newPassword.length < 8 || newPassword.length > 128) {
      throw new Error('رمز جدید باید بین ۸ تا ۱۲۸ کاراکتر باشد.');
    }

    // Do not auto-retry: the server may have completed a reset even if the client lost the response.
    await invoke<{message?: string}>({
      action: 'reset',
      request_id: claim.request_id,
      claim_token: claim.claim_token,
      code,
      new_password: newPassword,
    });
    sessionStorage.removeItem(CLAIM_KEY);
  },
};
