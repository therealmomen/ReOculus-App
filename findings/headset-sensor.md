# The headset's own sensor (Gear VR SM-R325)

The Gear VR knows whether a face is in front of its lenses. When we looked, we found no public description of how to ask it, so here is one.
It works **without Samsung's Gear VR Service**; that was switched off the whole time.

## How to ask

The headset is a USB device, `04E8:A500` (the app also accepts `A501`, untested), with three HID interfaces.

| | |
|---|---|
| Request | HID `GET_REPORT` (request type `0xA1`, request `0x01`) |
| Report | feature report `0x31`, so `wValue = 0x0331` |
| Interface | 0 |
| Answer | 24 bytes |
| To start it | nothing; no command has to be sent |

In Android's words:

```kotlin
val answer = ByteArray(24)
connection.claimInterface(device.getInterface(0), true)
connection.controlTransfer(0xA1, 0x01, 0x0331, 0, answer, answer.size, 200)
val worn = answer[16].toInt() == 1
```

We only ever read. Nothing is written to the headset, and nobody should need to.

## What it says

Example: `31 13 01 00 | 1e 37 00 00 | f3 19 00 00 | 00 02 00 00 | 00 | 05 | 03 00 02 22 02 00`

| Byte | Meaning | How sure |
|---|---|---|
| **16** | **1 while worn, 0 while not**, within half a second | MEASURED: right at some forty changes in three worn sessions |
| 13 | Goes up by one at every change of byte 16, also at ones too short to be read | MEASURED |
| 14 | Counts touches of the headset's touchpad: one when a finger comes down, one when it lifts | LIKELY; one long touch was compared with Android's own touch events |
| 20 | 22 normally, 20 while a finger lies on the pad | LIKELY |
| 4–7, 8–11 | Two clocks counting up | LIKELY |
| 17 | Trembles between 2 and 8 | GUESS: the raw closeness |
| others | Unknown | – |

RESEARCH: that byte 16 of report `0x31` is the one to look at came from reading how Samsung's own software gets its answer (`SensorModule.nativeVrGetProximity`). The rest came from watching.

Interface 0 also sends 64-byte reports by itself; they are not decoded. Interfaces 1 and 2 sent nothing. The headset's touchpad arrives as ordinary touches on the phone's screen.

## Using it well

- **Wait a second before believing "off".** The sensor loses the face for a moment when the headset is moved. "On" can be believed at once.
- **Let a button overrule it** until it sees a face again. A sensor that is wrong must not lock anybody out.
- Android asks for permission when the phone is docked. With an intent filter for `USB_DEVICE_ATTACHED` the person can tick "always".
- Without an answer (no permission, another headset) stillness can stand in. MEASURED: a phone on a table turns at most 0.0005 rad in 1.5 s. ASSUMED: a head always moves more.

ReOculus pauses what plays and goes dark a second after the headset comes off, and goes on when it is put back. After three minutes the screen may go off;
for an hour, putting the headset on switches it on again. Tested with a made-up sensor on the S7, then found to work very well by the person wearing the real one. **In a later test of 1.0.0 the same person found it did not work.** We have not looked for the cause.
Whether Android lets the sensor be asked for that whole hour is not tested.

## Watching it on another headset

A docked phone has no free socket for a computer, so the app also writes what the headset says to `Android/data/<app>/files/headset.txt`.
Wear it, take it off, and read the file afterwards: `python3 tools/reo.py sensor` (with the tuning app). If your headset answers differently, please open an issue with those lines.
