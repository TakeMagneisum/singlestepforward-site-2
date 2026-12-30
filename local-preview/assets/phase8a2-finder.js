/* Open native Dawn disclosure on existing deep links; no data collection or storage. */
(function(){
  'use strict';
  const panel=document.getElementById('dawn-disclosure');
  const section=document.getElementById('guide');
  if(!panel||!section)return;
  const reveal=()=>{panel.open=true;};
  const hashOpen=()=>{if(window.location.hash==='#guide')reveal();};
  // Capture before the existing reset handler focuses the situation field.
  document.getElementById('reset-guide')?.addEventListener('click',reveal,true);
  document.addEventListener('click',event=>{
    const link=event.target.closest?.('a[href="#guide"]');
    if(link){reveal();if(window.location.hash==='#guide'){section.scrollIntoView({block:'start'});section.focus({preventScroll:true});}}
  });
  window.addEventListener('hashchange',hashOpen);
  hashOpen();
})();
