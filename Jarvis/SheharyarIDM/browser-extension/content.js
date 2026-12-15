// Detect only media URLs directly exposed in HTML5 media elements.
const media = [...document.querySelectorAll("video, audio")];
const urls = [...new Set(media.map(x => x.currentSrc || x.src).filter(x => /^https?:/.test(x)))];
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg && msg.type === "GET_MEDIA_URLS") sendResponse({urls});
});
