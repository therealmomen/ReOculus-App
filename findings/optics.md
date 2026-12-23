# Lenses and screen

A Gear VR lens bends the picture and splits its colours. The app draws each eye, then bends the picture the opposite way.
Four things have to be right for each phone: the size of the lit screen in millimetres, how far apart the lenses are, how strongly they bend, and whether the phone sits off centre.

## Values

| | Galaxy S7 | Galaxy A51 |
|---|---|---|
| Source | RESEARCH: Oculus's entry for this phone | RESEARCH: Oculus's Note 4 entry as a start, then tuned by eye |
| Lit screen | 112.64 × 63.36 mm | 150.4 × 67.7 mm |
| Millimetres per tangent | 39.8 | 36.5 |
| Between the lens centres | 62 mm | 58 mm by default; one tester settled on 53.5 |
| Phone off centre | 1.35 mm | unknown |
| Curve | `GEAR_VR_2017` | `NOTE4` |

The curve is the magnification at the squared radius 0, 0.1 … 1.0:

- `GEAR_VR_2017`: 1, 1.028, 1.0614, 1.1022, 1.1532, 1.2154, 1.2939, 1.4002, 1.5476, 1.7573, 2.025; colours −0.006, −0.01, 0.009, 0.01
- `NOTE4`: 1, 1.029, 1.0565, 1.088, 1.127, 1.175, 1.232, 1.298, 1.375, 1.464, 1.570; red −0.6 %, blue +1.4 %

**Where they come from.** The 2017 numbers are the entry "Use S7 & GVR2017 Headset Distortion" in Oculus System Driver 9.0.0.232.450 (April 2020,
[archive.org](https://archive.org/details/oculus-media-plugin-1.0)), read on a computer from `libvrapiimpl.so` at `0x102508`. Its S10 and SM-R325 entry holds the same lens numbers.
The Note 4 numbers are from `HmdInfo.cpp` in [VRLib](https://github.com/SoylentGraham/VRLib). Only the numbers are used, no code.

**Assumed, not read:** a smooth Catmull-Rom curve between the points; which colour number is which (as in LibOVR); and that the 1.35 mm go to the same side as in our landscape.
A person wearing the S7 was very happy with the picture, but had set the lens spacing to 55 mm instead of 62 and the field of view to its widest. On the A51 the same person chose 53.5. So 62 is Oculus's number, not proven to be the comfortable one.

## What we learned

- **Android's own screen size cannot be trusted.** Phones report a rounded or wrong density. Look the panel up, or measure the lit area with a ruler.
- **Lens spacing that is too wide pulls the eyes apart.** At 62 mm on the A51 a tester felt one eye looking left and the other right; 53.5 mm was better, but not relaxed. Oculus measured
  about 63 mm between the lenses, so GUESS: the phone sat off centre. Correct that (`shiftX` in the tuning app) before forcing the spacing.
- **These lenses are only sharp in the middle.** So the S7 draws the middle 25° to each side as a picture of its own, at 1.15 times the screen's detail, and the rest at about half. That looks sharper
  and costs less than one picture for everything (see [performance.md](performance.md)).
- Soft dark edges help the eyes to rest in the middle.
- **Seen detail:** about 14 dots per degree on the S7 and 10 on the A51 (calculated). For reading, large windows and large letters matter more than anything else.
- More field of view than the lens really shows can only be had by squeezing the world, which can make it swim when the head turns. The setting allows a fifth at most.
