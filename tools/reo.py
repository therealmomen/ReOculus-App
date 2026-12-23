#!/usr/bin/env python3
"""Measures and tunes ReOculus on a connected phone, through the tuning app (com.reoculus.tuner).

Needs Python 3.8 or newer and adb. No other packages. "python3 tools/reo.py" alone lists the commands;
docs/TUNING.md explains how to use them. It only ever talks to one phone and only changes the tuning app,
apart from the media volume while measuring and what the commands "wireless" and "allow-resolution" say.
"""
import argparse, json, os, re, statistics, subprocess, sys, time, uuid
from pathlib import Path

APP = "com.reoculus.tuner"
ROOT = Path(__file__).resolve().parent.parent
MEMORY = Path.home() / ".cache/reoculus-tuning"
VIDEO = "https://www.youtube.com/watch?v=aqz-KE-bpKQ"  # Big Buck Bunny, 60 pictures a second, up to 4K
SCENES = {
    "home": "home window, head still",
    "turning": "home window, head turning all the time",
    "windows": "home and settings open, head turning",
    "video480": "YouTube in a window, 480p", "video720": "YouTube in a window, 720p",
    "video1080": "YouTube in a window, 1080p", "video1440": "YouTube in a window, 1440p",
}


class Trouble(Exception):
    pass


def run(args, timeout=60, check=True, binary=False):
    try:
        r = subprocess.run(args, capture_output=True, timeout=timeout)
    except FileNotFoundError:
        raise Trouble(f"{args[0]} is not installed or not in the PATH")
    except subprocess.TimeoutExpired:
        raise Trouble(f"no answer after {timeout} s: {' '.join(map(str, args[:6]))}")
    if check and r.returncode:
        raise Trouble((r.stderr or r.stdout).decode(errors="replace").strip()[:600] or f"{args[0]} failed")
    return r.stdout if binary else r.stdout.decode(errors="replace")


class Phone:
    def __init__(self, serial):
        lines = [l.split() for l in run(["adb", "devices", "-l"]).splitlines()[1:] if l.strip()]
        ready = [l for l in lines if len(l) > 1 and l[1] == "device"]
        if serial:
            if serial not in [l[0] for l in ready]:
                raise Trouble(f"{serial} is not connected and allowed")
            self.serial = serial
        elif len(ready) == 1:
            self.serial = ready[0][0]
        elif not ready:
            waiting = [l for l in lines if len(l) > 1 and l[1] == "unauthorized"]
            raise Trouble("the phone is connected, but nobody has pressed Allow on its screen yet" if waiting else
                          "no phone connected: switch on USB debugging in the developer options and plug it in")
        else:
            listing = "\n".join("  " + " ".join(p for p in l if p[:6] not in ("transp", "device")) for l in ready)
            raise Trouble(f"several phones are connected; say which one with --serial:\n{listing}")
        self.model = self.prop("ro.product.model")

    def adb(self, *args, **kw):
        return run(["adb", "-s", self.serial, *map(str, args)], **kw)

    def shell(self, command, **kw):
        return self.adb("shell", command, **kw).replace("\r", "").strip()

    def prop(self, name):
        return self.shell(f"getprop {name}")

    @property
    def folder(self):
        f = ROOT / "tuning" / (re.sub(r"[^A-Za-z0-9._-]+", "-", self.model) or "phone")
        f.mkdir(parents=True, exist_ok=True)
        return f

    def running(self):
        return bool(self.shell(f"pidof {APP}", check=False))

    def order(self, text, wait=8.0):
        """Sends one order to the tuning app and returns its answer."""
        if not re.fullmatch(r"[\w ./:?=&%,+@#~-]+", text):
            raise Trouble(f"that order holds signs that are not allowed: {text}")
        if not self.running():
            raise Trouble('the tuning app is not running: "reo.py start" first')
        mark = uuid.uuid4().hex[:8]
        self.shell(f"am broadcast -a {APP}.ORDER -p {APP} --es id {mark} --es do '{text}'")
        until = time.time() + wait
        while time.time() < until:
            for line in self.adb("logcat", "-d", "-v", "raw", "-s", "ReOculusTuner:I").splitlines():
                if mark in line:
                    answer = json.loads(line)
                    answer.pop("id", None)
                    if not answer.pop("ok", False):
                        raise Trouble(f"{text}: {answer.get('error')}")
                    return answer
            time.sleep(0.25)
        raise Trouble(f'no answer to "{text}". Is the screen on and the tuning app in front?')

    def battery(self):
        text = self.shell("dumpsys battery")
        def number(name):
            m = re.search(rf"^\s*{name}: (-?\d+)", text, re.M)
            return int(m[1]) if m else 0
        return number("level"), number("temperature") / 10

    def volume(self, to=None):
        order = f"--set {to}" if to is not None else "--get"
        for tool in ("cmd media_session volume", "media volume"):
            out = self.shell(f"{tool} --stream 3 {order} 2>&1", check=False)
            m = re.search(r"volume is (\d+)", out)
            if m:
                return int(m[1])
        return None

    def crash(self):
        out = self.adb("logcat", "-d", "-b", "crash", check=False)
        at = out.rfind(f"Process: {APP}")
        return "\n".join(out[at:].splitlines()[:12]) if at >= 0 else ""


