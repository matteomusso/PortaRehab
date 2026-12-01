# PortaRehab camera form check: form rules and sources

Researched 2026-12-01 for the camera form check in the PortaRehab app mockup (`app-mockup/index.html`). These are the rules the app's pose engine uses. They cover only the eight exercises already in the app's rehab programs. The thresholds are starting values chosen from the guidance below; they have not been validated against a goniometer or a physiotherapist yet, so treat them as wellness feedback, not clinical measurement.

## How the engine works

- **Pose:** MediaPipe Pose Landmarker (lite model, `@mediapipe/tasks-vision` 1.2.3) runs in the browser on each camera frame. Nothing leaves the phone.
- **Angles, not pixels:** Landmarks are converted to pixel space and joint angles are computed from three points. Landmarks are smoothed (exponential moving average) and frames where the needed joints have visibility under 0.5 are skipped.
- **Side picking:** In side view the engine uses the side the camera sees best. In front view it tracks the arm that is moving.
- **Rep state machine:** Each exercise has a start angle and a target angle. Progress runs from 0 (start) to 1 (target). A rep starts when progress passes 0.35, its peak is tracked, and it counts when progress falls back under 0.2. The hold time near the top (progress above 0.8) and the lowering time (from the last moment at 90% of the rep's peak until progress falls under 0.2) are measured.
- **Faults:** "Live" faults must hold for 0.3 s during a rep. "Rep" faults are judged when the rep ends. A rep with no faults is a good rep.
- **Spoken cues:** Web Speech API (with a built-in fallback voice). Cues are 1 to 4 words, at most one every 2.5 s, and the most important fault wins.
- **Baselines:** Trunk angle, thigh angle and shoulder height are captured at the start of each rep, so the checks measure change, not the user's resting posture.

## Knee program (ACL reconstruction)

### 1. Seated knee extension (camera: side view, operated leg nearest)
| Check | Rule | Cue |
|---|---|---|
| Range limit | Knee bend at the top must not go more than 10° past the plan's end range (45° bend, per the plan's "90° to 45° until week 12") | "Stop at your limit" |
| Reach | Peak progress at least 85% of the 90° to 45° range | "Straighten a bit more" |
| Thigh stays down | Thigh angle changes less than 10° from the rep start | "Thigh stays on the seat" |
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
| Chest up | Side | Trunk lean from vertical stays under 45° | "Chest up" |
| Heels down | Side | Heel rises less than 10% of shin length | "Heels down" |
| Knees over toes | Front | Knee does not move inside the hip-to-ankle line by more than 25% of hip width | "Knees out over toes" |
| Weight even | Front | Hip midpoint stays within 15% of hip width of the feet midpoint | "Weight even on both legs" |

Sources: CUH NHS (squat in 0° to 60° early, then deeper as able; feet shoulder-width; equal weight on both legs); [NASM, biomechanics of the squat](https://www.nasm.org/resource-center/blog/training/biomechanics-of-the-squat) (knees caving in, excessive forward lean, heels rising; big toe, little toe and heel stay down); [Biomechanical review of the squat, IJSPT 2024](https://pubmed.ncbi.nlm.nih.gov/38576836/) (trunk and tibia angles shift load between hip and knee; spinal flexion lowers tolerance to load). The 45° trunk limit comes from the project's Exercise Form Coach notes.

## Shoulder program (rotator cuff repair)

### 5. External rotation at side (front view, facing the camera)
| Check | Rule | Cue |
|---|---|---|
| Elbow at side | Upper arm stays within 20° of the trunk | "Elbow to your side" |
| Reach | Forearm rotates out at least 75% of 45° (pain-free range, "as far as comfortable") | "Rotate a little further" |
| No shrug | Shoulder-to-ear distance drops less than 20% from the rep start | "Shoulders down" |
| Tempo | Middle of the return takes at least 1.2 s (plan: 3 s return) | "Return slower" |

Sources: [HealthLinkBC, external rotator strengthening](https://www.healthlinkbc.ca/healthwise/external-rotator-strengthening-exercise) (elbow bent 90°, upper arm tucked against a towel roll, rotate slowly); [Mass General Brigham, Shoulder Twelve program](https://www.massgeneralbrigham.org/content/dam/unified-xwalk/pdf/patient-education/english/mass-general-shoulder-twelve-strengthening-program.pdf) ("set" the shoulder blade, move as far as comfortable).

### 6. Internal rotation at side (front view)
Same checks as external rotation, with rotation toward the stomach and a 60° target. Cues: "Elbow to your side", "Rotate across your stomach", "Shoulders down", "Return slower".

Source: [HealthLinkBC, internal rotator strengthening](https://www.healthlinkbc.ca/healthwise/internal-rotator-strengthening-exercise) (elbow at 90°, upper arm against the side or towel, slow turn toward the belly).

### 7. Low row (side view)
| Check | Rule | Cue |
|---|---|---|
| Reach | Elbow comes back to at least 5° behind the trunk line | "Pull your elbow back" |
| No shrug | Shoulder-to-ear distance drops less than 20% | "No shrugging" |
| No lean back | Trunk angle changes less than 12° | "Don't lean back" |
| Tempo | Middle of the return takes at least 1.2 s | "Return slower" |

Sources: [Rehab Hero, seated banded row](https://rehabhero.ca/exercise/seated-banded-row) (squeeze the shoulder blades back; keep the shoulders down and back, away from the upper trapezius); Mass General Shoulder Twelve (keep the shoulder blade set).

### 8. Scaption to shoulder height (front view)
| Check | Rule | Cue |
|---|---|---|
| Height limit | Arm elevation stays under 100° (stop at shoulder height, 90°) | "Stop at shoulder height" |
| Reach | Peak elevation at least 75° | "Raise to shoulder height" |
| Straight elbow | Elbow angle stays above 150° | "Keep your elbow straight" |
| No shrug | Shoulder-to-ear distance drops less than 20% | "Shoulders down" |
| Stand tall | Trunk side tilt changes less than 10° | "Stand tall" |
| Tempo | Middle of the lowering (90% to 20% of range) takes at least 1.2 s | "Lower slower" |

Sources: [Merck Manual, standing shoulder scaption](https://www.merckmanuals.com/en-ca/professional/multimedia/video/standing-shoulder-scaption) (elbow straight, thumb up, about 30° forward in the plane of the scapula, pain-free range); Mass General Shoulder Twelve (limit the raise to 90°, horizontal to the floor).

## What one phone camera can't check yet
- Thumb-up hand position in scaption, and the 30° forward plane (needs depth or a second view).
- Elbow bend during rotations from the front (the forearm points at the camera, so its length is foreshortened).
- Knee alignment and squat depth at the same time (side view sees depth, front view sees knee valgus).
- Pain. The app still asks for pain after every session and stops at the usual red flags.

## Next steps to make it trustworthy
1. Compare the app's knee and shoulder angles against a goniometer on team members (target within ±5°).
2. Have a physiotherapist review the thresholds and the graft-specific range limits.
3. Label recorded reps as good or bad to tune the thresholds, then consider a learned classifier.
