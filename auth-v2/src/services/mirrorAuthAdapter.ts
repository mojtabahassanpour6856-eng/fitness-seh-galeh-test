import type {AuthServiceAdapter, CoachLoginPayload, TraineeLoginPayload} from '../types/auth';
import {normalizeDigits, normalizeIranianMobile} from '../utils/validation';

type SupabaseResult<T> = {data: T; error: {message?: string} | null};
type AuthUser = {id: string; email?: string | null};
type RegisterPayload = import('../types/auth').TraineeRegisterPayload;
type AuthWindow = Window & {
  AUTH_SUPABASE?: {
    functions?: { invoke: (name: string, options: {body: Record<string, unknown>}) => Promise<SupabaseResult<any>> };
    auth?: {
      setSession: (tokens: {access_token: string; refresh_token: string}) => Promise<SupabaseResult<unknown>>;
      getSession: () => Promise<SupabaseResult<{session?: {user?: AuthUser} | null}>>;
    };
  };
  sehTraineeSignInWithPassword?: (phone: string, password: string) => Promise<SupabaseResult<{user: AuthUser; session: {access_token: string; refresh_token: string}}>>;
  finishLogin?: (user: AuthUser) => Promise<unknown> | unknown;
  __sehCoachLoginDiagnostics?: {stage?: string; lastError?: string};
};

function host(): AuthWindow {
  if (typeof window === 'undefined') throw new Error('محیط ورود برنامه اصلی در دسترس نیست.');
  return window as AuthWindow;
}

function assertDashboardVisible(role: 'coach' | 'trainee') {
  const authScreen = document.getElementById('authScreen');
  const style = authScreen ? getComputedStyle(authScreen) : null;
  const isHidden = !authScreen || style?.display === 'none' || authScreen.hidden;
  if (!isHidden || document.body.classList.contains('locked')) {
    throw new Error(role === 'coach'
      ? 'ورود مربی تأیید شد اما انتقال به پنل کامل نشد. صفحه را تازه‌سازی کنید.'
      : 'ورود انجام شد اما تکمیل پروفایل و انتقال به پنل شاگرد کامل نشد.');
  }
}

async function waitForTraineeServices(w: AuthWindow): Promise<void> {
  // The legacy host publishes its trainee auth helpers from inline scripts.
  // Wait briefly for those scripts to finish before reporting a missing service.
  const deadline = Date.now() + 12000;
  while (Date.now() < deadline) {
    if (w.AUTH_SUPABASE?.auth?.setSession &&
        typeof w.sehTraineeSignInWithPassword === 'function' &&
        typeof w.finishLogin === 'function') return;
    await new Promise(resolve => window.setTimeout(resolve, 200));
  }
  const missing = [
    !w.AUTH_SUPABASE?.auth?.setSession ? 'اتصال امن' : '',
    typeof w.sehTraineeSignInWithPassword !== 'function' ? 'احراز هویت شماره و رمز' : '',
    typeof w.finishLogin !== 'function' ? 'تکمیل ورود و پروفایل' : '',
  ].filter(Boolean).join('، ');
  throw new Error('بخش‌های لازم ورود شاگرد بارگذاری نشدند: ' + missing + '. صفحه را تازه‌سازی کنید.');
}

async function loginTrainee({mobile, password}: TraineeLoginPayload): Promise<void> {
  const w = host();
  await waitForTraineeServices(w);

  const auth = w.AUTH_SUPABASE?.auth;
  const signIn = w.sehTraineeSignInWithPassword;
  const finishLogin = w.finishLogin;
  if (!auth || typeof signIn !== 'function' || typeof finishLogin !== 'function') {
    throw new Error('سرویس ورود شاگرد پس از انتظار آماده نشد؛ صفحه را تازه‌سازی کنید.');
  }

  const phone = normalizeIranianMobile(normalizeDigits(mobile));
  const signed = await signIn(phone, password);
  if (signed.error) {
    const rawMessage = String(signed.error.message || '').trim();
    const normalizedMessage = rawMessage.toLowerCase().replace(/[_-]+/g, ' ');
    if (normalizedMessage.includes('invalid login credentials') ||
        normalizedMessage.includes('invalid credentials')) {
      throw new Error('شماره موبایل یا رمز عبور اشتباه است. لطفاً اطلاعات را بررسی کنید؛ اگر رمزتان را تازه بازیابی کرده‌اید، با رمز جدید وارد شوید.');
    }
    throw new Error(rawMessage || 'ورود ناموفق بود. لطفاً دوباره تلاش کنید.');
  }
  const user = signed.data?.user;
  const session = signed.data?.session;
  if (!user?.id || !session?.access_token || !session?.refresh_token) {
    throw new Error('ورود انجام شد اما نشست امن شاگرد دریافت نشد.');
  }

  const saved = await auth.setSession({
    access_token: session.access_token,
    refresh_token: session.refresh_token,
  });
  if (saved.error) throw new Error(saved.error.message || 'ذخیره نشست ورود شاگرد ناموفق بود.');

  const verified = await auth.getSession();
  if (verified.error || verified.data?.session?.user?.id !== user.id) {
    throw new Error('نشست ورود شاگرد تأیید نشد؛ دوباره تلاش کنید.');
  }

  await finishLogin(user);
  assertDashboardVisible('trainee');
}

