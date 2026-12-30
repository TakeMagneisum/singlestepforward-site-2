(()=>{
  const q=new URLSearchParams(location.search),id=q.get('county'),state=q.get('state');
  const county=state==='FL'&&window.SSFCountyIndex?.states?.FL?.counties?.[id];
  if(!county||!window.SSFCountyDirectory?.[id]||!window.SSFStatus){
    document.getElementById('county-error').textContent='County resources could not load. Return to the Florida map and select a county.';
    return;
  }
  const heading=document.getElementById('county-heading');heading.textContent=county+', Florida';
  document.title=heading.textContent+' | Single Step Forward';
  if(id==='12127'){const a=document.createElement('a');a.href='find-help.html?area=volusia';a.textContent='Open the existing Volusia County guide';document.getElementById('county-guide').append(a);}
  window.SSFStatus.county(id,county,state);
})();
