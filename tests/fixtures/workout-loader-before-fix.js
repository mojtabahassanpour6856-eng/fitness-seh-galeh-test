window.loadWorkoutForClient=async function(){
    const traineeId=currentTraineeId();
    const requestId=++workoutRequestSeq;
    if(!traineeId){currentWorkoutPlanId=null;workoutPlanOwnerId=null;workoutExercisesCache=[];setWorkoutMessage('ابتدا شاگرد را انتخاب کنید.');return;}
    if(!same(workoutPlanOwnerId,traineeId)){
      currentWorkoutPlanId=null;workoutPlanOwnerId=null;workoutExercisesCache=[];
    }
    try{
      const plans=await sbGet(`/trainee_workout_plans?trainee_id=eq.${encodeURIComponent(traineeId)}&select=*&order=plan_date.desc.nullslast,created_at.desc`);
      if(requestId!==workoutRequestSeq||!same(currentTraineeId(),traineeId))return;
      const plan=plans[0]||null;
      if(!plan){
        currentWorkoutPlanId=null;workoutPlanOwnerId=traineeId;workoutExercisesCache=[];
        if(byId('workoutTitle'))byId('workoutTitle').value='';
        if(byId('workoutGoal'))byId('workoutGoal').value=currentClient?.goal||'';
        if(byId('workoutNotes'))byId('workoutNotes').value='';
        if(typeof window.renderWorkoutList==='function')window.renderWorkoutList([],{});else setWorkoutMessage('برای این شاگرد هنوز برنامه تمرینی ثبت نشده است.');
        return;
      }
      const rowGroups=await Promise.all(plans.map(p=>sbGet(`/trainee_workout_exercises?workout_plan_id=eq.${encodeURIComponent(p.id)}&select=*&order=sort_order.asc,created_at.asc`)));
      if(requestId!==workoutRequestSeq||!same(currentTraineeId(),traineeId))return;
      const rows=rowGroups.flat().sort((a,b)=>(Number(a.sort_order)||0)-(Number(b.sort_order)||0)||String(a.created_at||'').localeCompare(String(b.created_at||''))||Number(a.id)-Number(b.id));
      const ids=[...new Set(rows.map(x=>x.exercise_id).filter(x=>x!=null))];
      let exercises=[];
      if(ids.length)exercises=await sbGet(`/exercises?id=in.(${ids.map(encodeURIComponent).join(',')})&select=id,name`);
      if(requestId!==workoutRequestSeq||!same(currentTraineeId(),traineeId))return;
      const names=Object.fromEntries(exercises.map(x=>[String(x.id),x.name]));
      currentWorkoutPlanId=plan.id;workoutPlanOwnerId=traineeId;workoutExercisesCache=rows;
      if(byId('workoutTitle'))byId('workoutTitle').value=plan.title||'';
      if(byId('workoutStartDate')){byId('workoutStartDate').value=String(plan.plan_date||plan.created_at||'').slice(0,10);if(typeof window.updateWorkoutStartDateFa==='function')window.updateWorkoutStartDateFa();}
      if(byId('workoutGoal'))byId('workoutGoal').value=plan.goal||'';
      if(byId('workoutNotes'))byId('workoutNotes').value=plan.notes||'';
      if(typeof window.renderWorkoutList==='function')window.renderWorkoutList(rows,names);
    }catch(e){
      if(requestId===workoutRequestSeq&&same(currentTraineeId(),traineeId)){
        console.error('Load workout failed:',e);
        const box=byId('workoutList');
        if((workoutExercisesCache||[]).length && box){
          let warning=byId('workoutLoadWarning');
          if(!warning){warning=document.createElement('p');warning.id='workoutLoadWarning';warning.className='muted';box.prepend(warning);}
          warning.textContent='⚠️ تازه‌سازی فهرست کامل نشد؛ حرکات قبلی نگه داشته شده‌اند. اتصال را بررسی کنید و دوباره تازه‌سازی کنید.';
        }else{
          setWorkoutMessage('دریافت برنامه تمرینی انجام نشد؛ این خطا به‌تنهایی به معنی حذف حرکات نیست. اتصال و مجوزهای دیتابیس را بررسی کنید.');
        }
      }
    }
  };
