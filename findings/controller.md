# The Gear VR controller (ET-YO324)

## Safety first

- **Only three things may ever be written to it:** `01 00` (start), `04 00` (stay awake) and `00 00` (stop), all to the characteristic ending in `d282`.
- **Never write `02 00`.** RESEARCH: [jsyang's notes](https://jsyang-ca.pages.dev/hacks/gear-vr-rev-eng) call it a possible firmware update mode. Nobody should find out on their only controller.
- `08 00` ("VR mode") stopped the stream when we tried it (MEASURED). It is of no use.
- Do not write to `FEF5`, `2A32` or `2A4C`, and do not try out byte values in a loop.
- **Do not hold the Home button long.** MEASURED: the pairing was lost after it. In the app Home acts on the press, so nobody has a reason to hold it.

## Talking to it

| | |
|---|---|
| Service | `4f63756c-7573-2054-6872-65656d6f7465` |
| Notifications | `c8c51726-81bc-483b-a052-f7a14ea3d281` |
| Commands | `c8c51726-81bc-483b-a052-f7a14ea3d282` |

Connect, ask for an MTU of 185, discover services, switch on notifications, write `01 00`. Repeat `04 00` every 3 s. It then sends about 69 packets a second (MEASURED).

## The 60-byte packet (little-endian)

| Bytes | Meaning | How sure |
|---|---|---|
| 0–15, 16–31, 32–47 | Three motion samples: u32 time in µs, i16 acceleration x y z, i16 turning rate x y z | MEASURED |
| 48–53 | Compass, i16, in the order y, x, z, times 0.06 µT | RESEARCH; ours read about 440 µT, ten times the Earth's field, so useless without calibration |
| 54–56 | Touchpad x and y, 10 bits each, 0–315. 0,0 means no finger. x grows to the right, y towards the handle | MEASURED |
| 57 | Temperature | LIKELY |
| 58 | Buttons: 1 trigger, 2 Home, 4 Back, 8 pad click, 16 volume up, 32 volume down; `0x40` = idle | MEASURED |
| 59 | Unknown | – |

- Acceleration: 2048 counts per g (at rest we read 1.04–1.05 g). Turning rate: 14.285 counts per degree per second (assumed, not measured on its own).
- Axes: x right, y out of the tip, z up out of the touchpad. RESEARCH, then confirmed: a left turn, tip up and a clockwise roll each read 80–90° the right way.

## Things that cost us time

- **The clock wraps after 419,430,400 µs (about 7 minutes)**, not after 2³² µs. MEASURED in three recordings; public notes say 71.6 minutes. Code that expects 2³² sees a step of more than an hour.
- **The clock runs about 0.8 % slow** against the phone's (1.0077–1.0087 in two recordings).
- **Each packet holds three samples, 4.8 ms apart.** Giving the first one no time step loses a third of all turning.
- The first 30 or so packets can be old; we saw a jump of 9.1 s. Reset the filter at large gaps.
- Packets come unevenly: typically 20 ms late, every tenth over 60 ms, and 105–190 ms are missing every few seconds. Bridge that, and treat only longer gaps as lost.
- The shortest press lasted 3 packets (45 ms). Read the buttons before throwing any packet away. Byte 58 reads `0x00` on release, then `0x40`; look at the low six bits only.
- A finger put down elsewhere jumps over 200 counts between packets: more than 100 is a new touch, not a swipe.
- Short packets mean it left the sensor mode: send `01 00` again.
- It falls asleep after one to two minutes without touch, even with `04 00`. Connecting then fails with status 133. A short press of a button wakes it, and it streams half a second after the link returns.

## Making it feel right

- **There is no position, only direction.** The app mixes Google's arm model (where a hand would be) with the acceleration (quick moves).
- **Prediction** looks past the uneven packets. Replaying a recording: aiming error 7.8° → 5.5° while moving.
- **Pressing moves the hand.** MEASURED: the aim slips by 1.07° (median) in the 0.1 s before a trigger or pad press. The app therefore counts a press where the hand pointed 0.1 s earlier.
- **Recentring while lying down:** if the head is more than 15° from upright, the whole room turns with the person; otherwise the floor stays level.

## Sources

[gearvr-controller](https://docs.rs/crate/gearvr-controller) (the best public description), [gearVRC](https://github.com/uutzinger/gearVRC),
[jsyang's notes](https://jsyang-ca.pages.dev/hacks/gear-vr-rev-eng).