async function loginCoach({email, password}: CoachLoginPayload): Promise<void> {
  const w = host();
  const emailInput = document.getElementById('loginEmail') as HTMLInputElement | null;
  const passwordInput = document.getElementById('loginPassword') as HTMLInputElement | null;
  const legacyButton = document.querySelector('#coachLoginBox button') as HTMLButtonElement | null;
  if (!emailInput || !passwordInput || !legacyButton) {
    throw new Error('درگاه اصلی ورود مربی در صفحه پیدا نشد.');
  }

  // Route through the existing V22 click owner; do not duplicate its auth logic.
  emailInput.value = normalizeDigits(email).trim().toLowerCase();
  passwordInput.value = password;
  const diagnostics = w.__sehCoachLoginDiagnostics;
  if (diagnostics) { diagnostics.stage = 'ready'; diagnostics.lastError = undefined; }

  await new Promise<void>((resolve, reject) => {
    let settled = false;
    const finish = (error?: Error) => {
      if (settled) return;
      settled = true;
      window.removeEventListener('seh:coach-login-complete', onSuccess);
      window.clearInterval(poll);
      window.clearTimeout(timeout);
      error ? reject(error) : resolve();
    };
    const onSuccess = () => finish();
    window.addEventListener('seh:coach-login-complete', onSuccess, {once: true});
    const poll = window.setInterval(() => {
      if (diagnostics?.stage === 'error') {
        finish(new Error(diagnostics.lastError || 'ورود مربی ناموفق بود.'));
      }
    }, 150);
    const timeout = window.setTimeout(() => finish(new Error('پاسخ درگاه ورود مربی دریافت نشد؛ دوباره تلاش کنید.')), 25000);
    legacyButton.click();
  });
  assertDashboardVisible('coach');
}

// Registration remains blocked until the real legacy membership-request contract is mapped.
export const mirrorAuthAdapter: AuthServiceAdapter = {
  loginTrainee,
  loginCoach,
  async registerTrainee(payload: RegisterPayload) {
    const client = host().AUTH_SUPABASE;
    if (!client?.functions?.invoke) throw new Error('اتصال امن ثبت درخواست در دسترس نیست؛ صفحه را تازه‌سازی کنید.');
    const {data, error} = await client.functions.invoke('trainee-registration-request', {
      body: {
        full_name: payload.fullName.trim(),
        phone: normalizeIranianMobile(normalizeDigits(payload.mobile)),
        password: payload.password,
        weekly_sessions: payload.preferredDays.length,
        training_days: payload.preferredDays.join('، '),
        training_time: payload.trainingTime || '',
        age: Number(normalizeDigits(payload.age)),
        height: Number(normalizeDigits(payload.heightCm)),
        current_weight: Number(normalizeDigits(payload.weightKg)),
        goal: payload.trainingGoal,
        training_history: payload.trainingExperience,
        notes: payload.notes?.trim() || null,
        training_type: 'gym',
        injuries: payload.injuries?.trim() || null,
        home_equipment: payload.homeEquipment?.trim() || null
      }
    });
    if (error) {
      const context = (error as any)?.context;
      let message = error.message || 'ثبت درخواست عضویت ناموفق بود.';
      try { if (context?.json) { const body = await context.json(); if (body?.error) message = body.error; } } catch {}
      throw new Error(message);
    }
    if (!data?.success || !data?.request_id) throw new Error(data?.error || 'پاسخ معتبر از سرویس ثبت‌نام دریافت نشد.');
    const record: import('../types/auth').TraineeMembershipRequestRecord = {
      requestId: data.request_id,
      submittedAt: new Date().toISOString(),
      status: 'pending_coach_review',
      fullName: payload.fullName.trim(),
      mobile: normalizeIranianMobile(normalizeDigits(payload.mobile)),
      age: Number(normalizeDigits(payload.age)),
      heightCm: Number(normalizeDigits(payload.heightCm)),
      weightKg: Number(normalizeDigits(payload.weightKg)),
      trainingGoal: payload.trainingGoal as import('../types/auth').TrainingGoal,
      trainingExperience: payload.trainingExperience as import('../types/auth').TrainingExperience,
      preferredDays: payload.preferredDays,
      preferredTimeSlot: payload.preferredTimeSlot as import('../types/auth').PreferredTimeSlot,
      customTimeRange: payload.trainingTime,
      notes: payload.notes
    };
    return {
      success: true,
      isPrototype: false,
      title: 'درخواست عضویت ثبت شد',
      message: data.message || 'درخواست شما برای بررسی مربی ارسال شد.',
      membershipRequest: record
    };
  },
  async requestTraineeRecovery() {
    throw new Error('برای بازیابی رمز از رابط اختصاصی بازیابی استفاده کنید.');
  },
  async completeTraineeRecovery() {
    throw new Error('برای بازیابی رمز از رابط اختصاصی بازیابی استفاده کنید.');
  },
};