# --- What it measures -------------------------------------------------------

def listen(phone, seconds):
    """What the app's log says during that time."""
    phone.adb("logcat", "-c")
    time.sleep(seconds)
    if not phone.running():
        raise Trouble("the tuning app stopped while measuring.\n" + phone.crash())
    log = phone.adb("logcat", "-d", "-v", "raw", "-s", "ReOculus:I")
    frames = re.findall(r"vr fps=([\d.]+) worst=(\d+)ms slow=(\d+) eye=(\w+) \S+ web=(\d+)", log)
    if not frames:
        raise Trouble("the app reported no pictures. Is the screen on, unlocked, and the tuning app in front?")
    chip = [float(x) for x in re.findall(r"graphics chip takes ([\d.]+) ms", log)]
    levels = [int(x) for x in re.findall(r"detail level (\d+)", log)]
    videos = [(int(a), int(b), int(c)) for a, b, c in re.findall(r"video (\d+)p, (-?\d+)% of (\d+) frames dropped", log)]
    fps = [float(f[0]) for f in frames]
    out = {
        "seconds": seconds, "fps": round(statistics.mean(fps), 1), "fpsLowest": min(fps),
        "worstFrameMs": max(int(f[1]) for f in frames), "lateFrames": sum(int(f[2]) for f in frames),
        "eyePicture": frames[-1][3], "chipMs": round(statistics.median(chip), 1) if chip else None,
        "detailStep": levels[-1] if levels else None, "detailSteps": sorted(set(levels)),
        "webPictures": round(statistics.mean(int(f[4]) for f in frames)),
    }
    if videos:
        total = sum(v[2] for v in videos)
        out["videoLines"] = videos[-1][0]
        out["videoDropped"] = round(sum(v[1] * v[2] for v in videos) / total, 1)
    return out


def refresh(phone):
    text = phone.shell("dumpsys display")
    m = re.search(r"mActiveModeId=(\d+)", text) or re.search(r"\bmodeId (\d+)", text)
    if m:
        r = re.search(rf"\{{id={m[1]}, width=\d+, height=\d+, fps=([\d.]+)", text)
        if r:
            return round(float(r[1]), 1)
    m = re.search(r"fps=([\d.]+)", text) or re.search(r"([\d.]+) ?fps", text)
    return round(float(m[1]), 1) if m else 60.0


def verdict(r, hz):
    """Words instead of numbers, so that nobody needs to guess what is good."""
    bad = []
    if r["fps"] < 0.97 * hz:
        bad.append(f"too slow: {r['fps']} of {hz} pictures a second")
    if r["fpsLowest"] < 0.9 * hz:
        bad.append(f"dips to {r['fpsLowest']}")
    if r.get("videoDropped", 0) > 8:
        bad.append(f"video loses {r['videoDropped']} % of its pictures")
    full = r["chipMs"] and r["chipMs"] > 0.85 * 1000 / hz
    # A smooth picture with a "full" chip is no fault: phones slow the chip down until it is just fast enough.
    if bad and r["chipMs"]:
        bad.append(f"the graphics chip needs {r['chipMs']} of {1000 / hz:.1f} ms, so " + ("it is the one that is late" if full else "it is NOT the one that is late: less detail will not help"))
    return "GOOD" if not bad else "NOT GOOD: " + "; ".join(bad)


