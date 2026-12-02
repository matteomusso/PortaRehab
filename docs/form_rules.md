# PortaRehab camera form check: form rules and sources

Researched 2026-12-01 for the camera form check in the PortaRehab app (`index.html`). These are the rules the app's pose engine uses. They cover only the eight exercises in the app's rehab programs. Version 4.00 (2026-12-02) retuned the tracking, the rep counter and the posture thresholds on public motion datasets; see [Tuning on data](#tuning-on-data-v400) for the data, the licenses and the accuracy. Range limits (how far to bend or raise) still come from the rehab plan, not from the data. None of this has been validated against a goniometer or a physiotherapist yet, so treat it as wellness feedback, not clinical measurement.

## How the engine works

- **Pose:** MediaPipe Pose Landmarker (`@mediapipe/tasks-vision` 1.2.3) runs in the browser on each camera frame. Nothing leaves the phone. The **full** model loads first (`mp/pose_landmarker_full.task`, 9 MB) and the lite model is the fallback. The camera asks for 1280×720.
- **Whole frame:** The model runs on the whole camera frame, not on the cropped, mirrored preview, and the landmarks are mapped onto the preview afterwards. Before, a landscape camera stream cropped to the portrait preview could cut a side-on person out of view.
- **Smoothing:** Each landmark goes through a One Euro filter (1 Hz cutoff when still, opening up with speed), so it is steady at rest without lagging fast moves. Visibility and depth are smoothed too. If the model drops a frame, the last pose is held for up to 0.4 s instead of losing the rep.
- **Angles, not pixels:** Joint angles come from three points. Frames where a needed joint has visibility under 0.5 are skipped.
- **Side picking (side view):** The engine tracks the side nearer the phone, using MediaPipe's depth value (z) plus visibility. On real side-view video, visibility alone pointed at the hidden leg in about 10% of frames, while depth picked the correct leg in every frame. The side only switches between reps, after the other side has been nearer for 1.5 s.
- **Arm picking (front view):** The engine tracks the arm that moves.
- **Arm raise (scaption):** Elevation comes from how far the wrist rises along the trunk, compared with the arm's own length measured while it hangs. A 2D angle shrinks when the arm moves forward toward the camera, which scaption does.
- **Squat depth from the front:** How much the hip-to-ankle height shrinks compared with standing.
- **Setup prompts:** Shoulder width on screen compared with torso length tells side-on from facing the phone. When it doesn't match the exercise, the screen says "Turn side-on to the phone" or "Face the phone". In front view, before each rep, MediaPipe's depth for the left and right shoulder and hip also shows if the body is turned. Past 45° it asks you to face the phone, because a turned stance makes the knees and hips drift sideways on screen and look like knees caving in or a weight shift. When joints are out of frame it says to step back.
- **Rep counter:** Progress runs from 0 (start position) to 1 (target). The start level is learned from your own resting position, so a knee that rests a little bent still counts. A rep starts when progress rises 0.3 above that level, and ends when progress falls back to within 35% of the way down from the rep's peak. It only counts if it rose at least 0.3 and lasted at least 0.6 s, so jitter can't count. A "rep" longer than 8 s is dropped, and the start level is relearned. The hold time (progress above 0.8) and the lowering time (from the last moment at 90% of the peak until the rep ends) are measured. All of these settings are in `TUNE` in `index.html`. If a full movement ends too quickly to count, the app says "Slower so it counts" instead of ignoring it silently.
- **Faults:** "Live" faults must hold for 0.3 s during a rep. "Rep" faults are judged when the rep ends. A rep with no faults is a good rep.
- **Spoken cues:** Web Speech API (with a built-in fallback voice). Cues are 1 to 4 words, at most one every 2.5 s, and the most important fault wins.
- **Baselines:** Trunk angle, thigh angle and shoulder height are captured while you rest before each rep, so the checks measure change, not your resting posture. Shoulder height is the shoulder-to-ear distance as a fraction of torso length.

## Knee program (ACL reconstruction)

### 1. Seated knee extension (camera: side view, operated leg nearest)
| Check | Rule | Cue |
|---|---|---|
| Range limit | Knee bend at the top must not go more than 10° past the plan's end range (45° bend, per the plan's "90° to 45° until week 12") | "Stop at your limit" |
| Reach | Peak progress at least 85% of the 90° to 45° range | "Straighten a bit more" |
| Thigh stays down | Thigh angle changes less than 12° from the rep start (was 10°; tuned on KneE-PAD) | "Thigh stays on the seat" |
| Sit tall | Trunk angle changes less than 15° | "Sit tall" |
| Tempo | The middle of the lowering (90% to 20% of the range) takes at least 1.2 s, which matches the plan's 3 s lowering | "Lower slower" |

