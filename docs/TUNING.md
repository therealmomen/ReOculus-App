# Tuning ReOculus for a phone

ReOculus runs on other phones than the ones it was made for, but with guessed values. Tuning replaces the guesses. You can do it by hand with this page, or let an AI do it with
[the prompt](../prompts/optimize-for-my-phone.md).

**What you need:** the phone with USB debugging on, `adb`, Python 3.8 or newer, and `ReOculus-Tuner-….apk` from the [Releases page](../../../releases).

## How it works

- **ReOculus Tuner** (`com.reoculus.tuner`) is the same app, installed beside the real one. It takes orders from the computer: look there, open that, use this value. Only a computer connected with adb can give them.
- **`tools/reo.py`** sends those orders, reads the app's measurements, and says what is good and what is not.
- The result is a **profile**: a few lines that you send to us, so that the next version of ReOculus knows your phone. Until then ReOculus Tuner keeps your values, and you can simply use it as your app.

## The commands

| `python3 tools/reo.py …` | |
|---|---|
| `info` | Which phone this is and whether anything speaks against it |
| `install FILE.apk` | Installs the tuning app |
| `start`, `stop` | Opens it (volume off), closes it (volume back, screen off) |
| `bench [scenes]` | Measures. Scenes: `home turning windows video480 video720 video1080 video1440` |
| `ladder` | Measures every step of detail and names the best one that is smooth |
| `heat --minutes 15` | Plays a video for a while and shows what heat does |
| `compare before after` | Two saved results of `bench` side by side |
| `keys` | Every value that can be changed |
| `set name=value …`, `unset name`, `unset all` | Changes values and restarts the tuning app |
| `profile` | The values in use, ready to be sent |
| `shot` | A picture of the screen, only while the tuning app is in front |
| `order …` | Any single order, e.g. `order hit home Browser`, `order look 0.4 0`, `order state` |
| `sensor` | What the headset's own sensor has said |
| `wireless`, `wireless off` | Works over Wi-Fi, because the headset takes the phone's socket |
| `allow-resolution` | Lets the tuning app use the screen's full resolution on phones that are set to less |

Several phones connected? Put `--serial …` before the command. Results are kept in `tuning/<model>/`.

## The values

**Screen and lenses.** Get these right first; everything else is seen through them.

| Name | Meaning |
|---|---|
| `screenWidth`, `screenHeight` | The lit area in mm, landscape. Measure it; Android's own numbers are often wrong |
| `optics` | The curve of the lenses: `GEAR_VR_2017` or `NOTE4` |
| `screenDistance` | How strongly the lenses enlarge. Larger makes the world look smaller |
| `lensSpacing` | Between the lens centres. Too large pulls the eyes apart |
| `shiftX`, `shiftY` | How far the middle between the lenses lies from the screen's centre. For phones that sit off centre |
| `eyeSpacing` | Between the wearer's pupils. Changes how large things feel |
| `distortion`, `color` | Strength of both corrections; 1 is Oculus's own |
| `sharpness` | How much edges are lifted, 0 to 2 |

**Speed.** `ladder` is a list of steps from best to cheapest, such as `0.62/1.15,0.5/1/plain`:

- First number: dots of the wide picture, compared to the screen.
- Second number: dots of the middle 25° to each side, drawn on its own. Leave it out for one picture per eye. Keep it at 1 or more: that is where people look.
- `plain`: without falling dust.

`firstStep` is the step it starts on. The app goes down when the graphics chip is too slow, and up again when there is room.

**Video.** `videoWindow`, `videoCinema`, `videoAround`: 1440, 1080, 720 or 480 lines.

## Reading the numbers

- **fps** should be the screen's own rate. Below 97 % of it people notice.
- **worst frame:** single ones up to 50 ms happen when something opens. Many are bad.
- **chip:** how long the graphics chip works on one frame. At 60 Hz it has 16.7 ms. Phones slow the chip down until it is just fast enough, so a high number alone means nothing: the S7 shows 14.7 ms on an idle home screen at a perfect frame rate. It only counts when frames are late: over 85 % the chip is the cause, below that it is not.
- **step:** where on the ladder the app is, 0 is the best.
- **lost:** YouTube's own "dropped frames". The first seconds are always bad and are left out.
- **web pictures/s:** new pictures from the browser. About 40 of 60 is what the S7 reaches ([why is not known](../findings/browser-and-youtube.md)).

Measure **cool and warm**. Below 34 °C a phone shows its best side; people wear it at 38 to 40 °C.

## Sending your profile

Open an [issue](../../../issues) with what `profile` prints, the last `bench` before and after, your phone's and your headset's model number, and what was worn and what was only measured on a table. Leave out serial numbers and Wi-Fi names; the tool never prints them into its files.
