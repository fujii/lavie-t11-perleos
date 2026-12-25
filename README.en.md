# PerleOS (Android 17) on the NEC LAVIE T11

Kernel patches, scripts and notes for running [PerleOS](https://github.com/PerleOS) 1.0, a LineageOS 24 based OS for the Lenovo Tab P11 Pro (TB-J706F), on its near twin, the **NEC LAVIE T11 (T1195/BAS)**. The detailed documents are in Japanese.

**Tested on a single device. Not supported by PerleOS, NEC or Lenovo: please do not contact them about this.**
**Only for the 11.5-inch T1195/BAS**, not the 11-inch T1175/BAS.
**Do not install the official PerleOS zip on this tablet.** It targets the inactive slot, whose boot firmware may be older, and carries Lenovo's touch controller firmware, which the driver flashes to the chip whenever the version differs.

## What is fixed

**Screen rotated by 90 degrees.** The accelerometer axes are defined for a portrait device. `scripts/make-vendor.py` rotates them. The setting is also cached in `persist` and stays there after going back to stock.

## Erratic touch on a table

**Rest a finger of the other hand on the metal edge of the tablet.** No software change is needed.

This matches a generally known effect called [low ground mass](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9965105): the signal of a capacitive touch screen can weaken when the device lies on a table without a path to ground. It is not necessarily a fault of this model. On the tested tablet, swipes were missed, two-finger gestures turned into one finger, and a finger was taken for a stylus, which shows a mouse cursor. Two-finger swipes failed 8 out of 10 times without the hand and 0 out of 20 times with it. No electrical measurement was made, and it is unknown why this tablet shows it so clearly, or whether the TB-J706F or the stock Android does too.

Two optional workarounds are included for use without touching the edge. **Both disable the stylus, and neither fixes two-finger gestures.** The author does not use them.

- The kernel patch reports the stylus as a finger, joins contacts that break up in the middle of a stroke, and drops stray ones. Taps react about 60-120 ms later.
- `scripts/make-vendor.py --disable-pen` hides the stylus input device, and with it the mouse cursor.

No firmware or prebuilt images are included. Most of the investigation, code and text was produced by an AI (Anthropic's Claude); it also ran the flashing commands with a person's approval. The person tested the device.

Patches and tests: GPL-2.0. Everything else: MIT.
