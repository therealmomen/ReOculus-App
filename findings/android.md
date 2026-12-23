# Android and Samsung

## The screen's real resolution

Samsung phones can be set to a lower resolution than the screen has. MEASURED on the S7 set to 720p: an app may draw 2560×1440, but the display hardware still runs at 1280×720 and shrinks it.
ReOculus switches to the full resolution while the app is open and back afterwards, as `wm size` does. It needs a permission that only a computer can give:

```
adb shell pm grant com.reoculus android.permission.WRITE_SECURE_SETTINGS
```

Without it nothing is switched. Choosing the full resolution in Android's own settings does the same.

## Samsung's Gear VR Service

It opens by itself when the phone is docked and gets in the way. ReOculus does not need it. To switch it off:

```
adb shell pm disable-user --user 0 com.samsung.android.hmt.vrsvc
adb shell pm disable-user --user 0 com.samsung.android.app.vrsetupwizard
```

To switch it on again, `adb shell pm enable` with each name.
Its setup also opens when the controller is tapped in Android's Bluetooth settings. Pair inside ReOculus instead.

## Pairing without the location permission

On Android 11 and older, scanning for Bluetooth devices counts as finding the location. `CompanionDeviceManager` avoids that: Android shows its own chooser.

## Installing apps from inside an app

- Android 8 says nothing between "Install" and the end. The session's progress tells: 0.8 is waiting for the person, 0.9 is going on.
- Samsung's security check took 75 s for a 25 MB app. An Install button that comes back too early makes people queue the same app three times.
- The install must not belong to a screen, or leaving the screen loses the answer.
- When an app crashes at its start, Android closes the screen that opened it too. So the app has to reopen itself and say which app it was.

## Wi-Fi and Bluetooth

- Up to Android 9 an app may switch and join networks itself; newer versions only let it open Android's pages.
- After `enableNetwork(id, true)` do not call `reconnect()`: Android then goes back to its old network.

## VR apps

- **Cardboard apps** open from the "VR apps" window. They use their own lens values and get the headset's touchpad as taps. The controller does not reach them.
- **Old Gear VR and Oculus apps** LIKELY do not run: they expect Samsung's and Oculus's services. Quest apps are out of reach.
- Sixteen apps from the store were opened once each on the S7, offline and without permissions: none crashed, seven showed a VR picture, seven a flat menu first, two waited for the headset. They were not played through.
  Files come from their makers' own pages or F-Droid and must match a checksum.
