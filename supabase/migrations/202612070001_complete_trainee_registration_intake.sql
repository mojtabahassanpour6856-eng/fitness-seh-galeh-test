ALTER TABLE public.trainee_registration_requests
  ADD COLUMN IF NOT EXISTS age integer,
  ADD COLUMN IF NOT EXISTS notes text;

CREATE OR REPLACE FUNCTION private.review_trainee_registration_atomic(
  p_request_id uuid,
  p_decision text,
  p_coach_id uuid
)
RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'public', 'private', 'pg_temp'
AS $function$
DECLARE
  v_request public.trainee_registration_requests%ROWTYPE;
  v_trainee public.trainees%ROWTYPE;
  v_coach_count integer;
BEGIN
  IF p_decision NOT IN ('approve', 'reject') THEN RAISE EXCEPTION 'invalid_decision'; END IF;
  IF NOT EXISTS (SELECT 1 FROM public.profiles WHERE id = p_coach_id AND role = 'coach') THEN
    RAISE EXCEPTION 'coach_not_authorized';
  END IF;
  SELECT count(*) INTO v_coach_count FROM public.profiles WHERE role = 'coach';
  IF v_coach_count <> 1 THEN RAISE EXCEPTION 'coach_ownership_not_configured'; END IF;
  SELECT * INTO v_request FROM public.trainee_registration_requests WHERE id = p_request_id FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'request_not_found'; END IF;
  IF v_request.status <> 'pending' THEN RAISE EXCEPTION 'request_already_reviewed'; END IF;
  SELECT * INTO v_trainee FROM public.trainees WHERE id = v_request.trainee_id FOR UPDATE;
  IF NOT FOUND OR v_trainee.auth_user_id IS NULL THEN RAISE EXCEPTION 'trainee_account_not_linked'; END IF;

  IF p_decision = 'approve' THEN
    UPDATE public.trainees
    SET approval_status = 'active',
        coach_user_id = p_coach_id,
        age = COALESCE(v_request.age, age),
        current_weight = COALESCE(v_request.current_weight, current_weight),
        height = COALESCE(v_request.height, height),
        goal = COALESCE(v_request.goal, goal),
        training_level = COALESCE(v_request.training_history, training_level),
        training_history = COALESCE(v_request.training_history, training_history),
        injuries = COALESCE(v_request.injuries, injuries),
        limitations = COALESCE(v_request.injuries, limitations),
        training_type = COALESCE(v_request.training_type, training_type),
        home_equipment = COALESCE(v_request.home_equipment, home_equipment),
        weekly_sessions = v_request.weekly_sessions,
        training_days = v_request.training_days,
        training_time = v_request.training_time,
        club_registration_date = COALESCE(club_registration_date, CURRENT_DATE)
    WHERE id = v_trainee.id;

    IF NULLIF(btrim(v_request.notes), '') IS NOT NULL THEN
      INSERT INTO public.trainee_notes (trainee_id, note) VALUES (v_trainee.id, btrim(v_request.notes));
    END IF;
    UPDATE public.trainee_registration_requests
    SET status = 'approved', reviewed_at = now(), reviewed_by = p_coach_id
    WHERE id = v_request.id;
    RETURN jsonb_build_object('success', true, 'status', 'approved', 'trainee_id', v_trainee.id);
  ELSE
    UPDATE public.trainee_registration_requests
    SET status = 'rejected', reviewed_at = now(), reviewed_by = p_coach_id
    WHERE id = v_request.id;
    DELETE FROM public.trainees WHERE id = v_trainee.id;
    RETURN jsonb_build_object('success', true, 'status', 'rejected', 'auth_user_id', v_trainee.auth_user_id);
  END IF;
END;
$function$;
