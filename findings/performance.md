# Frame rate and heat

A steady picture matters more than a sharp one: late frames make people feel sick. The S7's screen shows 59.7 pictures a second, so everything has to happen in 16.9 ms.

## Rules that came out of it

1. **Find out who is late before changing anything.** Late frames look the same whether the processor or the graphics chip is slow, but need opposite cures. The app times the chip with a fence after the last
   drawing order. MEASURED: YouTube ran at 47 fps while the chip still had only 7 of its 16.9 ms to do. Our first version lowered the sharpness then, which helped nothing and was noticed at once.
   The app now gives up detail only when the chip itself is seen to be full.
2. **Do not paint what has not changed.** MEASURED: every button was painted four times a frame (two eyes, middle and edge), 10–12 ms of processor time. Each window is now painted once into a texture; only what is
   pointed at is drawn live. 3–5 ms remain.
3. **Keep detail where people look.** The middle never gets fewer dots than the screen. Only the far edges and the dust may go.
4. **Do not draw what is hidden.** The wide picture leaves out what the sharp middle covers. The solid inside of web pages is drawn first, without blending or `discard`, so that the chip can skip what is behind it.
5. **Draw at the screen's full resolution.** Samsung phones may be set to less: see [android.md](android.md).
6. **Compile ahead of time.** Android does not do that for debuggable apps. MEASURED: physics was 8 times slower. So measure release builds only, and run `cmd package compile -m speed` after installing.

## Heat

- MEASURED: when warm, Samsung's protection holds the S7's graphics chip at 338–546 of its 650 MHz, already at a battery temperature of about 35 °C. So test warm, not only cool.
- **High use of the chip does not mean it is full.** The phone lowers the clock until the use is high. Only the time per frame tells.
- On the S7, `/sys/devices/14ac0000.mali/` holds `clock`, `utilization` and `dvfs_max_lock`, readable without root.
- YouTube goes on drawing its own 360 view behind ours. With that switched off the chip went from 650 MHz and 70 °C to 260 MHz and 51 °C (at a lower video quality, so not an exact comparison).
- Fewer motion sensor readings (200 a second everywhere): 21 % → 7 % of a processor core.

## Numbers from the Galaxy S7

On a table, not worn, at 34–37 °C, full detail:

| Scene | Pictures a second (of 59.7) |
|---|---|
| Home, painted world | 59–60 |
| YouTube 720p, head turning | 59–60 |
| The same with a second window | 57–60 |
| Cinema | 59–60 |
| YouTube 1440p60 | 57–60 |

Single late frames remain: up to 50 ms, once 135 ms when a window opened. In a real session at 39 °C with a 1440p film the chip was full and the picture fell to about 50 for some 15 s.

One picture for everything, warm at 338 MHz: 0.78 of the screen's detail kept the chip 92 % busy; full detail gave 52 fps, 1.15 gave 44. With a separate middle at full detail it was 72 % busy.

## Tried without gain

- 4× multisampling on the A51's Mali-G72: about 42 fps. The chip's own cheap kind (`EXT_multisampled_render_to_texture`) needs native code; not tried.
- Four samples per dot for the kept window textures: the chip then needed 25–31 ms.
- Web pages drawn 1600 instead of 1280 dots wide: no visible gain at the usual window size.