def show(name, r, hz):
    extra = f", video {r['videoLines']}p lost {r['videoDropped']} %, {r['webPictures']} web pictures/s" if "videoLines" in r else ""
    chip = f"{r['chipMs']} ms" if r["chipMs"] is not None else "?"
    print(f"{name:10} fps {r['fps']:5} (lowest {r['fpsLowest']}), worst frame {r['worstFrameMs']} ms, chip {chip}, "
          f"step {r['detailStep']}, eye {r['eyePicture']}{extra}\n{'':10} {verdict(r, hz)}", flush=True)


def stage(phone, scene):
    """Puts a scene on show and waits until it has settled."""
    phone.order("gpu on")
    phone.order("hand off")
    phone.order("look 0 0")
    phone.order("quality auto")
    if scene.startswith("video"):
        phone.order("open home")
        phone.order(f"quality {scene[5:]}")
        phone.order(f"url {VIDEO}")
        start = time.time()
        while time.time() - start < 60:
            time.sleep(3)
            s = phone.order("state")
            if not s["advertisement"] and s["videoTime"] > 4:
                break
        else:
            raise Trouble("the YouTube video did not start within a minute. Check the internet, look with \"reo.py shot\", then try again")
        time.sleep(8)  # the first seconds always lose pictures
        phone.order("sway on")
    else:
        phone.order("open home")
        if scene == "windows":
            phone.order("add settings")
        phone.order("sway on" if scene in ("turning", "windows") else "look 0 0")
        time.sleep(6)


# --- Commands ---------------------------------------------------------------

def c_info(phone, a):
    """What kind of phone this is, and whether ReOculus can run on it."""
    gl = re.search(r"GLES: (.*)", phone.shell("dumpsys SurfaceFlinger", check=False))
    sensors = phone.shell("dumpsys sensorservice", check=False)
    size = phone.shell("wm size")
    display = phone.shell("dumpsys display", check=False)
    level, heat = phone.battery()
    info = {
        "model": phone.model, "maker": phone.prop("ro.product.manufacturer"), "device": phone.prop("ro.product.device"),
        "android": phone.prop("ro.build.version.release"), "api": int(phone.prop("ro.build.version.sdk") or 0),
        "chip": phone.prop("ro.soc.model") or phone.prop("ro.board.platform") or phone.prop("ro.hardware"),
        "graphics": gl[1].strip() if gl else "unknown", "abis": phone.prop("ro.product.cpu.abilist"),
        "memoryGB": round(int(re.search(r"\d+", phone.shell("cat /proc/meminfo | head -1"))[0]) / 1048576, 1),
        "screen": " | ".join(size.splitlines()), "density": " | ".join(phone.shell("wm density").splitlines()),
        "refreshRate": refresh(phone), "refreshRates": sorted({round(float(x), 1) for x in re.findall(r"height=\d+, fps=([\d.]+)", display)}),
        "gyroscope": bool(re.search(r"gyro", sensors, re.I)), "gameRotation": bool(re.search(r"game.?rotation", sensors, re.I)),
        "usbHost": "android.hardware.usb.host" in phone.shell("pm list features"),
        "batteryPercent": level, "batteryC": heat,
    }
    problems = []
    if info["api"] < 26: problems.append("STOP: Android 8.0 (API 26) or newer is needed")
    if not info["gyroscope"]: problems.append("STOP: no gyroscope found, so the picture cannot follow the head")
    if "arm64" not in info["abis"]: problems.append("no 64-bit processor: the Firefox browser will not run, the phone's own web engine is used")
    if "Override" in info["screen"]: problems.append('the phone is set to a lower resolution than its screen has: see "allow-resolution"')
    if len(info["refreshRates"]) > 1: problems.append(f"the screen can run at {info['refreshRates']} Hz; measure at the rate it will be worn with")
    if level < 30: problems.append("battery under 30 %: charge first, a low battery may slow the phone")
    if heat > 36: problems.append("the phone is warm: let it cool below 34 C before measuring")
    info["notes"] = problems
    (phone.folder / "info.json").write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n")
    for k, v in info.items():
        if k != "notes": print(f"{k:14} {v}")
    print("\n" + ("\n".join("! " + p for p in problems) if problems else "Nothing speaks against it."))
    print(f"Saved in {(phone.folder / 'info.json').relative_to(ROOT)}")


