# Form check tests

Scripts used to tune and test the camera form check (v4.00). The method and the results are in [docs/form_rules.md](../../docs/form_rules.md#tuning-on-data-v400). No data is stored here. Download the datasets yourself.

## Data
- **UI-PRMD** (public domain): the `Segmented Movements`, `Incorrect Segmented Movements`, `Movements` and `Incorrect Movements` folders, Vicon positions. Set `UIPRMD` to the folder that holds them.
- **KneE-PAD** (CC BY 4.0): `dataset.zip` from https://zenodo.org/records/12112951, unzipped. Set `KNEEPAD` to its `dataset` folder.
- **REHAB24-6** (CC BY-NC 4.0, testing only): the joint-position CSVs in `standardized_data/`. Set `REHAB24` to the folder that holds `standardized_data`.

## Run
```
pip install numpy scipy scikit-learn pandas mediapipe opencv-python-headless
python extract_engine.py          # copies the app's engine out of index.html
python gen.py                     # UI-PRMD -> phone-camera landmark recordings (streams.bin/json)
python gen_knee.py                # KneE-PAD -> seated knee extension recordings
python gen_rehab24.py             # REHAB24-6 -> squat recordings (testing only)
node run.js old streams res_old.json   # v3.0 engine (old_engine.js)
node run.js new streams res_new.json   # v4.00 engine (the code in index.html)
python evalres.py streams res_old.json res_new.json
python tune_rules.py              # fit each threshold leaving one person out
python train.py                   # learned classifier comparison
```
- `synth.py` holds the camera and the MediaPipe noise model.
- `runmp.py` runs real MediaPipe on a video, which is how the noise was matched.

## CDC good-form videos
Download the four public-domain CDC "Muscle Strengthening" videos (half squat, leg extension, leg curl, row machine) from Wikimedia Commons into a `cdc/` folder here, named `Half_squat.webm`, `Leg_Extension.webm`, `Leg_Curl.webm` and `Row_Machine.webm`.
```
python runmp.py cdc/Half_squat.webm full whole cdc/Half_squat.json   # same for the other three
python cdc_segments.py Half_squat      # finds the camera cuts and how visible the body is in each shot
python cdc_streams.py                  # turns the usable shots into app-preview recordings (cdc/streams.bin/json)
node run.js old cdc/streams cdc/res_old.json
node run.js new cdc/streams cdc/res_new.json
node turn_check.js                     # body-turn angle from MediaPipe depth, used to set the 45° front-view check
```

## Real MediaPipe output (Clemente et al., CC BY 4.0)
Download `3D-HPE-dataset.zip` from https://zenodo.org/records/10408307, unzip it and set `CLEMENTE` to the `3D-HPE-dataset` folder.
```
python gen_clemente.py                       # squat, seated knee extension and abduction -> streams_clem.bin/json
node run.js old streams_clem res_clem_old.json
node run.js new streams_clem res_clem_new.json
python eval_clemente.py old new              # rep counts and false alarms
node quick_cue_count.js streams_clem kx      # how often "Slower so it counts" comes up
```
