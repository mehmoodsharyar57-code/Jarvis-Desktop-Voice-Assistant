(() => {
  const ROOT_ID = "sheharyar-idm-overlay";
  const isYouTube = /(^|\\.)youtube\\.com$|(^|\\.)youtu\\.be$/i.test(location.hostname);
  const directMediaUrl = (el) => {
    const url = el.currentSrc || el.src || "";
    return /^https?:\\/\\//i.test(url) ? url : "";
  };
  const filenameFromUrl = (url) => {
    try {
      const name = new URL(url).pathname.split("/").pop();
      return decodeURIComponent(name || "media-download");
    } catch (_) { return "media-download"; }
  };
  function mount() {
    if (document.getElementById(ROOT_ID)) return;
    const host = document.createElement("div");
    host.id = ROOT_ID;
    host.style.cssText = "position:fixed;right:18px;bottom:18px;z-index:2147483647";
    const shadow = host.attachShadow({mode:"open"});
    shadow.innerHTML = `
      <style>
        .card{font:13px Arial,sans-serif;background:#082b60;color:#fff;border:1px solid #4e8fcb;
        border-radius:12px;padding:11px;width:250px;box-shadow:0 5px 24px #0008}
        .head{font-weight:700;color:#9de2ff;margin-bottom:8px}
        select,button{box-sizing:border-box;width:100%;padding:9px;border:0;border-radius:7px;margin:4px 0}
        select{background:#f1f5fb;color:#17243b}button{background:#1685df;color:white;font-weight:700;cursor:pointer}
        button:disabled{opacity:.55;cursor:not-allowed}.note{font-size:11px;color:#d5e4f5;line-height:1.4;margin-top:6px}
        #close{float:right;width:auto;padding:0 5px;background:transparent}
        #status{font-size:12px;color:#ffe08a;min-height:16px}
      </style>
      <div class="card">
        <button id="close" title="Close">×</button><div class="head">♛ SHEHARYAR IDM · 59 KING</div>
        <div id="body"></div><div id="status"></div>
      </div>`;
    (document.body || document.documentElement).appendChild(host);
    shadow.getElementById("close").addEventListener("click",()=>host.remove());
    const body=shadow.getElementById("body");
    const status=shadow.getElementById("status");
    if (isYouTube) {
      body.innerHTML='<div class="note">YouTube اس ویڈیو کا قابلِ ڈاؤن لوڈ براہِ راست لنک اس ایکسٹینشن کو فراہم نہیں کرتا۔ ویڈیو کے لیے YouTube کے اپنے Download / YouTube Studio اختیارات استعمال کریں۔ محفوظ اسٹریم نکالنے یا پابندی بائی پاس کرنے کی سہولت شامل نہیں۔</div>';
      return;
    }
    const urls=[...new Set([...document.querySelectorAll("video,audio")].map(directMediaUrl).filter(Boolean))];
    if (!urls.length) {
      body.innerHTML='<div class="note">اس صفحے پر براہِ راست HTTP/HTTPS میڈیا لنک نہیں ملا۔ اگر پلیئر blob یا protected stream استعمال کرتا ہے تو یہ ایکسٹینشن اسے تبدیل نہیں کر سکتی۔</div>';
      return;
    }
    const select=document.createElement("select");
    urls.forEach((url,i)=>{const opt=document.createElement("option");opt.value=url;opt.textContent="Media "+(i+1)+" · اصل دستیاب کوالٹی";select.appendChild(opt);});
    const button=document.createElement("button");button.textContent="⬇ Download";
    button.addEventListener("click",()=>{
      const url=select.value;
      button.disabled=true;status.textContent="ڈاؤن لوڈ شروع ہو رہا ہے…";
      chrome.runtime.sendMessage({type:"DOWNLOAD_MEDIA",url,filename:filenameFromUrl(url)},response=>{
        button.disabled=false;
        if(chrome.runtime.lastError){status.textContent="ایکسٹینشن رابطہ ناکام: "+chrome.runtime.lastError.message;return;}
        status.textContent=response&&response.ok?"ڈاؤن لوڈ شروع ہو گیا۔":(response&&response.error)||"ڈاؤن لوڈ شروع نہیں ہو سکا۔";
      });
    });
    body.append(select,button);
    const note=document.createElement("div");note.className="note";note.textContent="صرف صفحے پر براہِ راست دستیاب میڈیا لنک؛ کوالٹی وہی ہوگی جو اصل لنک فراہم کرتا ہے۔";
    body.append(note);
  }
  if (document.readyState==="loading") document.addEventListener("DOMContentLoaded",mount,{once:true}); else mount();
})();
chrome.runtime.onMessage.addListener((message,sender,sendResponse)=>{
  if(message&&message.type==="GET_MEDIA_URLS"){
    const urls=[...new Set([...document.querySelectorAll("video,audio")]
      .map(el=>el.currentSrc||el.src||"")
      .filter(url=>/^https?:\\/\\//i.test(url)))];
    sendResponse({urls});
  }
});
