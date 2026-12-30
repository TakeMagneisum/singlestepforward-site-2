/* Quick Exit replaces only the current history entry. It does not erase records. */
(function(){'use strict';document.querySelectorAll('[data-ssf-quick-exit]').forEach(a=>a.addEventListener('click',e=>{if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return; e.preventDefault();window.location.replace(a.href);}));})();
