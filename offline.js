(function(){
function start(){
 var a=document.getElementById("auth");
 if(window.__ready){if(a)a.style.display="none";document.title="هامور 360 — نسخة تطوير محلية"; if(window.bootExtras)window.bootExtras();}
 else {var m=document.getElementById("amsg");if(m)m.textContent="تعذر بدء نسخة التطوير المحلية";}
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();
})();