def c_install(phone, a):
    """Installs the tuning app, next to the real one."""
    apk = Path(a.apk)
    if not apk.exists():
        raise Trouble(f"{apk} is not there: download the tuning app from the Releases page and name that file")
    try:
        phone.adb("install", "-r", apk, timeout=300)
    except Trouble as e:
        if "UPDATE_INCOMPATIBLE" in str(e) or "signatures do not match" in str(e):
            raise Trouble(f"a tuning app signed by someone else is installed. Its values are lost when it goes: note them with \"reo.py profile\", then adb uninstall {APP}, then install again")
        raise
    for p in ("BLUETOOTH_SCAN", "BLUETOOTH_CONNECT"):
        phone.shell(f"pm grant {APP} android.permission.{p}", check=False)  # only newer phones have these
    phone.shell(f"cmd package compile -m speed -f {APP}", timeout=300, check=False)  # full speed from the start
    print("installed on", phone.model)


def c_start(phone, a):
    """Opens the tuning app, silent."""
    MEMORY.mkdir(parents=True, exist_ok=True)
    kept = MEMORY / (phone.model.replace("/", "-") + ".volume")
    now = phone.volume()
    if now and not a.sound:
        kept.write_text(str(now))
        phone.volume(0)
    phone.shell(f"am force-stop {APP}; input keyevent KEYCODE_WAKEUP; wm dismiss-keyguard", check=False)
    phone.adb("logcat", "-c")
    phone.shell(f"am start -n {APP}/com.reoculus.VrActivity")
    until = time.time() + 25
    while time.time() < until:
        time.sleep(1)
        said = phone.adb("logcat", "-d", "-v", "raw", "-s", "ReOculusTuner:I")
        if '"ready":true' in said:
            time.sleep(3)
            for line in said.splitlines():
                if '"error"' in line: print("!", json.loads(line)["error"])
            print("running, profile:", phone.order("profile")["name"])
            return
    raise Trouble("the tuning app did not start. Unlock the phone, read and accept its first screen, answer what it asks, and try again.\n" + phone.crash())


def c_stop(phone, a):
    """Closes the tuning app, puts the volume back and switches the screen off."""
    phone.shell(f"am force-stop {APP}")
    kept = MEMORY / (phone.model.replace("/", "-") + ".volume")
    if kept.exists():
        phone.volume(int(kept.read_text()))
        kept.unlink()
    phone.shell("input keyevent KEYCODE_SLEEP")
    print("closed, screen off")


def c_order(phone, a):
    """Sends an order to the tuning app, e.g.: order hit home Browser"""
    print(json.dumps(phone.order(" ".join(a.words)), indent=2, ensure_ascii=False))


def c_keys(phone, a):
    """Every value that can be tuned, and what it means."""
    for k, v in phone.order("keys").items():
        if k != "order": print(f"{k:15} {v}")


def c_set(phone, a):
    """Changes values: set lensSpacing=60 shiftX=1.5 . Restarts the tuning app."""
    for pair in a.pairs:
        if "=" not in pair: raise Trouble(f'write name=value, not "{pair}"')
        phone.order("set " + pair.replace("=", " ", 1))
    a.sound = False
    c_start(phone, a)


def c_unset(phone, a):
    """Takes a change back: unset lensSpacing, or: unset all"""
    for n in a.names: phone.order("unset " + n)
    a.sound = False
    c_start(phone, a)


def c_profile(phone, a):
    """The values in use now, ready to be sent to us."""
    p = phone.order("profile")
    print(f"Android says the screen is {p['reportedWidthMm']:.1f} x {p['reportedHeightMm']:.1f} mm, "
          f"the app uses {p['usedWidthMm']:.1f} x {p['usedHeightMm']:.1f} mm.")
    print("Changed with \"set\":", json.dumps(p["changed"]) if p["changed"] else "nothing")
    print("\n" + p["code"])
    (phone.folder / "profile.txt").write_text(p["code"] + "\n")


