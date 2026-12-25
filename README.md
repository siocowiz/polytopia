# Salakot

An experimental Filipino-inspired Oumaji head cosmetic. The woven salakot, gold finial and red band are original artwork. The design is stylized, not a historical reconstruction.

<img src="salakot.png" width="260" alt="Warrior with a woven salakot and gold earring">

## Choosing a look

In the patched test copy, select Oumaji and use the existing skin picker.

- **Default** keeps the original Oumaji head.
- **Khondor** uses the Salakot head and outline. The name, other Khondor cosmetics and availability remain as before. This requires an already available Khondor slot.

This is a two-choice prototype. It does not add a third slot, change unlocks, or modify game rules. To keep the unmodified Khondor art, retain the original installation.

## Local test build

The patch targets one specific Android 2.18.3.16970 build. It checks its SHA-256 before processing. The input is a third-party modified package whose safety has not been established. Only work with files you trust and have permission to modify. Use an isolated test device or emulator. Keep your original installation and saves intact. No APK, game assets or signing keys are distributed here.

Use Python 3.11 or 3.12 in a virtual environment, a JDK and Android SDK Build Tools 35 on PATH. From this directory run the following commands with your local input file.

```sh
python -m pip install -r requirements.txt
python pack.py input.apk unsigned.apk
zipalign -P 16 4 unsigned.apk aligned.apk
keytool -genkeypair -keystore local.jks -alias local -keyalg RSA -validity 3650 -dname "CN=LocalTest"
apksigner sign --ks local.jks --out test.apk aligned.apk
apksigner verify test.apk
python check.py input.apk test.apk
```

Generate the local key once. Keep it private. The test copy shares the original package name and has a different signature, so it cannot update an installation signed by another key.

## Validation

The packer edits ETC2 blocks inside the two alternate sprite meshes and skips blocks intersecting other sprite meshes. Very small mip levels may retain old details. The checker compares the default and alternate full-resolution head regions and checks package changes outside signature metadata.

Local packaging and signature checks passed. Android startup, Unity bundle validation, on-device positioning and the live skin selector remain untested. To test, compare the default and Khondor selections in separate offline games at multiple zoom levels. Check the outline, then switch back to Default.
