# Dollars MONO | Job 0010b | 21 Dec 2026

## Running instance

At 11:59:52 Dubai time, Get-Process showed Dollars_MONO, PID 60552, title Dollars_MONO. Skipped batch by design. No exit code, report or exports. No interaction with the controls. Windows uninstall DisplayVersion is 261203. The executable under C:\Program Files\SunnyView\Dollars_MONO reports Unity 6000.3.15f1, file version 6000.3.15.12692100.

- nvidia-smi showed PID 60552 as C+G on GPU 0 (RTX 5060 Laptop, WDDM), process memory N/A. Get-Counter '\GPU Process Memory(pid_60552*)\Dedicated Usage' showed 1,066,770,432 bytes (about 1,017 MiB) on one adapter and zero on the other two. This is a running-window snapshot, not a peak during tracking.
- netstat -ano for that PID showed UDP 0.0.0.0:60629 and three established outbound TCP connections from local ports 53060, 54502 and 57643 to remote port 443. No listening TCP socket. Destination settings below do not imply local listeners.
- No Player.log or Player*.log found under %USERPROFILE%\AppData\LocalLow\SunnyView, including hidden files. No log evidence for the GPU, inference provider, camera list or errors. The separate device survey in camera_modes.txt lists OBS Virtual Camera. DirectShow read it successfully during this job.
- Process modules included onnxruntime.dll (1.23.20250926.7.0b2c4ac), DirectML.dll (1.15.4), mediapipe_c.dll, D3D11, D3D12 and nvcuda64.dll. The first three ship in Dollars_MONO_Data\Plugins\x86_64 alongside onnxruntime_providers_shared.dll and HandNative.dll. No TensorRT DLL or standalone ONNX or engine file found. An empty Hand\trt_cache directory alone does not show which provider ran.

## Install inventory

All files over 10 MiB by recursive Get-ChildItem, in bytes. Data paths below start at Dollars_MONO_Data.

| File | Bytes |
|---|---:|
| StreamingAssets/models.bytes | 1,570,738,520 |
| bin/ffmpeg.exe (install root) | 211,091,968 |
| bin/ffprobe.exe (install root) | 210,895,360 |
| sharedassets1.assets | 154,464,820 |
| GameAssembly.dll (install root) | 82,998,272 |
| sharedassets0.assets | 56,180,640 |
| UnityPlayer.dll (install root) | 36,286,376 |
| Plugins/x86_64/DirectML.dll | 18,527,776 |
| il2cpp_data/Metadata/global-metadata.dat | 17,499,656 |
| Plugins/x86_64/onnxruntime.dll | 17,201,208 |
| Plugins/x86_64/mediapipe_c.dll | 16,517,632 |
| resources.assets.resS | 11,510,624 |

models.bytes looks like a model pack. Its header does not identify the model architecture or format. Unity asset contents are unknown. Other model files in StreamingAssets identified by the TFL3 signature or ZIP directory follow.

| File | Bytes | Format |
|---|---:|---|
| face_blendshapes.bytes | 955312 | TFLite |
| face_detection_short_range.bytes | 229714 | TFLite |
| face_landmarker_v2_with_blendshapes.bytes | 2357924 | ZIP with three TFLite models and binarypb metadata |
| face_landmark_with_attention.bytes | 2495106 | TFLite |
| hand_landmark_full.bytes | 5478917 | TFLite |
| hand_recrop.bytes | 123792 | TFLite |
| iris_landmark.bytes | 2640568 | TFLite |
| palm_detection_full.bytes | 2339846 | TFLite |
| pose_detection.bytes | 2959046 | TFLite |
| pose_landmark_lite.bytes | 2818358 | TFLite |

## Saved settings

%USERPROFILE%\AppData\LocalLow\SunnyView\Dollars_MONO\settings.json holds the following snapshot. It may differ from unsaved UI state. Numeric menu mappings are unverified.

- camID 0, resoID 3, flipped 1, rotation 0, mode 2, calibrationCountdown 5, multi 0, peopleTracked 1, facecap 1, handEnhance 1, showskeleton 1, showfps 1.
- Possible filter or ground controls include enhanced 1, sensitivity 5, facesensitivity 3, snap 0, strength 1, tolerance 4 and realHeight 1.7. No explicit smoothing, floor or foot field. Do not infer a foot lock from snap alone.
- ip 127.0.0.1, backendport 5000, frontendport 4999, port 39539, portUE 39639, portLLPlugin 12351, portLiveLink 11111, portOSCTracker 9000, portBlender 40339, portSteamVR 40439, portVAM 39739, portiClone 39839, portvvvv 39939. Also llfsubject (name only).
- syncUE, syncLLPlugin, syncLiveLink, syncOSCTracker, syncUnity, syncBlender, syncSteamVR, syncVAM, synciClone and syncvvvv all 0. steamVRMode 0, inZOI 0.

HKCU\Software\SunnyView\Dollars_MONO mainly contains Unity window preferences. No readable camera or streaming controls there. Identifier and session names only, with Unity hash suffixes omitted here for readability: unity.cloud_userid, unity.player_session_count, unity.player_sessionid, unity_connect.mega_session_id, unity_connect.installation_id, unity_connect.session_id. Three opaque preference names end in _h2560576584, _h1883606084 and _h3768006887. No values read for these entries.

## Public UE5 downloads

Both [vendor downloads](https://www.dollarsmocap.com/download) passed Python ZipFile.testzip(). Stored under bakeoff/dollarsmono/third_party only. Neither ZIP contains a licence file. Redistribution rights and runtime compatibility remain unverified.

- [Live Link](https://kilimanjaro.dollarsmocap.com/DollarsMoCapLiveLink_UE5.3-5.9.zip) has 5.3, 5.4, 5.5, 5.6, 5.7, 5.8 and **5.9** folders, each with C++ and a DLL. The 5.9 descriptor specifies 5.9.0. The Win64 DLL is for UnrealEditor. DollarsMoCapLiveLinkSource.h and .cpp use UDP port 12351 by default and parse UTF-8 JSON with name (fallback DollarsMoCap), present and bones. Bone fields include rotation x/y/z/w, position x/y/z and scale x/y/z.
- [UE5 OSC](https://kilimanjaro.dollarsmocap.com/UE5/Dollars.zip) is labelled 5.3 and above. No version folders or specific 5.9 build. Blueprints and Structures contain seven .uasset files, no C++, DLL or .uplugin. BP_DollarsReceiver references OSC addresses and float arrays. No verified address or argument layout yet. The [UE receiver guide](https://docs.dollarsmocap.com/ue-multiplayer/) and saved portUE agree on base 39639. Job brief expects one port per person through 39643. [Plugin guide](https://docs.dollarsmocap.com/ue-getstarted/).