def c_shot(phone, a):
    """Takes a picture of the screen, only while the tuning app is in front."""
    if APP + "/" not in phone.shell("dumpsys window | grep -E 'mCurrentFocus|mFocusedApp'", check=False):
        raise Trouble("the tuning app is not in front, so no picture was taken (it could show something private)")
    out = Path(a.file) if a.file else phone.folder / "shot.png"
    out.write_bytes(phone.adb("exec-out", "screencap", "-p", binary=True))
    print("saved", out)


def c_bench(phone, a):
    """Measures scenes and says what is good and what is not."""
    names = a.scenes or ["home", "turning", "windows", "video720"]
    for n in names:
        if n not in SCENES: raise Trouble(f"no scene \"{n}\"; there are: {', '.join(SCENES)}")
    hz = refresh(phone)
    level, heat = phone.battery()
    print(f"{phone.model}, {hz} Hz, battery {level} % and {heat} C", flush=True)
    if heat > 36: print("! warm already: these numbers are for a warm phone")
    results = {}
    try:
        for n in names:
            stage(phone, n)
            results[n] = listen(phone, a.seconds)
            results[n]["verdict"] = verdict(results[n], hz)
            show(n, results[n], hz)
    finally:
        if phone.running(): phone.order("sway off")
    save(phone, a.label or "bench", {"refreshRate": hz, "batteryC": [heat, phone.battery()[1]], "scenes": results})


def c_ladder(phone, a):
    """Measures every step of the detail ladder, to find where to start and what is too much."""
    hz = refresh(phone)
    p = phone.order("profile")
    stage(phone, a.scene)
    results = []
    try:
        for i in range(p["steps"]):
            phone.order(f"detail {1 - i / (p['steps'] - 1):.4f}")
            time.sleep(3)
            r = listen(phone, a.seconds)
            r["detailStep"] = i
            r["verdict"] = verdict(r, hz)
            results.append(r)
            show(f"step {i}", r, hz)
    finally:
        if phone.running():
            phone.order("detail auto")
            phone.order("sway off")
    good = [r["detailStep"] for r in results if r["verdict"] == "GOOD"]
    if not good: print("\nNo step is good. The ladder needs cheaper steps at its end, or something else is slow.")
    else: print(f"\nBest good step: {good[0]}. " + ("The best step is already good: a better one could be added in front." if good[0] == 0 else f"Start there: set firstStep={good[0]}"))
    save(phone, a.label or "ladder", {"refreshRate": hz, "scene": a.scene, "steps": results})


def c_heat(phone, a):
    """Plays a video with the head turning for some minutes and shows how heat changes the speed."""
    hz = refresh(phone)
    stage(phone, a.scene)
    rows = []
    try:
        for minute in range(1, a.minutes + 1):
            r = listen(phone, 55)
            level, heat = phone.battery()
            rows.append({"minute": minute, "batteryC": heat, "batteryPercent": level, **r})
            print(f"minute {minute:2}: {heat} C, fps {r['fps']} (lowest {r['fpsLowest']}), chip {r['chipMs']} ms, step {r['detailStep']}", flush=True)
            if heat >= a.stop_at:
                print(f"! {heat} C: stopped, so as not to harm the battery")
                break
    finally:
        if phone.running(): phone.order("sway off")
    late = rows[-3:]
    fps = statistics.mean(r["fps"] for r in late)
    print("\n" + ("GOOD: still smooth when warm" if fps >= 0.97 * hz else f"NOT GOOD: {fps:.1f} of {hz} pictures a second when warm"))
    save(phone, a.label or "heat", {"refreshRate": hz, "scene": a.scene, "minutes": rows})


def save(phone, name, data):
    data = {"model": phone.model, "when": time.strftime("%Y-%m-%d %H:%M"), **data}
    f = phone.folder / f"{re.sub(r'[^A-Za-z0-9_-]+', '-', name)}.json"
    f.write_text(json.dumps(data, indent=2) + "\n")
    print(f"Saved in {f.relative_to(ROOT)}")


