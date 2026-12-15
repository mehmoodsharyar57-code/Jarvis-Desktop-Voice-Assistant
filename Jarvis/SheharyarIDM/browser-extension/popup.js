chrome.tabs.query({active:true,currentWindow:true}, tabs => {
  const tab=tabs[0]; if(!tab){document.getElementById("list").textContent="No active tab";return;}
  chrome.tabs.sendMessage(tab.id,{type:"GET_MEDIA_URLS"},res=>{
    const box=document.getElementById("list");
    if(chrome.runtime.lastError || !res || !res.urls.length){box.textContent="No direct media URL exposed on this page.";return;}
    res.urls.forEach((url,i)=>{
      const b=document.createElement("button");b.textContent="Download media "+(i+1);
      b.onclick=()=>chrome.downloads.download({url,saveAs:true});
      box.appendChild(b);
    });
  });
});