chrome.runtime.onMessage.addListener((message,sender,sendResponse)=>{
  if(!message||message.type!=="DOWNLOAD_MEDIA") return;
  const url=String(message.url||"");
  if(!/^https?:\\/\\//i.test(url)){
    sendResponse({ok:false,error:"صرف HTTP/HTTPS میڈیا لنکس ڈاؤن لوڈ کیے جا سکتے ہیں۔"});
    return;
  }
  let filename=String(message.filename||"");
  filename=filename.replace(/[\\\\/:*?"<>|]/g,"_").slice(0,180);
  chrome.downloads.download({url,filename:filename||undefined,saveAs:true},downloadId=>{
    if(chrome.runtime.lastError) sendResponse({ok:false,error:chrome.runtime.lastError.message});
    else sendResponse({ok:!!downloadId,downloadId,error:downloadId?undefined:"Chrome نے ڈاؤن لوڈ شروع نہیں کیا۔"});
  });
  return true;
});