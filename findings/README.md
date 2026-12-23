# What we found out

Everything here was learned while building ReOculus: by measuring on real devices, by reading public sources, or by guessing. Those are not the
same, so every page marks them:

| Mark | Meaning |
|---|---|
| **MEASURED** | We saw it on a real device, and say how. |
| **RESEARCH** | Somebody else published it, or it was read from their software. The source is named. |
| **LIKELY** | Fits what we saw, but was not proven. |
| **GUESS** | An idea. Check it before building on it. |

| Page | About |
|---|---|
| [controller.md](controller.md) | The Gear VR controller (ET-YO324) over Bluetooth: packets, clock, axes, and what never to send |
| [headset-sensor.md](headset-sensor.md) | The headset's own "is it being worn" sensor over USB. We know of no other description of it |
| [optics.md](optics.md) | Lens and screen values, and how the picture is bent |
| [performance.md](performance.md) | Heat, frame rate, and what made the picture steady on a 2016 phone |
| [browser-and-youtube.md](browser-and-youtube.md) | A browser inside a VR app, 360 video, dropped frames, uBlock Origin |
| [android.md](android.md) | Installing apps, screen resolution, Wi-Fi and Bluetooth, Samsung's services |

**The devices:** Galaxy S7 (SM-G930F, Exynos, Mali-T880 MP12, Android 8.0), Galaxy A51 (SM-A515F, Exynos 9611, Mali-G72, Android 13),
Gear VR SM-R325, controller ET-YO324. One of each, so a result may not hold for every unit. The work was done in December 2026.
