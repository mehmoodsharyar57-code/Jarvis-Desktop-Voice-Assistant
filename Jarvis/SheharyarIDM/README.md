# SHEHARYAR IDM — 59 KING Edition

A Windows desktop download manager module added alongside the existing Jarvis voice assistant. The original `Jarvis/jarvis.py` and existing assistant files are preserved.

## Current release features
- Royal-blue 59 KING desktop interface
- Add direct HTTP/HTTPS download URLs
- Download queue/list with size, status, progress and speed
- Pause, resume (HTTP Range where supported), stop and remove list entries
- Finished/unfinished and file-type categories
- Download folder selection, persistent download history, speed limit
- Windows installer build through GitHub Actions

## Browser integration and legal limits
The companion Chrome extension is a basic page-media helper. It can offer direct media URLs exposed by a page/player. It does not bypass DRM, paywalls, authentication, or platform restrictions. Many video platforms (including YouTube) do not expose a lawful direct media URL to extensions; those videos must be downloaded only through the platform's permitted options. Multi-connection acceleration, scheduler, grabber projects, audio/video quality transcoding and deep browser capture are not included in this first build.

## Run from source
`python -m pip install -r requirements.txt`
`python idm_app.py`

Downloads are saved to the folder selected when adding a URL. The default application folder is `~/Downloads/SheharyarIDM`.
