# PerleOS (Android 17) on the NEC LAVIE T11

Kernel patches, scripts and notes for running [PerleOS](https://github.com/PerleOS) 1.0, a LineageOS 24 based OS for the Lenovo Tab P11 Pro (TB-J706F), on its near twin, the **NEC LAVIE T11 (T1195/BAS)**. The detailed documents are in Japanese.

**Tested on a single device. Not supported by PerleOS, NEC or Lenovo: please do not contact them about this.**
**Only for the 11.5-inch T1195/BAS**, not the 11-inch T1175/BAS.
**Do not install the official PerleOS zip on this tablet.** It targets the inactive slot, whose boot firmware may be older, and carries Lenovo's touch controller firmware, which the driver flashes to the chip whenever the version differs.

## What is fixed

- **Touch problems on a table: hold the tablet first.** With the tablet lying on a table, resting two fingers of the other hand on its edge stopped two-finger swipes from breaking up (0 of 20 swipes failed with the hand, 8 of 10 without). The kernel patch below is optional, for one-finger use without holding the tablet. In everyday use without the patch, one finger on the metal edge was also enough to stop missed one-finger swipes and the mouse cursor (not measured). The patch does not fix two-finger gestures, because the controller does not report the second finger.
- **Swipes ignored on a table (optional patch).** The Goodix GT738x controller often reports a finger as a stylus while the tablet lies on a table (9 of 19 recorded gestures were stylus-only). The driver gives the stylus priority and drops the finger. The patch reports the stylus as a finger.
- **Links opening while scrolling (same patch).** This showed up once the swipes above were no longer dropped. The controller also loses the contact for 7-44 ms, sometimes 90-150 ms, in the middle of a stroke, renumbers it, or reports a short stray contact right after it. The patch joins the pieces and drops the stray ones. A delayed release is reported with its original time so that flings keep their velocity.
- **Screen rotated by 90 degrees.** The accelerometer axes are defined for a portrait device. `scripts/make-vendor.py` rotates them. The setting is also cached in `persist` and stays there after going back to stock.
- **A mouse cursor on touch (optional).** `scripts/make-vendor.py --disable-pen` hides the stylus input device from Android. **The stylus then no longer works.** By default it is left alone.

Whether the TB-J706F or the stock Android of this tablet has the same touch problem is unknown. Reports are welcome.

No firmware or prebuilt images are included. Most of the investigation, code and text was produced by an AI (Anthropic's Claude); it also ran the flashing commands with a person's approval. The person tested the device.

Patches and tests: GPL-2.0. Everything else: MIT.
