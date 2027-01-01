# PortaRehab

PortaRehab is the companion app for a portable, motor-driven rehab device for knee and shoulder recovery. It's part of my Mechanical Engineering capstone at the University of Windsor.

The device is a compact cable unit that patients can use at home. The app walks them through their exercise plan, runs each session with live feedback from the device, and tracks how they're progressing over time.

## What's in the app

- **Today:** the day's scheduled routine, streaks and what's coming up next.
- **Plan:** start a freestyle session (**Start empty workout**), manage saved **Routines** (create, duplicate, rename, delete, edit exercises, schedule days, or tap **Start routine** directly from any card).
- **Session:** a live screen showing pull length against the target range, the current load, and tempo cues for each rep — with a scrollable exercise queue so you can add exercises on the fly during an empty workout or routine.
- **Pain check:** a quick 0 to 10 rating after every session (with the option to save an empty workout as a new routine).
- **Form:** a camera form check. It tracks your pose with MediaPipe right in the browser, counts reps, flags form faults and gives short spoken cues. Nothing leaves your phone. You can also practise with a demo or check a recorded video, and sessions can be saved as videos.
- **Ask Sam:** an AI physio guide that knows your routines, weekly schedule, recent sessions, and every feature in the app — and can create/edit routines, add/remove exercises, adjust loads/modes, schedule days, or update settings directly from chat (with Undo). It runs Google's **Gemma 4 E2B** (about 2.3 GB) locally with LiteRT-LM (WebGPU on desktop/Android, native Swift Metal/CPU in the iOS app), so questions never leave the device and every platform uses the exact same model. In mobile Safari (outside the iOS app), Safari doesn't give one web page enough memory to run the model reliably, so Sam uses its built-in clinic notes and action commands there. The model downloads once and is kept in local storage. If the model ever crashes the page, the app won't start it again on its own. Red-flag symptoms like sharp pain, numbness or a pop always get a fixed "stop and contact your physio" answer, and questions about medication, diagnosis, Sam's identity or topics outside rehab also get fixed answers. `tools/sam-eval` holds a 73-question test set: run `node tools/sam-eval/run_ui.mjs <page url>` to score the answers.
- **Guide:** how to do each exercise and how to set up the device.
- **Goals and Progress:** range of motion, strength and consistency over the weeks of a program.

Light and dark mode are both supported.

## Running it

There's no build step. Open `index.html` in a browser; on a desktop it shows inside a phone frame, and on a phone it fills the screen.

The live version is at https://matteomusso.github.io/PortaRehab/. The camera only works over HTTPS, so use that link (or any HTTPS host) to try the form check with a real camera. The on-device Ask Sam model needs a browser with WebGPU and enough memory, such as recent Chrome or Edge on desktop or Chrome on Android. The `mp/` folder holds the MediaPipe pose models (full, with lite as a fallback) and the runtime, so they load without extra downloads.

The rules the form check uses for each exercise, with sources, are in [docs/form_rules.md](docs/form_rules.md). Version 4.00 tuned the rep counter and the form thresholds on public rehab motion datasets (UI-PRMD, KneE-PAD, with REHAB24-6 as a separate test set). The accuracy for each exercise is in that file, and the test scripts are in [tools/form-eval](tools/form-eval).

## Versions

- **4.06 (current):** trimmed, normalized neural-voiced spoken form-check cues (`audio/`) via preloaded Web Audio with HTML5 Audio (`file://` / iOS) and `speechSynthesis` fallbacks, iOS `AVAudioSession` playback support, `tools/gen_voice_cues.py`, **Plan** tab **Routines** (with **Start routine**, duplicate/rename/delete menu, and **Start empty workout** freestyle sessions with optional save-as-routine), Ask Sam routine commands/prompts, and security/reliability fixes. [Release notes](https://github.com/matteomusso/PortaRehab/releases/tag/v4.06)
- **4.05:** Ask Sam upgraded to Gemma 4 E2B across all devices (including native iOS Swift LiteRT-LM), live plan/schedule/library/session awareness, validated chat actions with Undo, and iOS PortaRehab app icon. [Release notes](https://github.com/matteomusso/PortaRehab/releases/tag/v4.05)
- **4.04:** codebase cleanup and reliability fixes across sessions, plans, form check, Ask Sam, and eval scripts. [Release notes](https://github.com/matteomusso/PortaRehab/releases/tag/v4.04)
- **4.03:** UI and quality-of-life improvements (responsive desktop layout, redesigned active Session screen, multi-plan weekly schedule, add/remove exercises, multi-unit pairing) and Ask Sam improvements. [Release notes](https://github.com/matteomusso/PortaRehab/releases/tag/v4.03)
- **4.02:** Settings tab with Account (Profile, Account, Notifications), Preferences (Units, Language, Theme), and Sharing. [Release notes](https://github.com/matteomusso/PortaRehab/releases/tag/v4.02)
- **4.01:** steadier form check camera and spoken cues, cleaner app code, and more reliable on-device Ask Sam on phones. [Release notes](https://github.com/matteomusso/PortaRehab/releases/tag/v4.01)
- **4.00:** Ask Sam runs Gemma 3 1B on Android phones and Gemma 4 E2B on laptops and desktops, with a crash guard; the form check is tuned on rehab motion datasets. [Release notes](https://github.com/matteomusso/PortaRehab/releases/tag/v4.00)
- **3.0:** Ask Sam runs Gemma 4 on the device. [Release notes](https://github.com/matteomusso/PortaRehab/releases/tag/v3.0)
- **2.0:** camera form check, Form tab and session videos. [Release notes](https://github.com/matteomusso/PortaRehab/releases/tag/v2.0), [live copy](https://matteomusso.github.io/PortaRehab/v2/)

## Status

This is a design mockup. It isn't connected to real hardware yet, and the device data is simulated. The form check thresholds were tuned on motion-capture data from healthy people and knee patients, but they haven't been clinically validated.
