(function(){var w=document.getElementById("wh"),b=document.getElementById("wback");
  function upd(){var on=w.classList.contains("on")&&!w.classList.contains("ocean")&&!w.classList.contains("chat");
    b.style.display=on?"block":"none";w.classList.toggle("fb",on);
    if(on){var bs=w.querySelectorAll("button");for(var i=0;i<bs.length;i++){if(bs[i].textContent.trim()==="رجوع")bs[i].setAttribute("data-fb","1")}}}
  new MutationObserver(upd).observe(w,{attributes:true,attributeFilter:["class"],childList:true,subtree:true});
  b.onclick=function(){var bs=w.querySelectorAll("button"),i;
    for(i=0;i<bs.length;i++){if(bs[i].textContent.trim()==="رجوع"){bs[i].click();return}}
    var x=document.getElementById("whx");if(x){x.click();return}w.className="wh"};
  })();