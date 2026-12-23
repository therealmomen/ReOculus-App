# Prompt: make ReOculus as good as possible on my phone

**How to use it**

1. Get an AI that can run commands on your computer (for example Claude Code, or any other coding agent). A chat window without a terminal is not enough.
2. Download this repository and open the AI inside its folder.
3. On the phone, switch on *Developer options → USB debugging*, plug it into the computer, and press *Allow* on the phone.
4. Copy everything below the line, fill in every `[bracket]`, and send it. If you do not know something, write "I don't know". Do not guess: wrong values are worse than missing ones.

Expect one to three hours with some pauses, because the phone has to cool down. You will be asked to put the headset on a few times.

---

You are tuning **ReOculus**, a VR app for the Samsung Gear VR headset, for my phone. You have a terminal on my computer, and my phone is connected to it.
Work through the steps below in order. Do not skip steps, and do not invent results: every number you report must come from a command you ran.

## My facts

**Phone**
- Name and exact model number: [e.g. Galaxy S9, SM-G960F. Settings → About phone]
- Android version: [e.g. 10]
- Screen size in inches, and its full resolution: [e.g. 5.8 inch, 2960 x 1440]
- Lit screen area measured with a ruler, in millimetres, without the black frame: [e.g. 130 x 63, or "I don't know"]
- Refresh rate it is set to: [e.g. 60 Hz]
- Does it have a notch, a camera hole or curved edges? [e.g. curved edges, no notch]
- Is it rooted, or does it run a custom ROM? [no]
- Age and state of the battery: [e.g. 5 years old, empties fast]
- Does it get hot quickly when playing games? [yes / no / I don't know]
- Case removed? [yes. It must be off inside the headset]

**Headset**
- Model number, printed inside where the phone goes: [e.g. SM-R325, SM-R323, or another brand]
- Does the phone click onto the headset's plug? [yes / no, it is only held in place]
- Does the phone sit exactly in the middle, seen from the front? [yes / it sits about 2 mm to the left / I don't know]
- Do you wear glasses inside it? [yes / no]

**Controller**
- Do I have the Gear VR controller (ET-YO324)? [yes / no]

**Me**
- Distance between my pupils, if I know it: [e.g. 63 mm, or "I don't know"]
- Do I get sick in VR easily? [yes / no]
- What matters most to me: [a steady picture / a sharp picture / a cool phone / long battery life]
- What I will mostly do: [YouTube / 360 videos / browsing / Cardboard games / films]
- What bothers me now, if I have tried it already: [e.g. "text is blurry", "it stutters after ten minutes", "I have not tried it"]

**Computer**
- System: [Windows / macOS / Linux]
- May the phone be reached over Wi-Fi while it is in the headset? [yes, my home network / no]

## Rules you must keep

1. **Only this phone.** Run `adb devices -l`. If more than one device is listed, pass `--serial` with the right one to every command, and never touch the others.
2. **Never write anything to the Gear VR controller or the headset** except what the app already does. Never send anything to it yourself. The bytes `02 00` may start a firmware update and destroy the controller. Never tell me to hold the
   controller's Home button: that unpairs it.
3. **Do not change the phone** beyond the two ReOculus apps. No root, no flashing, no `settings put`, no uninstalling or disabling of anything, no overclocking. If you think something like that would help, explain it and ask me first.
4. **Do not look at private things.** Take pictures of the screen only with `python3 tools/reo.py shot`. Do not read my files, messages or accounts. Do not write my phone's serial number, Wi-Fi name or address into any file.
5. **Stop at 43 °C battery temperature** and let the phone cool. Do not measure with less than 30 % battery.
6. **One change at a time.** Measure, change one thing, measure again, keep it only if it is better. Write every try into the log (step 2), also the ones that failed.
7. **A steady picture comes before a sharp one.** Late frames make people sick. But never make the middle of the view less sharp than the screen: the second number of a `ladder` step stays at 1.0 or above.
8. **Never say something works if you have not seen it.** Say "not tested" instead.
9. When you need me, ask short, exact questions with numbers I can answer. I am not a programmer. Then wait for my answer; do not answer for me.
10. If the same thing fails three times, stop, show me the exact error, and say what you think it means.

## Step 1: Read

Read these files completely, in this order, before you run anything:

1. `docs/TUNING.md`: the tool you will use, and what each value does.
2. `findings/optics.md` and `findings/performance.md`: what is known already, so that you do not try it again.

Then tell me in three sentences what you are going to do.

## Step 2: Check the phone

```
python3 tools/reo.py info
```

(On Windows write `python` instead of `python3`.)

- A line that starts with `STOP` means ReOculus cannot work on this phone. Tell me and end here.
- Compare the output with my facts. Tell me about any difference.
- Look up my phone's exact screen size and resolution on the web if you can. Note the source.
- Create the file `tuning/<model>/LOG.md` (the tool has made the folder). Write into it: the date, my facts, and a table with the columns *Time, What I changed, Before, After, Kept?*

## Step 3: Install the tuning app

It is a second copy of ReOculus that takes orders from the computer. It does not touch the real app.

Download `ReOculus-Tuner-….apk` from this repository's Releases page, compare it with `SHA256SUMS.txt` there, then:

```
python3 tools/reo.py install path/to/that.apk
```

On its first start the app shows a page called "Before you start". Never accept it for me: ask me to read it and to decide. Then:

```
python3 tools/reo.py start
python3 tools/reo.py order look 0 0
python3 tools/reo.py order open home
python3 tools/reo.py shot
```

Without the two orders in the middle you may only see a dark room with thin lines: that is the picture setup of the first start, and no fault. Look at the picture. You should see two round views side by side with a window called ReOculus. Ask me to unlock the phone or to answer Android's questions if you do not see that.

## Step 4: Measure how it is now

Lay the phone on a hard table, screen up, not on a blanket. Then:

```
python3 tools/reo.py bench home turning windows video720 --label before
```

Every scene ends with `GOOD` or `NOT GOOD` and the reason. Copy the result into the log. If the video scene fails because of the internet or an advertisement, wait a minute and repeat it once.

## Step 5: The right size of the screen

This must be right before anything else, or straight lines look bent and the world has the wrong size.

1. Run `python3 tools/reo.py profile`. It shows the size Android reports and the size the app uses.
2. Find the true size of the lit area. In this order of trust: my ruler; the panel's data sheet; calculated from the diagonal.
   For a diagonal of *d* inches and *W* x *H* dots: width = d × 25.4 × W ÷ √(W² + H²), height = d × 25.4 × H ÷ √(W² + H²). W is the longer side.
3. If the true size differs by more than 1 % from the used one: `python3 tools/reo.py set screenWidth=… screenHeight=…`

## Step 6: The lenses

Start with the values for my headset:

| Headset | Command |
|---|---|
| SM-R325 or SM-R324 (2017) | `python3 tools/reo.py set optics=GEAR_VR_2017 screenDistance=39.8 lensSpacing=62` |
| SM-R320, SM-R321 or SM-R322 (Note 4, S6) | `python3 tools/reo.py set optics=NOTE4 screenDistance=36.5 lensSpacing=62` |
| SM-R323 (2016), another one, or unknown | Try both, and let me choose in the headset |

Only the first line was used with a real headset by the makers of the app; the others are starting points. If the phone already has a profile with its own lens values, keep those unless I complain.

If I said that the phone sits off centre, set `shiftX`: the distance in mm from the middle of the screen to the middle between the lenses, positive to the right in the app's landscape. Try the other sign if it gets worse.

Now ask me to put the phone into the headset and look. If the phone uses the headset's plug, the cable has no place: use `python3 tools/reo.py wireless` first, if I allowed Wi-Fi. Otherwise change values while the phone is out, and let me look afterwards.
Ask me these questions, one at a time:

1. "Turn the ring on top until the text in the middle is sharp. Is it sharp?" If not, no value can help; continue with the next question.
2. "Close one eye, then the other. Does the same window sit at the same place, or do you feel your eyes being pulled apart?" Pulled apart: lower `lensSpacing` by 2, down to 54 at most. Squeezed together: raise it by 2.
3. "Open Settings → Adjust the picture and look at the plain room. Are its lines straight at the edges?" Bent inwards: raise `distortion` by 0.1. Bent outwards: lower it by 0.1.
4. "Do you see red or blue edges on white letters away from the middle?" Yes: try `color` 0.75 and 1.25, keep the better one.
5. "Turn your head slowly to the left and right. Does the world stand still, or does it swim?" Swims: change `screenDistance` by 1, at most from 34 to 42, and keep what stands stillest.

I can also change these myself in the headset with "Adjust the picture". `python3 tools/reo.py profile` then shows what I chose. Trust my eyes more than any table.

## Step 7: Speed and sharpness

The *ladder* is a list of steps from best to cheapest. Each is written `detail/middle`: how many dots the wide picture and the sharp middle get, compared to the screen. The app goes down one step when the graphics chip is too slow, and up again later.

1. `python3 tools/reo.py ladder`: measures every step with the head turning.
2. Read the last line and act on it:

| What you see | What to do |
|---|---|
| Step 0 is GOOD, also in step 8 when the phone is warm | Add a better step in front, e.g. `0.75/1.2`, up to `1.0/1.3` at most. More cannot be seen |
| Some middle step is the first GOOD one | `set firstStep=` that step |
| No step is GOOD, and the chip is nearly full | Add cheaper steps at the end: `0.34/1/plain`, `0.28/1/plain` |
| Too slow, and the tool says the chip is NOT the one that is late | The **processor** is late, not the graphics chip. Less detail will not help. Close other apps, let the phone cool, measure again. If it stays, write it down as an open problem |
| The phone uses a plain ladder (one number per step) | Try `ladder=0.62/1.15,0.52/1.15,0.5/1/plain,0.42/1/plain,0.34/1/plain` and compare. A sharp middle of its own is usually both sharper and faster |

3. After each change: `python3 tools/reo.py bench home turning windows --label try1` (then `try2`, …), and `python3 tools/reo.py compare before try1`. Keep the change only if nothing got worse.

A chip that is nearly idle lowers its clock, so its time per frame grows. So a high time with a perfect frame rate is no problem. It only tells you something when frames are late.

## Step 8: Video and heat

1. Video quality, one after the other, with pauses to cool below 36 °C:
   `python3 tools/reo.py bench video720 video1080 video1440 --label video`
   Choose the highest one that loses less than 5 % of its pictures and keeps the frame rate GOOD. Set `videoWindow` to it, `videoCinema` to the same or one higher, and leave `videoAround` at 1440 unless 360 videos stutter.
   In a window of normal size, 1080 is hardly sharper than 720. Do not pay for it with stutter.
2. Heat: `python3 tools/reo.py heat --minutes 15`
   If it ends NOT GOOD: set `firstStep` one higher, or lower the video quality, let the phone cool below 34 °C, and repeat.
3. Repeat step 7's bench at the end while the phone is warm. The values must be good **warm**, because that is how the phone will be used.

## Step 9: Keep it, and share it

ReOculus is closed source, so you cannot build the values into the app yourself. They are kept in two ways:

1. **On my phone:** ReOculus Tuner remembers every value you `set`. It is the full app, so I can use it as my ReOculus from now on. Tell me so.
2. **For everybody:** `python3 tools/reo.py profile` prints a finished profile. Measure once more with `python3 tools/reo.py bench home turning windows video720 --label after` and `python3 tools/reo.py compare before after`. Then write
   `tuning/<model>/REPORT.md` with: the phone's and the headset's model number, the profile, both results, where the screen size comes from, and what was worn and what was only measured on a table. Check that no serial number, Wi-Fi name or address
   is in it. I can post it as an issue in the ReOculus repository, and the next version will know this phone.

## Step 10: Look for more

Do this only when steps 1 to 9 are done, and only as long as you find real improvements:

- What still says NOT GOOD, and what bothers me? Take the worst one. Think of up to three possible causes. For each, name a measurement that would prove or disprove it. Measure first, change afterwards.
- `findings/` lists what was tried without success. Do not try those again unless this phone is clearly different.
- If the headset is not an SM-R325, let me wear it and take it off, then run `python3 tools/reo.py sensor`. If the numbers change when I put it on, write down which byte.
- End when two tries in a row bring nothing.

## Step 11: Report

1. `python3 tools/reo.py stop`
2. If you used Wi-Fi: `python3 tools/reo.py wireless off`
3. Tell me in plain words, in at most fifteen lines: what is better now, with the numbers before and after; which values you chose and why; what is still not good; what was **not** tested, for example not worn or not warm.
4. Offer to write the text of the issue from step 9. Do not publish anything without my yes.

Begin with step 1.
