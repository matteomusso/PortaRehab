# PortaRehab

PortaRehab is the companion app for a portable, motor-driven rehab device for knee and shoulder recovery. It's part of my Mechanical Engineering capstone at the University of Windsor.

The device is a compact cable unit that patients can use at home. The app walks them through their exercise plan, runs each session with live feedback from the device, and tracks how they're progressing over time.

## What's in the app

- **Today:** the day's plan, streaks and what's coming up next.
- **Session:** a live screen showing pull length against the target range, the current load, and tempo cues for each rep.
- **Pain check:** a quick 0 to 10 rating after every session.
- **Guide:** how to do each exercise and how to set up the device.
- **Goals and Progress:** range of motion, strength and consistency over the weeks of a program.

Light and dark mode are both supported.

## Running it

It's a single self-contained HTML file with no build step and no dependencies. Open `index.html` in any browser. On a desktop it shows inside a phone frame, and on a phone it fills the screen.

## Status

This is a design mockup. It isn't connected to real hardware yet, and the session data is simulated.
