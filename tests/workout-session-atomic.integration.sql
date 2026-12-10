-- End-to-end database tests for the actual atomic-save RPC, using synthetic rows only.
SET request.jwt.claim.sub = '00000000-0000-4000-8000-000000000001';

INSERT INTO public.trainee_workout_plans(id, trainee_id) VALUES (70001, 7001);
INSERT INTO public.exercises(id, name)
SELECT n, 'Synthetic exercise ' || n FROM generate_series(1, 30) AS n;

-- Historical ordinary movements shared the A1 label and had plan-wide order values.
INSERT INTO public.trainee_workout_exercises
  (workout_plan_id, exercise_id, sets, reps, rest_seconds, notes, sort_order,
   training_system, group_key, training_day, is_completed)
VALUES
  (70001, 1, 3, '10', 60, 'legacy note 1', 7,  'normal', 'A1', 'جلسه ۱', false),
  (70001, 2, 3, '12', 60, 'legacy note 2', 12, 'normal', 'A1', 'جلسه ۱', true),
  (70001, 3, 4, '8',  90, null,            24, 'normal', 'A1', 'جلسه ۱', false);

DO $$
DECLARE
  v_expected jsonb;
  v_result jsonb;
  v_day text;
  v_after jsonb;
  v_other record;
BEGIN
  SELECT coalesce(jsonb_agg(jsonb_build_object(
    'id', e.id, 'exercise_id', e.exercise_id, 'sets', e.sets, 'reps', e.reps,
    'rest_seconds', e.rest_seconds, 'notes', e.notes, 'sort_order', e.sort_order,
    'training_system', e.training_system, 'group_key', e.group_key,
    'training_day', e.training_day, 'is_completed', e.is_completed
  ) ORDER BY e.sort_order, e.id), '[]'::jsonb)
  INTO v_expected
  FROM public.trainee_workout_exercises e
  WHERE e.workout_plan_id = 70001 AND e.training_day = 'جلسه ۱';

  v_result := public.save_trainee_workout_session_atomic(
    70001, 'جلسه ۱', v_expected,
    jsonb_build_array(
      jsonb_build_object('existing_id', (v_expected->0->>'id')::bigint, 'exercise_id', 1, 'sets', 3, 'reps', '10', 'rest_seconds', 60, 'sort_order', 10, 'training_system', 'normal', 'group_key', null),
      jsonb_build_object('existing_id', (v_expected->1->>'id')::bigint, 'exercise_id', 2, 'sets', 3, 'reps', '12', 'rest_seconds', 60, 'sort_order', 20, 'training_system', 'normal', 'group_key', null),
      jsonb_build_object('existing_id', (v_expected->2->>'id')::bigint, 'exercise_id', 3, 'sets', 4, 'reps', '8',  'rest_seconds', 90, 'sort_order', 30, 'training_system', 'normal', 'group_key', null)
    )
  );
  IF (v_result->>'exercise_count')::int <> 3 OR
     EXISTS (SELECT 1 FROM public.trainee_workout_exercises
             WHERE workout_plan_id = 70001 AND training_day = 'جلسه ۱'
               AND (group_key IS NOT NULL OR training_system <> 'normal')) THEN
    RAISE EXCEPTION 'Legacy A1 normal rows did not round-trip as independent rows';
  END IF;

  -- Build a six-session plan: normal, superset, triset, 3-item giant, 4-item giant.
  FOR v_day IN SELECT unnest(ARRAY['جلسه ۲','جلسه ۳','جلسه ۴','جلسه ۵','جلسه ۶']) LOOP
    v_result := public.save_trainee_workout_session_atomic(
      70001, v_day, '[]'::jsonb,
      CASE v_day
        WHEN 'جلسه ۲' THEN jsonb_build_array(
          jsonb_build_object('existing_id', null, 'exercise_id', 4, 'sets', 3, 'reps', '10', 'rest_seconds', 60, 'sort_order', 10, 'training_system', 'normal', 'group_key', null))
        WHEN 'جلسه ۳' THEN jsonb_build_array(
          jsonb_build_object('existing_id', null, 'exercise_id', 5, 'sets', 3, 'reps', '10', 'rest_seconds', 60, 'sort_order', 10, 'training_system', 'superset', 'group_key', 'S1'),
          jsonb_build_object('existing_id', null, 'exercise_id', 6, 'sets', 3, 'reps', '10', 'rest_seconds', 60, 'sort_order', 11, 'training_system', 'superset', 'group_key', 'S1'))
        WHEN 'جلسه ۴' THEN jsonb_build_array(
          jsonb_build_object('existing_id', null, 'exercise_id', 7, 'sets', 3, 'reps', '12', 'rest_seconds', 45, 'sort_order', 10, 'training_system', 'triset', 'group_key', 'T1'),
          jsonb_build_object('existing_id', null, 'exercise_id', 8, 'sets', 3, 'reps', '12', 'rest_seconds', 45, 'sort_order', 11, 'training_system', 'triset', 'group_key', 'T1'),
          jsonb_build_object('existing_id', null, 'exercise_id', 9, 'sets', 3, 'reps', '12', 'rest_seconds', 45, 'sort_order', 12, 'training_system', 'triset', 'group_key', 'T1'))
        WHEN 'جلسه ۵' THEN jsonb_build_array(
          jsonb_build_object('existing_id', null, 'exercise_id', 10, 'sets', 4, 'reps', '10', 'rest_seconds', 60, 'sort_order', 10, 'training_system', 'giant', 'group_key', 'G3'),
          jsonb_build_object('existing_id', null, 'exercise_id', 11, 'sets', 4, 'reps', '10', 'rest_seconds', 60, 'sort_order', 11, 'training_system', 'giant', 'group_key', 'G3'),
          jsonb_build_object('existing_id', null, 'exercise_id', 12, 'sets', 4, 'reps', '10', 'rest_seconds', 60, 'sort_order', 12, 'training_system', 'giant', 'group_key', 'G3'))
        ELSE jsonb_build_array(
          jsonb_build_object('existing_id', null, 'exercise_id', 13, 'sets', 4, 'reps', '8', 'rest_seconds', 75, 'sort_order', 10, 'training_system', 'giant_set', 'group_key', 'G4'),
          jsonb_build_object('existing_id', null, 'exercise_id', 14, 'sets', 4, 'reps', '8', 'rest_seconds', 75, 'sort_order', 11, 'training_system', 'giant_set', 'group_key', 'G4'),
          jsonb_build_object('existing_id', null, 'exercise_id', 15, 'sets', 4, 'reps', '8', 'rest_seconds', 75, 'sort_order', 12, 'training_system', 'giant_set', 'group_key', 'G4'),
          jsonb_build_object('existing_id', null, 'exercise_id', 16, 'sets', 4, 'reps', '8', 'rest_seconds', 75, 'sort_order', 13, 'training_system', 'giant_set', 'group_key', 'G4'))
      END
    );
  END LOOP;

  CREATE TEMP TABLE before_session AS
  SELECT training_day, jsonb_agg(to_jsonb(e) ORDER BY sort_order, id) AS snapshot
  FROM public.trainee_workout_exercises e
  WHERE workout_plan_id = 70001
  GROUP BY training_day;

  SELECT coalesce(jsonb_agg(jsonb_build_object(
    'id', e.id, 'exercise_id', e.exercise_id, 'sets', e.sets, 'reps', e.reps,
    'rest_seconds', e.rest_seconds, 'notes', e.notes, 'sort_order', e.sort_order,
    'training_system', e.training_system, 'group_key', e.group_key,
    'training_day', e.training_day, 'is_completed', e.is_completed
  ) ORDER BY e.sort_order, e.id), '[]'::jsonb)
  INTO v_expected FROM public.trainee_workout_exercises e
  WHERE e.workout_plan_id = 70001 AND e.training_day = 'جلسه ۵';

  v_result := public.save_trainee_workout_session_atomic(
    70001, 'جلسه ۵', v_expected,
    (SELECT jsonb_agg(jsonb_build_object(
      'existing_id', (x->>'id')::bigint, 'exercise_id', (x->>'exercise_id')::bigint,
      'sets', (x->>'sets')::int, 'reps', '12', 'rest_seconds', (x->>'rest_seconds')::int,
      'sort_order', (x->>'sort_order')::int, 'training_system', x->>'training_system',
      'group_key', x->>'group_key'
    ) ORDER BY ord)
     FROM jsonb_array_elements(v_expected) WITH ORDINALITY AS t(x, ord))
  );

  IF (SELECT count(*) FROM public.trainee_workout_exercises WHERE workout_plan_id=70001 AND training_day='جلسه ۵' AND reps='12') <> 3 THEN
    RAISE EXCEPTION 'Session 5 edit did not persist all three updated rows';
  END IF;

  -- Other sessions must remain byte-for-byte equivalent to their pre-edit snapshots.
  FOR v_other IN SELECT training_day, snapshot FROM before_session WHERE training_day <> 'جلسه ۵' LOOP
    SELECT jsonb_agg(to_jsonb(e) ORDER BY sort_order, id) INTO v_after
    FROM public.trainee_workout_exercises e
    WHERE workout_plan_id = 70001 AND training_day = v_other.training_day;
    IF v_after IS DISTINCT FROM v_other.snapshot THEN
      RAISE EXCEPTION 'Editing session 5 unexpectedly changed %', v_other.training_day;
    END IF;
  END LOOP;

  BEGIN
    PERFORM public.save_trainee_workout_session_atomic(70001, 'جلسه ۲', '[]'::jsonb, '[]'::jsonb);
    RAISE EXCEPTION 'Stale snapshot was unexpectedly accepted';
  EXCEPTION WHEN SQLSTATE '40001' THEN
    NULL;
  END;

  -- Force an error after an update has begun; the entire function statement must roll back.
  INSERT INTO public.exercises(id, name) VALUES (999, 'Synthetic trigger failure');
  CREATE OR REPLACE FUNCTION public.fail_synthetic_exercise_insert()
  RETURNS trigger LANGUAGE plpgsql AS $fn$
  BEGIN
    IF NEW.exercise_id = 999 THEN
      RAISE EXCEPTION 'synthetic mid-save failure';
    END IF;
    RETURN NEW;
  END
  $fn$;
  CREATE TRIGGER fail_synthetic_insert
  BEFORE INSERT ON public.trainee_workout_exercises
  FOR EACH ROW EXECUTE FUNCTION public.fail_synthetic_exercise_insert();

  SELECT coalesce(jsonb_agg(jsonb_build_object(
    'id', e.id, 'exercise_id', e.exercise_id, 'sets', e.sets, 'reps', e.reps,
    'rest_seconds', e.rest_seconds, 'notes', e.notes, 'sort_order', e.sort_order,
    'training_system', e.training_system, 'group_key', e.group_key,
    'training_day', e.training_day, 'is_completed', e.is_completed
  ) ORDER BY e.sort_order, e.id), '[]'::jsonb)
  INTO v_expected FROM public.trainee_workout_exercises e
  WHERE e.workout_plan_id = 70001 AND e.training_day = 'جلسه ۲';

  BEGIN
    PERFORM public.save_trainee_workout_session_atomic(
      70001, 'جلسه ۲', v_expected,
      jsonb_build_array(
        jsonb_build_object('existing_id', (v_expected->0->>'id')::bigint, 'exercise_id', 4, 'sets', 3, 'reps', '99', 'rest_seconds', 60, 'sort_order', 10, 'training_system', 'normal', 'group_key', null),
        jsonb_build_object('existing_id', null, 'exercise_id', 999, 'sets', 3, 'reps', '10', 'rest_seconds', 60, 'sort_order', 20, 'training_system', 'normal', 'group_key', null)
      )
    );
    RAISE EXCEPTION 'Injected mid-save failure was unexpectedly accepted';
  EXCEPTION WHEN OTHERS THEN
    IF SQLERRM = 'Injected mid-save failure was unexpectedly accepted' THEN RAISE; END IF;
  END;

  IF (SELECT count(*) FROM public.trainee_workout_exercises WHERE workout_plan_id=70001 AND training_day='جلسه ۲') <> 1
     OR (SELECT reps FROM public.trainee_workout_exercises WHERE workout_plan_id=70001 AND training_day='جلسه ۲') <> '10' THEN
    RAISE EXCEPTION 'Atomic rollback failed: partial session changes survived';
  END IF;

  DROP TRIGGER fail_synthetic_insert ON public.trainee_workout_exercises;
  RAISE NOTICE 'PASS: six sessions, legacy A1 upgrade, supersets/trisets/3+4 giant sets, session isolation, stale snapshot rejection, atomic rollback';
END
$$;
