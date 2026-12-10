CREATE OR REPLACE FUNCTION public.save_trainee_workout_session_atomic(p_plan_id bigint, p_training_day text, p_expected_rows jsonb, p_desired_rows jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare
  v_plan public.trainee_workout_plans%rowtype;
  v_current jsonb;
  v_final jsonb;
  v_item record;
  v_old public.trainee_workout_exercises%rowtype;
  v_notes text;
  v_completed boolean;
  v_kept_ids bigint[] := array[]::bigint[];
  v_expected_count integer;
  v_final_count integer;
begin
  if (select auth.uid()) is null then
    raise exception 'Authentication required' using errcode = '28000';
  end if;
  if coalesce(private.is_coach(), false) is not true then
    raise exception 'Coach role required' using errcode = '42501';
  end if;
  if p_plan_id is null
     or nullif(btrim(p_training_day), '') is null
     or jsonb_typeof(p_expected_rows) is distinct from 'array'
     or jsonb_typeof(p_desired_rows) is distinct from 'array' then
    raise exception 'Invalid workout session save payload' using errcode = '22023';
  end if;

  -- Serialize all session writes for this plan and ensure the plan is accessible.
  select p.* into v_plan
    from public.trainee_workout_plans p
   where p.id = p_plan_id
   for update;

  if not found or coalesce(private.can_access_trainee(v_plan.trainee_id), false) is not true then
    raise exception 'Workout plan not found or not accessible' using errcode = '42501';
  end if;

  -- Lock current session rows before taking the baseline snapshot. This
  -- serializes trainee completion updates with the coach's atomic replacement.
  perform 1
    from public.trainee_workout_exercises e
   where e.workout_plan_id = p_plan_id
     and e.training_day = p_training_day
   for update;

  select coalesce(jsonb_agg(jsonb_build_object(
    'id', e.id,
    'exercise_id', e.exercise_id,
    'sets', e.sets,
    'reps', e.reps,
    'rest_seconds', e.rest_seconds,
    'notes', e.notes,
    'sort_order', e.sort_order,
    'training_system', e.training_system,
    'group_key', e.group_key,
    'training_day', e.training_day,
    'is_completed', e.is_completed
  ) order by e.sort_order nulls first, e.id), '[]'::jsonb)
    into v_current
    from public.trainee_workout_exercises e
   where e.workout_plan_id = p_plan_id
     and e.training_day = p_training_day;

  -- Optimistic concurrency: reject stale browser drafts without touching rows.
  if v_current is distinct from p_expected_rows then
    raise exception 'Workout session changed since it was opened; reload before saving'
      using errcode = '40001';
  end if;

  v_expected_count := jsonb_array_length(p_desired_rows);
  if v_expected_count < 1 or v_expected_count > 120 then
    raise exception 'Session must contain between 1 and 120 exercises' using errcode = '22023';
  end if;

  -- Validate all user input before the first write.
  if exists (
    select 1
      from jsonb_to_recordset(p_desired_rows) as d(
        existing_id bigint, exercise_id bigint, sets integer, reps text,
        rest_seconds integer, sort_order integer, training_system text, group_key text
      )
     where d.exercise_id is null
        or d.sets is null or d.sets < 1
        or d.reps is null or btrim(d.reps) = ''
        or d.rest_seconds is null or d.rest_seconds < 0
        or d.sort_order is null or d.sort_order < 1
        or coalesce(d.training_system, 'normal') not in (
          'normal','superset','triset','giant','giant_set','giant-set',
          'drop','drop_set','drop-set','dropset','rest_pause','rest-pause',
          'restpause','timed','time_based','time-based','multi_stage',
          'pre_exhaust','circuit','custom','forced_reps','negative_reps',
          'pyramid','reverse_pyramid','partial_reps','myo_reps','cluster',
          'tempo','mechanical_drop','fst7','twenty_one'
        )
        or (coalesce(d.training_system, 'normal') in ('superset','triset','giant','giant_set','giant-set')
            and nullif(btrim(d.group_key), '') is null)
        or (coalesce(d.training_system, 'normal') not in ('superset','triset','giant','giant_set','giant-set')
            and nullif(btrim(d.group_key), '') is not null)
  ) then
    raise exception 'One or more exercise rows are invalid' using errcode = '22023';
  end if;

  if (select count(distinct d.sort_order)
        from jsonb_to_recordset(p_desired_rows) as d(sort_order integer)) <> v_expected_count then
    raise exception 'sort_order values must be unique within the session' using errcode = '22023';
  end if;

  if exists (
    select d.existing_id
      from jsonb_to_recordset(p_desired_rows) as d(existing_id bigint)
     where d.existing_id is not null
     group by d.existing_id
    having count(*) > 1
  ) then
    raise exception 'An existing row was referenced more than once' using errcode = '22023';
  end if;

  if exists (
    select 1
      from jsonb_to_recordset(p_desired_rows) as d(existing_id bigint)
      left join public.trainee_workout_exercises e
        on e.id = d.existing_id
       and e.workout_plan_id = p_plan_id
       and e.training_day = p_training_day
     where d.existing_id is not null and e.id is null
  ) then
    raise exception 'An existing row does not belong to this session' using errcode = '40001';
  end if;

  if exists (
    select 1
      from jsonb_to_recordset(p_desired_rows) as d(exercise_id bigint)
      left join public.exercises x on x.id = d.exercise_id
     where x.id is null
  ) then
    raise exception 'An exercise id is missing from the exercise bank' using errcode = '22023';
  end if;

  if exists (
    select d.group_key
      from jsonb_to_recordset(p_desired_rows) as d(
        group_key text, training_system text
      )
     where d.group_key is not null
     group by d.group_key
    having count(distinct d.training_system) > 1
  ) then
    raise exception 'A grouped row mixes different training systems' using errcode = '22023';
  end if;

  if exists (
    select 1
      from jsonb_to_recordset(p_desired_rows) as d(
        group_key text, training_system text
      )
     where d.training_system in ('superset','triset','giant','giant_set','giant-set')
       and (
         (d.training_system = 'superset' and (
           select count(*) from jsonb_to_recordset(p_desired_rows) as x(group_key text)
            where x.group_key = d.group_key
         ) <> 2)
         or (d.training_system = 'triset' and (
           select count(*) from jsonb_to_recordset(p_desired_rows) as x(group_key text)
            where x.group_key = d.group_key
         ) <> 3)
         or (d.training_system in ('giant','giant_set','giant-set') and (
           select count(*) from jsonb_to_recordset(p_desired_rows) as x(group_key text)
            where x.group_key = d.group_key
         ) not in (3,4))
       )
  ) then
    raise exception 'A superset, triset, or giant set has an invalid movement count'
      using errcode = '22023';
  end if;

  -- Update retained rows in place, preserving notes/completion for the same
  -- exercise. Replacing the exercise resets only that movement's old metadata.
  for v_item in
    select *
      from jsonb_to_recordset(p_desired_rows) as d(
        existing_id bigint, exercise_id bigint, sets integer, reps text,
        rest_seconds integer, sort_order integer, training_system text, group_key text
      )
     order by d.sort_order
  loop
    if v_item.existing_id is not null then
      select e.* into v_old
        from public.trainee_workout_exercises e
       where e.id = v_item.existing_id
         and e.workout_plan_id = p_plan_id
         and e.training_day = p_training_day
       for update;

      if not found then
        raise exception 'Existing workout row changed during save' using errcode = '40001';
      end if;

      if v_old.exercise_id = v_item.exercise_id then
        v_notes := v_old.notes;
        v_completed := v_old.is_completed;
      else
        v_notes := null;
        v_completed := false;
      end if;

      update public.trainee_workout_exercises
         set exercise_id = v_item.exercise_id,
             sets = v_item.sets,
             reps = v_item.reps,
             rest_seconds = v_item.rest_seconds,
             sort_order = v_item.sort_order,
             training_system = coalesce(nullif(btrim(v_item.training_system), ''), 'normal'),
             group_key = nullif(btrim(v_item.group_key), ''),
             notes = v_notes,
             is_completed = v_completed
       where id = v_item.existing_id
         and workout_plan_id = p_plan_id
         and training_day = p_training_day;

      v_kept_ids := array_append(v_kept_ids, v_item.existing_id);
    else
      insert into public.trainee_workout_exercises
        (workout_plan_id, exercise_id, sets, reps, rest_seconds, notes,
         sort_order, training_system, group_key, training_day, is_completed)
      values
        (p_plan_id, v_item.exercise_id, v_item.sets, v_item.reps,
         v_item.rest_seconds, null, v_item.sort_order,
         coalesce(nullif(btrim(v_item.training_system), ''), 'normal'),
         nullif(btrim(v_item.group_key), ''), p_training_day, false)
      returning id into v_old.id;

      v_kept_ids := array_append(v_kept_ids, v_old.id);
    end if;
  end loop;

  -- Delete only rows made obsolete in this one session; other sessions remain untouched.
  delete from public.trainee_workout_exercises e
   where e.workout_plan_id = p_plan_id
     and e.training_day = p_training_day
     and not (e.id = any(v_kept_ids));

  select count(*)::integer into v_final_count
    from public.trainee_workout_exercises e
   where e.workout_plan_id = p_plan_id
     and e.training_day = p_training_day;

  if v_final_count <> v_expected_count then
    raise exception 'Final workout session row count mismatch' using errcode = '40001';
  end if;

  select coalesce(jsonb_agg(jsonb_build_object(
    'id', e.id,
    'exercise_id', e.exercise_id,
    'sets', e.sets,
    'reps', e.reps,
    'rest_seconds', e.rest_seconds,
    'notes', e.notes,
    'sort_order', e.sort_order,
    'training_system', e.training_system,
    'group_key', e.group_key,
    'training_day', e.training_day,
    'is_completed', e.is_completed
  ) order by e.sort_order nulls first, e.id), '[]'::jsonb)
    into v_final
    from public.trainee_workout_exercises e
   where e.workout_plan_id = p_plan_id
     and e.training_day = p_training_day;

  return jsonb_build_object(
    'plan_id', p_plan_id,
    'training_day', p_training_day,
    'exercise_count', v_final_count,
    'rows', v_final
  );
end;
$function$;

revoke all on function public.save_trainee_workout_session_atomic(bigint, text, jsonb, jsonb) from public;
revoke all on function public.save_trainee_workout_session_atomic(bigint, text, jsonb, jsonb) from anon;
grant execute on function public.save_trainee_workout_session_atomic(bigint, text, jsonb, jsonb) to authenticated;