Sources: Cambridge University Hospitals NHS, [ACL reconstruction rehabilitation](https://cuh.nhs.uk/patient-information/anterior-cruciate-ligament-acl-reconstruction-rehabilitation) (open chain knee extension in a 90° to 45° range, widened weekly to 90° to 0°; with resistance from 4 weeks for patellar tendon grafts and 12 weeks for hamstring grafts). Range progression is graft-specific, so the end range is a plan setting your physio should confirm.

### 2. Standing hamstring curl (side view)
| Check | Rule | Cue |
|---|---|---|
| Reach | Knee bend reaches at least about 77° (85% of the 5° to 90° range) | "Curl a bit higher" |
| Thigh still | Thigh angle from vertical changes less than 15° | "Keep your thigh still" |
| Stand tall | Trunk angle changes less than 15° | "Stand tall" |
| Tempo | Middle of the lowering (90% to 20% of range) takes at least 1.2 s | "Lower slower" |

Sources: CUH NHS (above), hamstring curls "bend the operated knee to around 90 degrees"; [Physitrack, Otago standing hamstring curl](https://ca.physitrack.com/home-exercise-video/otago-standing-hamstring-curl) ("keep your thighs parallel", bring the heel towards the buttock); [HealthLinkBC, hamstring curls](https://healthlinkbc.ca/hamstring-curls) (bend less if it hurts, slow controlled reps).

### 3. Terminal knee extension (side view)
| Check | Rule | Cue |
|---|---|---|
| Full straightening | Peak knee bend 8° or less | "Straighten fully" |
| Hold | Knee held near straight for at least 0.8 s (plan: hold 1 s) | "Hold at the top" |
| Stay upright | Trunk angle changes less than 15° (no hip hinge to fake it) | "Stay upright" |

Sources: [ColumbiaDoctors, terminal knee extension](https://www.columbiadoctors.org/health-library/multimedia/terminal-knee-extension/) (start with the knee somewhat bent, straighten by tightening the thigh, hold about 6 s); CUH NHS (aim for and maintain full knee extension).

### 4. Cable squat to box (side view by default; front view for knee alignment)
| Check | View | Rule | Cue |
|---|---|---|---|
| Depth | Side | Knee bend reaches about 70° (85% of 5° to 80°) | "Sit back to the box" |
| Chest up | Side | Trunk lean from vertical stays under 40° (was 45°; tuned on UI-PRMD, whose own limit is 30°) | "Chest up" |
| Heels down | Side | Heel rises less than 30% of shin length (was 10%, which phone noise crossed on 22% of good reps) | "Heels down" |
| Knees over toes | Front | Knee does not move inside the hip-to-ankle line by more than 10% of hip width (was 25%) | "Knees out over toes" |
| Weight even | Front | Hip midpoint stays within 30% of hip width of the feet midpoint (was 15%) | "Weight even on both legs" |

Sources: CUH NHS (squat in 0° to 60° early, then deeper as able; feet shoulder-width; equal weight on both legs); [NASM, biomechanics of the squat](https://www.nasm.org/resource-center/blog/training/biomechanics-of-the-squat) (knees caving in, excessive forward lean, heels rising; big toe, little toe and heel stay down); [Biomechanical review of the squat, IJSPT 2024](https://pubmed.ncbi.nlm.nih.gov/38576836/) (trunk and tibia angles shift load between hip and knee; spinal flexion lowers tolerance to load). The 45° trunk limit comes from the project's Exercise Form Coach notes.

## Shoulder program (rotator cuff repair)

### 5. External rotation at side (front view, facing the camera)
| Check | Rule | Cue |
|---|---|---|
| Elbow at side | Upper arm stays within 24° of the trunk (was 20°) | "Elbow to your side" |
| Reach | Forearm rotates out at least 75% of 45° (pain-free range, "as far as comfortable") | "Rotate a little further" |
| No shrug | Shoulder-to-ear distance drops less than 12% of torso length from the rep start | "Shoulders down" |
| Tempo | Middle of the return takes at least 1.2 s (plan: 3 s return) | "Return slower" |

Sources: [HealthLinkBC, external rotator strengthening](https://www.healthlinkbc.ca/healthwise/external-rotator-strengthening-exercise) (elbow bent 90°, upper arm tucked against a towel roll, rotate slowly); [Mass General Brigham, Shoulder Twelve program](https://www.massgeneralbrigham.org/content/dam/unified-xwalk/pdf/patient-education/english/mass-general-shoulder-twelve-strengthening-program.pdf) ("set" the shoulder blade, move as far as comfortable).

### 6. Internal rotation at side (front view)
Same checks and thresholds as external rotation, with rotation toward the stomach and a 60° target. Cues: "Elbow to your side", "Rotate across your stomach", "Shoulders down", "Return slower".

Source: [HealthLinkBC, internal rotator strengthening](https://www.healthlinkbc.ca/healthwise/internal-rotator-strengthening-exercise) (elbow at 90°, upper arm against the side or towel, slow turn toward the belly).

### 7. Low row (side view)
| Check | Rule | Cue |
|---|---|---|
| Reach | Elbow comes back to at least 5° behind the trunk line | "Pull your elbow back" |
| No shrug | Shoulder-to-ear distance drops less than 17% of torso length | "No shrugging" |
| No lean back | Trunk angle changes less than 8° (was 12°) | "Don't lean back" |
| Tempo | Middle of the return takes at least 1.2 s | "Return slower" |

Sources: [Rehab Hero, seated banded row](https://rehabhero.ca/exercise/seated-banded-row) (squeeze the shoulder blades back; keep the shoulders down and back, away from the upper trapezius); Mass General Shoulder Twelve (keep the shoulder blade set).

### 8. Scaption to shoulder height (front view)
| Check | Rule | Cue |
|---|---|---|
| Height limit | Arm elevation stays under 100° (stop at shoulder height, 90°) | "Stop at shoulder height" |
| Reach | Peak elevation at least 75° | "Raise to shoulder height" |
| Straight elbow | Elbow angle on screen stays above 130° (was 150°, which flagged 18% of good reps) | "Keep your elbow straight" |
| No shrug | Shoulder-to-ear distance drops less than 15% of torso length | "Shoulders down" |
| Stand tall | Trunk side tilt changes less than 6° (was 10°) | "Stand tall" |
| Tempo | Middle of the lowering (90% to 20% of range) takes at least 1.2 s | "Lower slower" |

Sources: [Merck Manual, standing shoulder scaption](https://www.merckmanuals.com/en-ca/professional/multimedia/video/standing-shoulder-scaption) (elbow straight, thumb up, about 30° forward in the plane of the scapula, pain-free range); Mass General Shoulder Twelve (limit the raise to 90°, horizontal to the floor).

## Tuning on data (v4.00)

MediaPipe's pose model itself was not retrained, because that needs labelled images and a training pipeline Google doesn't publish for the browser model. What was tuned is everything on top of it: the smoothing, side picking, the rep counter and the fault thresholds. These were tested on people the tuning never saw.

### Data used

| Dataset | What it has | Used for | License |
|---|---|---|---|
| [UI-PRMD](https://webpages.uidaho.edu/ui-prmd/), University of Idaho (Vakanski et al., *Data* 2018) | 10 healthy people, 10 correct and 10 incorrect reps each of deep squat, sit to stand, standing shoulder scaption, shoulder internal/external rotation and shoulder extension. Vicon motion capture. | Tuning and testing (leave one person out). Squat (side and front), scaption, rotation and row. | Open Data Commons PDDL (public domain), citation requested. Copy used from a public GitHub mirror because the university site was down. |
| [KneE-PAD](https://zenodo.org/records/12112951) (Zenodo, 2024) | 31 knee patients (meniscus, osteoarthritis, ligament). Seated leg extension done right, without full range, and with the thigh lifting off the chair. Squats. Wearable IMU and EMG. | Seated knee extension. Knee-bend and thigh-lift curves come from the shin and thigh accelerometers. | CC BY 4.0 |
| [REHAB24-6](https://zenodo.org/records/13305826) (Černek et al., SISAP 2024) | 10 people, correct and incorrect squats from mocap, via the joint-position export in a public GitHub repo. | **Testing only**, as a second dataset from a different lab that the tuning never touched. | CC BY-NC 4.0 (non-commercial research). Not used for any value in the app. |
| Two real squat videos (front and side) from the MIT-licensed [Exercise-Correction](https://github.com/NgoQuocBao1010/Exercise-Correction) repo | Real MediaPipe output. | Measuring real jitter and visibility, and a real-video rep count check. | MIT |
| [Clemente et al. 2023](https://zenodo.org/records/10408307) (*Sensors* 24(1):206) | 8 healthy people, real MediaPipe Pose output (3D world landmarks, 12 joints) of squats, seated knee flexion/extension and shoulder abduction, 2 sets of 7 reps, alongside Qualisys motion capture. | A check on **real MediaPipe output**, not simulated noise: rep counting on squats, seated knee extension and arm raises (abduction stands in for scaption). Rep counts come from the clean signal; there are no good/bad labels. | CC BY 4.0 |
| Four CDC "Muscle Strengthening" exercise videos on [Wikimedia Commons](https://commons.wikimedia.org/w/index.php?search=CDC+%22Muscle+Strengthening%22+webm) (half squat, leg extension, leg curl and row machine) | Good form only, 320×240, edited with close-ups and changing camera angles. The knee and row videos use gym machines filmed from the front. | A real-footage check that good reps don't raise faults, and that the setup prompts catch a wrong camera angle. | Public domain (US government work) |

Checked and not used: **DynTherapy** (Mendeley Data, CC BY 4.0): single MediaPipe poses tagged only as the start or end of knee raises, shoulder press, lateral raises, glute bridges and leg raises, with no rep sequences or form labels and none of the app's exercises. **UCO Physical Rehabilitation** (University of Córdoba): has seated knee extension and banded external rotation on video with 3D ground truth, which would be very useful, but it is only given out on request by email (inforeha@uco.es) and its license isn't stated. KIMORE (only joint angles in the public copy, and its labels are derived from clinical scores, not per rep). IntelliRehabDS (no public data copy was reachable). The University of Liverpool UL-RED set (CC BY 4.0, 22 exercises, but no correct/incorrect labels; it could be used later for rep counting). A shin-IMU knee dataset (Giggins et al.) that isn't public.

**Not covered by any public dataset:** standing hamstring curl and terminal knee extension. No usable video was found either: the CDC leg curl is a seated machine curl filmed from the front, and no public-domain terminal knee extension video turned up. Their thresholds are unchanged. The rep counter changes still apply to them, because they use the same knee-bend logic that was tested on seated knee extension and squats.

### How it was tested

1. **Making phone-camera views:** The 3D motion data was turned into what a phone sees. A virtual camera 2 to 3 m away, 0.7 to 1.2 m high, up to 15° off straight side-on or front-on, projects the 33 MediaPipe landmarks into the 480×640 preview.
2. **Matching MediaPipe's noise:** Jitter (white plus slow drift), lower and flickering visibility on the far side, far-side joints pulled toward the near ones, brief left/right leg swaps, and 1.5% dropped frames were added. The noise was matched to real MediaPipe on real video: a knee-angle jitter of 2 to 4° standard deviation, and a far ankle under 0.5 visibility in about 8% of frames. Each recording was also tested at 1.7× that noise, which stands in for dim light or the lite model.
3. **Rotation proxy:** UI-PRMD's shoulder rotation is done with the arm out at 90°, so the measured forearm rotation was replayed with the elbow at the side.
4. **Low-row proxy:** Shoulder extension stands in for the low row.
5. **Seated knee extension:** The KneE-PAD curves drive a seated skeleton.
6. **Running the real code:** The app's engine code, copied out of `index.html` unchanged, was run on about 6,000 of these recordings, alongside the previous version's code.
7. **Choosing thresholds:** Each posture threshold was first fitted leaving one person out, so it was always tested on someone it hadn't seen. The value shipped was then chosen between that fit and the published guidance, and it was checked on REHAB24-6.
8. **Learned classifier:** A small learned classifier (logistic regression on the same rep measurements) was also trained. It reached 68 to 88% accuracy, leaving one person out. That is no better than the tuned rules (69 to 88%). Trained on UI-PRMD squats, it failed on REHAB24-6 squats: it flagged 94% of the good ones, because the two labs define a "good squat" differently. So the app keeps the tuned rules, which you can read and explain line by line.

### Results

"Old" is v3.0 and "new" is v4.00, on the same recordings. Rep counts are on sessions of correct reps (about 10 reps each, 9 to 29 people per row). Fault rates leave out the tempo and height-limit checks, because the datasets' reps weren't done at the plan's 3 s tempo or to its 90° limit. "Normal" noise matches real MediaPipe; "high" is 1.7× that.

| Exercise (data) | Noise | Exact rep count, old → new | False alarms on good reps, old → new | Bad reps caught, old → new |
|---|---|---|---|---|
| External rotation* (UI-PRMD) | normal | 60% → 60% | 10% → 0% | 74% → 54% |
| External rotation* (UI-PRMD) | high | 60% → 60% | 25% → 0% | 72% → 52% |
| Internal rotation* (UI-PRMD) | normal | 30% → 20% | 42% → 41% | 67% → 66% |
| Internal rotation* (UI-PRMD) | high | 30% → 40% | 67% → 61% | 78% → 74% |
| Low row (shoulder extension data)* (UI-PRMD) | normal | 80% → 80% | 39% → 10% | 74% → 71% |
| Low row (shoulder extension data)* (UI-PRMD) | high | 70% → 80% | 55% → 7% | 80% → 77% |
| Scaption (UI-PRMD) | normal | 90% → 90% | 46% → 0% | 76% → 67% |
| Scaption (UI-PRMD) | high | 90% → 90% | 64% → 2% | 80% → 75% |
| Cable squat to box, front view (UI-PRMD) | normal | 60% → 100% | 28% → 2% | 68% → 36% |
| Cable squat to box, front view (UI-PRMD) | high | 40% → 90% | 50% → 4% | 71% → 41% |
| Cable squat to box, side view (UI-PRMD) | normal | 100% → 100% | 21% → 4% | 43% → 41% |
| Cable squat to box, side view (UI-PRMD) | high | 100% → 100% | 39% → 5% | 58% → 40% |
| Squat to box (sit-to-stand data), side view (UI-PRMD) | normal | 100% → 100% | 14% → 1% | 35% → 41% |
| Squat to box (sit-to-stand data), side view (UI-PRMD) | high | 90% → 100% | 35% → 1% | 56% → 43% |
| Seated knee extension (KneE-PAD) | normal | 93% → 97% | 22% → 21% | 62% → 64% |
| Seated knee extension (KneE-PAD) | high | 93% → 86% | 25% → 22% | 60% → 64% |
| Cable squat to box, front view (REHAB24-6) | normal | 22% → 100% | 57% → 19% | 69% → 30% |
| Cable squat to box, front view (REHAB24-6) | high | 44% → 67% | 76% → 22% | 71% → 38% |
| Cable squat to box, side view (REHAB24-6) | normal | 78% → 89% | 26% → 30% | 51% → 57% |
| Cable squat to box, side view (REHAB24-6) | high | 78% → 67% | 44% → 30% | 68% → 64% |

\* Proxy movements: shoulder rotation was retargeted from 90° abduction, and in that position people rotate inward only about 25 to 40°, so internal-rotation counts are a low bound. The low row is tested with straight-arm shoulder extension.

**What the numbers say**

- **Counting:** It improved most where it was worst. Front-view squats went from 22 to 60% exact to 90 to 100% at normal noise. On REHAB24-6, which the tuning never saw, side-view squats went from 78% to 89% at normal noise. At 1.7× noise, REHAB24-6 counts fall to 67%, so good light and the full model matter.
- **Real video:** On a real 17 s front-view squat video, the person finishes 6 reps and the clip ends during the 7th. v3.0 counted 6 with the lite model and 9 with the full model. v4.00 counted 6 with both.
- **Real MediaPipe output (Clemente et al.):** This is the first test on MediaPipe's own output rather than simulated noise. The 3D landmarks were projected into the phone preview the same way as the motion-capture data, with half and full extra noise on top.
  - **Squats:** Side view counted every session exactly (v3.0 did too). Front view went from 38 to 50% exact (v3.0) to 75% exact and 100% within one rep.
  - **Arm raise:** 50% exact and 88% within one rep (v3.0: 62 to 75% exact). False alarms dropped from 50 to 61% to 8 to 12%, leaving out the height limit, because these people raised to 150°.
  - **Seated knee extension:** v3.0 missed most reps (it counted 0 to 16 of 13 to 19 reps, off by about 9 a session). v4.00 got 4 of 8 people exact and missed reps from the other 4, who did some reps very fast (about 1 s each). One of them (small, quick movements) got none counted. The rep counter needs a movement to last 0.6 s. Shortening that to 0.4 s fixed these sessions but added extra counts on the KneE-PAD and UI-PRMD tests, so it was left at 0.6 s. Instead, when a full movement is too quick to count, the app now says "Slower so it counts" (at most every 6 s). That cue came up in 14 of these 16 sessions, and in about 1 in 10 sessions of the other datasets.
  - **What it flags on good reps:** The thigh-lift cue fired on most seated knee extensions. MediaPipe's thigh rose by a median of 5 to 31° per rep, depending on the person. The motion capture there has no hip marker, so it can't say whether people really lifted. The knee-cave cue fired on 67 to 80% of front-view squats. These were deep bodyweight squats by young women, where some knee cave is common, so it may be real. Neither threshold was changed without labelled data. Record a few of your own reps to check (see below).
- **CDC good-form videos:** These test real footage of good reps, not bad form.
  - **Half squat:** The demonstrator stands turned about 45° from the camera. v3.0 counted 5 reps across two clips (2 were actually completed) and flagged all 5 for knees caving in and weight shift. In v4.00 the new turned-body check asks her to face the phone instead, so it raises no false faults.
  - **Leg extension and leg curl:** These are gym machines filmed from the front. The app wants these side-on, so v4.00 counts nothing and asks to turn side-on. v3.0 counted 2 leg-curl reps from the wrong angle.
  - **Row machine:** Mostly close-ups. v3.0 counted 8 "reps" and v4.00 counted 2. Edited video with cuts is a worst case that a phone on a stand won't see.
  - So these videos confirm the setup checks, but they can't score form. That still needs labelled reps.
- **False alarms on good reps:** These dropped the most.
  - Scaption went from 46 to 64% to 0 to 1%.
  - The UI-PRMD squats went from 14 to 50% to 1 to 5%.
  - The low row went from 39 to 55% to 7 to 10%.
  - On REHAB24-6 front-view squats they went from 57 to 76% to 19 to 22%.
- **The trade-off:** Fewer bad reps are caught. On UI-PRMD squats it catches about 40% of the bad ones. Many of those UI-PRMD reps were "can't squat past parallel" in a deep squat, which the box-squat plan doesn't treat as a fault.
- **Seated knee extension:** It was tested with the full-range plan setting (90° to 5° bend), because KneE-PAD patients straightened fully. It catches about 64% of the KneE-PAD patients' short-range and thigh-lift reps, with about 21% false alarms, so the knee-extension cues are still hints rather than a verdict.
- **Internal rotation:** Still unreliable (41 to 61% false alarms on the proxy data). Treat its cues as hints.
- **The REHAB24-6 squat labels:** They barely line up with anything a phone can measure. Every threshold set tried scored near chance on them. So squat form feedback should be treated as coaching hints until a physio reviews recorded reps.

The test scripts are in `tools/form-eval/`.

### Recording your own labelled reps (hamstring curl and terminal knee extension)

No public data exists for these two exercises. The quickest fix is to record reps yourselves:
1. **Setup:** Prop the phone side-on, 2 m away, at knee height. Use the app's Practice screen with Record on.
2. **What to record:** Each team member does 10 good reps, then 5 reps of each fault:
   - Hamstring curl: short curl, thigh swinging forward, leaning.
   - Terminal knee extension: not fully straight, no hold, hip hinge.
3. **Labelling:** Write down which reps were which. A physio watching live is best. Five people gives 50 good reps and 75 faulty ones per exercise.
4. **Tuning:** Run the saved videos through the same scripts to set those thresholds the same way.

## What one phone camera can't check yet
- Thumb-up hand position in scaption, and the 30° forward plane (needs depth or a second view).
- Elbow bend during rotations from the front (the forearm points at the camera, so its length is foreshortened).
- Knee alignment and squat depth at the same time (side view sees depth, front view sees knee valgus).
- Pain. The app still asks for pain after every session and stops at the usual red flags.

## Next steps to make it trustworthy
1. Compare the app's knee and shoulder angles against a goniometer on team members (target within ±5°).
2. Have a physiotherapist review the thresholds and the graft-specific range limits.
3. Record and label hamstring curl and terminal knee extension reps (see above), and a few real-phone sessions of every exercise, to check these numbers on real footage instead of motion-capture replays.