def c_compare(phone, a):
    """Shows two saved bench files side by side: compare before after"""
    def load(n):
        f = phone.folder / f"{n}.json"
        if not f.exists(): raise Trouble(f"{f} is not there")
        d = json.loads(f.read_text())
        if "scenes" not in d: raise Trouble(f"{n} was not made by \"bench\"")
        return d["scenes"]
    x, y = load(a.before), load(a.after)
    for scene in [s for s in x if s in y]:
        print(scene)
        for k in ("fps", "fpsLowest", "worstFrameMs", "lateFrames", "chipMs", "detailStep", "videoDropped", "webPictures"):
            if x[scene].get(k) is not None and y[scene].get(k) is not None:
                print(f"  {k:13} {x[scene][k]:>7} -> {y[scene][k]}")


def c_sensor(phone, a):
    """What the headset's own sensor has said so far (findings/headset-sensor.md)."""
    out = phone.shell(f"cat /sdcard/Android/data/{APP}/files/headset.txt", check=False)
    print("\n".join(out.splitlines()[-a.lines:]) if out and "No such file" not in out else
          "Nothing yet. Close the real app, open the tuning app, put the phone into the headset, wear it, take it off, then look again.")


def c_wireless(phone, a):
    """Lets the computer reach the phone over Wi-Fi, because the headset takes its socket. "wireless off" ends it."""
    if a.off == "off":
        phone.adb("usb")
        return print("only the cable works again")
    m = re.search(r"\bsrc (\d+\.\d+\.\d+\.\d+)", phone.shell("ip route show dev wlan0", check=False))
    if not m: raise Trouble("the phone is not on Wi-Fi")
    phone.adb("tcpip", 5555)
    time.sleep(3)
    print(run(["adb", "connect", f"{m[1]}:5555"]).strip())
    print(f'Use --serial {m[1]}:5555 from now on. Only on a network you trust, and end it with "reo.py wireless off".')


def c_allow_resolution(phone, a):
    """Lets the app switch the phone to its full resolution while it is open, and back afterwards."""
    phone.shell(f"pm grant {APP} android.permission.WRITE_SECURE_SETTINGS")
    print("allowed for the tuning app. For the real app: adb shell pm grant com.reoculus android.permission.WRITE_SECURE_SETTINGS")


def main():
    top = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    top.add_argument("--serial", help="which phone, as \"adb devices\" names it")
    sub = top.add_subparsers(dest="command", metavar="COMMAND", required=True)
    def add(name, does, *args):
        p = sub.add_parser(name, help=(does.__doc__ or "").strip(), description=does.__doc__)
        for names, options in args: p.add_argument(*names, **options)
        p.set_defaults(does=does)
    label = (["--label"], dict(help="name of the file it is saved in"))
    add("info", c_info)
    add("install", c_install, (["apk"], {}))
    add("start", c_start, (["--sound"], dict(action="store_true", help="leave the volume alone")))
    add("stop", c_stop)
    add("bench", c_bench, (["scenes"], dict(nargs="*", metavar="SCENE", help="; ".join(f"{k}: {v}" for k, v in SCENES.items()))), (["--seconds"], dict(type=int, default=12)), label)
    add("ladder", c_ladder, (["--scene"], dict(default="turning", choices=list(SCENES))), (["--seconds"], dict(type=int, default=8)), label)
    add("heat", c_heat, (["--scene"], dict(default="video720", choices=list(SCENES))), (["--minutes"], dict(type=int, default=10)), (["--stop-at"], dict(type=float, default=43.0, help="battery temperature in C")), label)
    add("compare", c_compare, (["before"], {}), (["after"], {}))
    add("keys", c_keys)
    add("set", c_set, (["pairs"], dict(nargs="+", metavar="NAME=VALUE")))
    add("unset", c_unset, (["names"], dict(nargs="+", metavar="NAME")))
    add("profile", c_profile)
    add("shot", c_shot, (["file"], dict(nargs="?")))
    add("order", c_order, (["words"], dict(nargs="+", metavar="WORD")))
    add("sensor", c_sensor, (["--lines"], dict(type=int, default=30)))
    add("wireless", c_wireless, (["off"], dict(nargs="?", choices=["off"])))
    add("allow-resolution", c_allow_resolution)
    a = top.parse_args()
    try:
        a.does(Phone(a.serial), a)
    except Trouble as e:
        sys.exit(f"PROBLEM: {e}")
    except KeyboardInterrupt:
        sys.exit("stopped")


if __name__ == "__main__":
    main()
