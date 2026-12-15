const box=document.getElementById("list");
const status=document.getElementById("status");
chrome.tabs.query({active:true,currentWindow:true},tabs=>{
  const tab=tabs&&tabs[0];
  if(!tab){box.textContent="فعال ٹیب دستیاب نہیں۔";return;}
  let host="";
  try{host=new URL(tab.url).hostname;}catch(_){}
  if(host==="youtube.com"||host.endsWith(".youtube.com")||host==="youtu.be"){
    box.textContent="YouTube کی محفوظ ویڈیو اسٹریم یہاں دستیاب براہِ راست میڈیا لنک کے طور پر ظاہر نہیں ہوتی۔ YouTube کے مجاز Download اختیارات استعمال کریں۔";
    return;
  }
  chrome.tabs.sendMessage(tab.id,{type:"GET_MEDIA_URLS"},res=>{
    if(chrome.runtime.lastError||!res||!res.urls||!res.urls.length){
      box.textContent="اس صفحے پر براہِ راست HTTP/HTTPS میڈیا لنک نہیں ملا۔";
      return;
    }
    const select=document.createElement("select");
    res.urls.forEach((url,i)=>{
      const option=document.createElement("option");
      option.value=url;option.textContent="Media "+(i+1)+" · اصل دستیاب کوالٹی";
      select.appendChild(option);
    });
    const button=document.createElement("button");button.textContent="⬇ Download";
    button.onclick=()=>{
      button.disabled=true;status.textContent="ڈاؤن لوڈ شروع ہو رہا ہے…";
      chrome.runtime.sendMessage({type:"DOWNLOAD_MEDIA",url:select.value},response=>{
        button.disabled=false;
        if(chrome.runtime.lastError){status.textContent=chrome.runtime.lastError.message;return;}
        status.textContent=response&&response.ok?"ڈاؤن لوڈ شروع ہو گیا۔":(response&&response.error)||"ڈاؤن لوڈ ناکام۔";
      });
    };
    box.replaceChildren(select,button);
  });
});