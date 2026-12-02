# PortaRehab iPhone app

The iPhone app is the same app as the web site, with one difference: Ask Sam runs Google's Gemma 3 1B
model natively on the phone with [LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM)'s Swift API.
Safari doesn't give a web page enough memory to run the model, but an app gets enough. Nothing you type
leaves the phone, and Sam works without internet once the app is installed. The model is built into the
app, so there is no download step.

It costs nothing: GitHub builds the app on a free Mac runner, and you install it from Windows with
Sideloadly and a free Apple ID.

## Install it on your iPhone (Windows PC)

You need: your iPhone, its USB cable, your Windows PC and your Apple ID. It takes about 15 minutes the
first time.

1. **Get the app file.** Download `PortaRehab.ipa` (about 0.6 GB) from the
   [iphone-app release](https://github.com/matteomusso/PortaRehab/releases/tag/iphone-app).
2. **Install iTunes** from Apple's web site (apple.com/itunes, the "Windows" download, not the
   Microsoft Store version). Sideloadly needs it to talk to the iPhone. You don't need to sign in to it.
3. **Install Sideloadly** from [sideloadly.io](https://sideloadly.io) and open it.
4. **Plug in your iPhone** with the cable. Unlock it and tap **Trust** if it asks, then enter your
   passcode. Your iPhone's name appears in Sideloadly.
5. **Drag `PortaRehab.ipa`** onto the big IPA icon in Sideloadly.
6. **Type your Apple ID email** in the Apple account box and click **Start**. Enter your Apple ID
   password when it asks (and the 6-digit code if you use two-factor sign-in). Sideloadly only sends it
   to Apple to sign the app.
7. Wait until it says **Done**. The PortaRehab icon is now on your iPhone.
8. **Turn on Developer Mode** (first time only): on the iPhone open Settings > Privacy & Security >
   Developer Mode, turn it on, and let the phone restart. After the restart, tap **Turn On**.
9. **Trust your Apple ID** (first time only): open Settings > General > VPN & Device Management, tap
   your Apple ID email, then **Trust**.
10. **Open PortaRehab**, go to Ask Sam and wait a few seconds while it says "Starting Gemma 3". When it
    says "Sam runs on this phone with Google Gemma 3", ask a question.

## Every 7 days

With a free Apple ID, Apple lets the app run for 7 days. After that it won't open. To renew it, plug in
the iPhone, open Sideloadly and do steps 5 to 7 again with the same file. Your progress in the app is
kept. Do it the day before the showcase so it can't expire during the demo.

## If something goes wrong

- **"Your maximum App ID limit has been reached"**: a free Apple ID can create 10 app IDs a week. Wait a
  few days, or tick "Remove app extensions" in Sideloadly's advanced options.
- **The iPhone isn't listed in Sideloadly**: unlock the phone, try another cable or USB port, and make
  sure iTunes (from apple.com) is installed.
- **The app closes as soon as you open Ask Sam**: the phone ran out of memory. Close other apps and
  open PortaRehab again. Sam then shows "Try again"; if it keeps happening, Sam uses its built-in
  answers.

## How it's built

- `PortaRehab/PortaRehabApp.swift` shows `index.html` and `mp/` in a web view, served from inside the
  app at `portarehab://localhost/`.
- `PortaRehab/SamBridge.swift` loads Gemma 3 1B (the same `.litertlm` file as the web site, from
  `models/gemma3-1b/`) with LiteRT-LM on the GPU, and streams Sam's answers to the page.
- In `index.html`, `NATIVE` is only set inside the app. On the web site nothing changes.
- `.github/workflows/ios.yml` builds the unsigned `.ipa` on a GitHub macOS runner whenever the app
  changes, and uploads it to the `iphone-app` release. You can also run it by hand from the Actions tab
  ("iPhone app", then "Run workflow").
