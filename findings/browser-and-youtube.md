# A browser in VR, and YouTube

## Which engine

| MEASURED | Android's WebView | GeckoView 162 (Firefox) |
|---|---|---|
| Extensions | impossible | yes, uBlock Origin included |
| Size of the app | about 2 MB | about 100 MB |
| Memory | about 0.7 GB (A51) | roughly 1.6 GB in an early test (A51), about 0.7 GB with a video later (S7) |
| Raw 360 video | yes | yes |

ReOculus uses GeckoView, and WebView where Gecko does not run (32-bit phones).

- WebView draws into a texture through a `Presentation` on a private `VirtualDisplay`. Gecko draws straight into a `Surface`.
- **Hold on to the Gecko runtime, session and display yourself.** Otherwise they are garbage collected, and the page goes blank.
- Page scripts need a built-in extension, and **"installed" does not mean running:** a page that loads too early comes without them. Wait for `AddonManagerDelegate.onReady`. MEASURED: two of three restarts went wrong
  before, none of five afterwards.
- Extensions must be signed by Mozilla. Their popups and settings pages are ordinary sessions that the app has to show itself.
- Private tabs: `usePrivateMode(true)`. Extensions stay out of them unless allowed with `setAllowedInPrivateBrowsing`.

## 360 video from YouTube

- YouTube offers 360 formats only to a desktop browser's name.
- `projectionType` tells the shape: `MESH` is an equiangular cube, `EQUIRECTANGULAR` a sphere, `EQUIRECTANGULAR_THREED_TOP_BOTTOM` a sphere in 3D with the left eye's picture on top.
- The raw picture: turn the page's `<video>` into a `popover`, let it fill the view, and wrap that around the viewer. Stop YouTube's own WebGL view.
- The embedded player refused to play (error 152); the normal page works.
- During an advertisement show the flat page, and return to 360 afterwards.
- Changing the quality blacks the picture out for seconds. Choose it before going in.

## Lost frames

- **AV1.** YouTube sends AV1 to browsers that say they can play it. Neither phone has a decoder chip for it, so the processor did the work, almost two cores of it. Refusing AV1 (`media.av1.enabled` in Gecko, a page script in WebView) brings VP9:
  on a warm S7 1440p instead of 1080p. The app only does this on phones without such a chip.
- **Too much quality.** Left alone, YouTube chose 1440p60 for a window 720 dots high and lost 55–81 % of the pictures. ReOculus asks for 720p in a window, 1080p on a large cinema screen and 1440p for 360, and goes a step down after
  repeated loss. What somebody picks in YouTube's own menu stays.
- **Ambient light**, YouTube's glow around the video, costs two extra canvases. The app switches it off through the same setting that YouTube's menu uses.

MEASURED on the S7 at 34–39 °C ("dropped frames" in YouTube's "stats for nerds"):

| Video | Lost |
|---|---|
| 360 at 1440p30 | 0–1 % |
| 720p60 in a window | 2–4 %, once 9 % |
| 1080p60, settled | 4–5 % |
| 1440p60, settled | mostly 2–6 % |
| 1440p60, first seconds | 14–50 %, once 90 % |

**Not solved:** of a video with 60 pictures a second only about 40 reach us, at 720p, 1080p and 1440p alike. We show every one the engine hands over, and the processor has room.
Without effect: `gfx.swap-interval.egl` off, higher thread priority, drawing inside the app's own process, less detail for the eyes. Videos with 30 pictures a second arrive complete. If you know why, please open an issue.

## Small things

- With uBlock Origin a YouTube video starts later: 11–26 s with it, 9–13 s without (opened from another site, on the S7).
- Changing the browser's name (user agent) during a load cancels the load. Change it before leaving the page.
- Vimeo did not play in the S7's WebView at all; in Gecko it does.
- Only the last two tabs keep an engine (three on phones with more than 5 GB of memory). The others are a note of their state.
