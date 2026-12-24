# ReOculus

**A new life for the Samsung Gear VR.** Samsung and Oculus have stopped supporting it. ReOculus is a VR home, browser and cinema written from scratch that works with the headset, its controller and its
built-in sensor, without any Samsung or Oculus software.

![ReOculus's browser on a Galaxy S7, as each eye sees it](docs/images/browser.jpg)

## Download

From the [Releases page](../../releases):

| File | For |
|---|---|
| **ReOculus-1.0.0-GalaxyS7.apk** | The app. Tuned for the Galaxy S7 with the Gear VR SM-R325 |
| **ReOculus-Tuner-1.0.0.apk** | Only for [tuning another phone](docs/TUNING.md) |

1. Open the file on the phone and allow the installation.
2. Open ReOculus, then put the phone into the headset.
3. For the controller: press any of its buttons shortly to wake it, and agree when Android asks to connect. **Do not hold its Home button**, that unpairs it.

Works on Android 8.0 or newer with a gyroscope. On phones other than the S7 it starts with guessed lens values; see below.

## What it does

- **Controller** with pointer, touchpad and all buttons. Without one, look at something and tap the headset's pad.
- **Headset sensor (experimental).** Pausing when you take the headset off worked in one version and failed in a later test, so do not count on it. As far as we know, [how to ask the Gear VR's sensor](findings/headset-sensor.md) had not been published before.
- **Browser** on the Firefox engine with tabs, extensions that you can add yourself (none are included), incognito tabs, bookmarks and a full keyboard in English and Arabic.
- **YouTube in 360°**, and a dark **cinema** for ordinary videos.
- **Movable, resizable windows** in five painted worlds, a small game, boxes to throw.
- **VR apps:** opens the Cardboard apps on the phone, adds APK files, and has a small store of free ones.
- **Kind to eyes:** reminders to take a break, warm light, soft edges.
- **Stays steady:** when the phone gets hot, detail goes from the edges first, never from the middle.

## Your phone is not a Galaxy S7?

Then let an AI tune it. Fill in the brackets of [this prompt](prompts/optimize-for-my-phone.md) and give it to a coding agent on a computer with your phone connected. It measures the phone with the tuning app, asks you what you see, and
writes a profile that you can send us, so that the next version knows your phone. By hand it works too: [docs/TUNING.md](docs/TUNING.md).

| Phone | State |
|---|---|
| Galaxy S7 (SM-G930) | Tuned and worn |
| Galaxy A51 (SM-A515) | Early versions were tuned and worn; the current one is untested |
| Others | Waiting for you |

## Good to know

- It follows the turning of head and hand, not their position. The Gear VR cannot do more.
- Original Oculus and Gear VR store apps are not expected to run. Cardboard apps can.
- Videos with 60 pictures a second arrive with about 40 on the S7. [What we know about it](findings/browser-and-youtube.md#lost-frames).
- Samsung's own Gear VR Service may open when the phone is docked. [How to switch it off](findings/android.md#samsungs-gear-vr-service).

**Privacy:** no account, no statistics, nothing is sent to us. Pages, extensions and store downloads come straight from their makers. Speech is handled by the phone's own speech service. Only if you add a key of your own for
[Groq](https://groq.com), a text you ask to have rewritten is sent there.

## For the curious

- [What we found out](findings/README.md): the controller's protocol, the headset's sensor, lens values, performance, YouTube

Help is welcome, above all profiles of other phones and readings from other headsets. Please say what was measured and what was guessed.

## Contributors

- [therealmomen](https://github.com/therealmomen): idea, direction, and testing in the headset
- [Claude](https://github.com/claude), an AI model by Anthropic: code, measurements and texts, through Claude Code

## Licence

ReOculus is free to use, but closed source: [the terms](LICENSE). Parts by others are listed in [THIRD_PARTY.md](THIRD_PARTY.md).

ReOculus is an independent project. It is not made, supported or approved by Samsung, Meta, Oculus, Google or Mozilla. Their names are trademarks of their owners and are only used to say what this works with.
VR can cause discomfort: stop when you feel unwell, and do not use it if the phone becomes too hot to touch.
