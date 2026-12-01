# PortaRehab

PortaRehab is the companion app for a portable, motor-driven rehab device for knee and shoulder recovery. It's part of my Mechanical Engineering capstone at the University of Windsor.

The device is a compact cable unit that patients can use at home. The app walks them through their exercise plan, runs each session with live feedback from the device, and tracks how they're progressing over time.

## What's in the app

- **Today:** the day's plan, streaks and what's coming up next.
- **Session:** a live screen showing pull length against the target range, the current load, and tempo cues for each rep.
- **Pain check:** a quick 0 to 10 rating after every session.
- **Form:** a camera form check. It tracks your pose with MediaPipe right in the browser, counts reps, flags form faults and gives short spoken cues. Nothing leaves your phone. You can also practise with a demo or check a recorded video, and sessions can be saved as videos.
- **Guide:** how to do each exercise and how to set up the device.
- **Goals and Progress:** range of motion, strength and consistency over the weeks of a program.

Light and dark mode are both supported.

## Running it

There's no build step. Open `index.html` in a browser; on a desktop it shows inside a phone frame, and on a phone it fills the screen.

The live version is at https://matteomusso.github.io/PortaRehab/. The camera only works over HTTPS, so use that link (or any HTTPS host) to try the form check with a real camera. The `mp/` folder holds the MediaPipe pose model and runtime so it loads without extra downloads.

The rules the form check uses for each exercise, with sources, are in [docs/form_rules.md](docs/form_rules.md).

## Status

This is a design mockup. It isn't connected to real hardware yet, and the device data is simulated. The form check thresholds are starting values and haven't been clinically validated.
