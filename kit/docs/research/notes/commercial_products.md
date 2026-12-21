# Commercial and turnkey single-webcam real-time body tracking for Unreal Engine (as of 18 December 2026)

## Brief

Topic: commercial (paid or freemium) turnkey markerless motion capture products that work from ONE RGB camera, LIVE, for driving characters in Unreal Engine 5.9.

Project: "Echo Park", a dance video attraction at House of Hype (Dubai Mall). Guests stand in marked boxes in a closed green room with studio lights, facing a screen where virtual dancers copy their pose live like a mirror. Take length about 30 s, recorded live. Target 4 to 5 guests at once, each driving a different dancer.

Fixed constraints (18 Dec 2026): one RGB webcam only (assume 1080p60 or 4K30), no depth, no multi-camera, no suits or markers. Live only, no offline or second pass, low latency. At least 4 to 5 full bodies side by side, about 2.5 to 5 m from the camera. Must be right: arms, legs, torso and spine, head direction, feet (heel/toe direction, planted feet that do not slide). Fingers and face not needed. Pose only (no room travel). Occlusion bridged by prediction and interpolation on our side. Lighting fully controllable. Production PC: RTX 5090 32 GB, shared with Unreal rendering. Dev laptop: RTX 5060 Laptop 8 GB. Windows 11. No licence restriction (research-only and paid are fine), but licence and cost must be recorded because the venue is commercial. Single criterion: best possible result.

Objective: a sourced buyer's comparison of every relevant paid or freemium product, ending with a ranked top 3 for these constraints and a clear statement on whether any commercial product beats the best open models for this case.

Key questions: (1) which products give live body tracking from one RGB camera in Dec 2026, and for each: single or multi camera, real time or upload, people count, feet, output and Unreal integration; (2) local or cloud, GPU, latency; (3) quality evidence; (4) price and licence, SDK, trial; (5) company health in late 2026; (6) has Epic shipped its own markerless capture.

Method note: web search and fetch only, no sign-ups, no downloads, no vendor contact. Several vendor pages are JavaScript-heavy or blocked to the fetch tool, so some entries are marked [unverified]. No page contained instructions addressed to an AI (none noticed). Today is 18 Dec 2026; the notes reflect pages as the fetch tool returned them (some are cached copies, dated where the tool gave a date).

## BOTTOM LINE (read this first)

- I found NO commercial product with verified evidence of all of: live, one RGB camera, 4 to 5 people at once, good feet, and Unreal integration. The market has split into (a) live products that need 4 to 8 cameras (Move Live, Captury, Vicon/Theia), (b) single-camera products that are upload-and-wait (Move One and Move Gen 2 API, Rokoko Vision 3.0, Flow Studio, DeepMotion Animate 3D, Epic's new MetaHuman Animator Markerless Mocap), and (c) live single-camera tools that track one person (VTuber-class tools, Dollars MONO, Pose AI).
- The most important 2026 news: Epic shipped its own markerless body capture (MetaHuman Animator Markerless Motion Capture, June 2026, UE 5.8+, improved in 5.9) but it is OFFLINE. RADiCAL Live (the best-known cloud live single-camera service) is closed (portal shut 6 July 2026, tech sold to Autodesk). Move AI was bought out of distress by Oxford Metrics (Vicon) in October 2026.
- Closest candidates on paper: DeepMotion Animate 3D Real-Time SDK (single camera, multi-person claims, contact sales, evidence thin), Dollars MONO (cheap, live, single skeleton so needs one instance per person), and depth-oriented SDKs Nuitrack and LIPSense (RGB-only support unconfirmed). All three need a hands-on test before anyone trusts them.
- Commercial products do not appear to beat the best open models for this case. See the last section.

## 1. Which products offer LIVE body tracking from ONE RGB camera in Dec 2026? (product-by-product table)

### Takeaway
Only a handful of products are both live and single-camera, and almost all of those track one person. Multi-person single-camera products (Move s2, DeepMotion Animate 3D, Epic/Meshcapade) are offline. Nothing verified delivers 4 to 5 people live with feet from one camera.

### Cited Findings

Summary table (L = live, S = single RGB camera, N = people, F = feet/full body evidence, UE = Unreal route). "Out" lines say why a product is excluded.

| Product | L | S | N | UE route | Verdict |
|---|---|---|---|---|---|
| Epic MetaHuman Animator Markerless Mocap (Meshcapade tech) | No (offline) | Yes (webcam enough) | Unconfirmed | Native UE 5.8+ plugin | Out for live; quality yardstick |
| Move Live / Move Live 2.0 | Yes | No (4 to 8 cams) | 2 to 4 | Live Link plugin | Out |
| Move One / Gen 2 s2 | No (upload) | Yes | s2 multi-actor | FBX | Out for live |
| Move Gen 2 s2-light | "Near real time" but listed as batch, 0.5 to 1x real time | Yes | 1 | FBX/BVH | Out (not live) |
| RADiCAL Live / Core | Live was cloud | Yes | n/a | UE5 plugin | Closed 6 Jul 2026 |
| DeepMotion Animate 3D / Real-Time SDK | SDK claimed live | Yes | up to 8 (offline product) | Contact sales | Candidate [thin evidence] |
| Dollars MoCap MONO | Yes | Yes | 1 skeleton | Unreal/Unity claimed | Candidate (multi-instance) |
| Nuitrack AI | Yes | RGB-only [unverified] | not stated | UE5 plugin, MetaHuman | Candidate if RGB works |
| LIPSense 3D Body Pose SDK | Yes | camera type not stated | up to 43 | Unreal not stated | Candidate [unverified] |
| Pose AI (PoseCam / Studio) | Yes | Yes (Windows webcam) | not stated | Live Link plugin | Weak candidate |
| Captury Live | Yes | No | multi | Unreal, Unity | Out |
| Vicon Markerless / Theia | No / not stated | No | multi | not stated | Out |
| Rokoko Vision 3.0 | No (cloud upload) | Yes | not stated | export | Out |
| Autodesk Flow Studio | No (cloud) | Yes | n/a | scene import | Out |
| Reallusion (iClone Motion LIVE, AccuFACE, AccuPOSE) | Body webcam live not listed | n/a | n/a | n/a | Out |
| Remocapp | Yes | No (2 cameras) | not mentioned | Live Link tutorial | Out |
| Webcam Motion Capture | Yes | Yes | 1 | VMC-style [unverified] | Single-person VTuber tool |
| Warudo | Yes (MediaPipe) | Yes | not mentioned | not mentioned | Single-person VTuber tool |
| Stereolabs ZED | Yes | No (their stereo camera) | multi | Live Link for UE5 | Out |

Per-product detail:

**Epic MetaHuman Animator Markerless Motion Capture (new in 2026)**
- Epic says MetaHuman Animator can capture body motion, alone or with the face, from a single off-actor camera, no mocap rig or markers; processing is offline on your machine; "a webcam is enough"; marked Experimental; the technology is Meshcapade's markerless mocap, delivered as a Windows Fab plugin Source: [MetaHuman 5.8 announcement](https://www.metahuman.com/news/metahuman-5-8-is-now-available)
- Requires UE 5.8 or later, MetaHuman Animator plugin, plugin from Fab, Windows only, DirectX 12; recommended 16+ physical CPU cores, 32 GB RAM, GPU like RTX 3070 with 8 GB VRAM; local, footage stays on the workstation; free including commercial use per the Fab listing; output is an animation sequence including hands; Epic's own text calls experimental features not production ready; the reviewer had not checked multi-actor support Source: [Digital Production, 23 Jun 2026](https://digitalproduction.com/2026/06/23/metahuman-gets-markerless-mocap/)
- Epic's docs describe it as generating full-character animation from standard video for Fortnite characters, MetaHumans and others (page body did not load for the fetch tool) Source: [Epic docs](https://dev.epicgames.com/documentation/metahuman/metahuman-animation-from-mono-video-capture-in-unreal-engine)
- UE/MetaHuman 5.9 release notes: new tilt-correction model for camera pitch and roll, SMPL-FN performer skeleton that stays closer to captured motion and retargets more cleanly, UEFN character preview, and "more accurate from a single camera, less cleanup"; nothing on real time, multi-person or Live Link Source: [MetaHuman 5.9 released (Epic forum)](https://forums.unrealengine.com/t/metahuman-5-9-released/2880278.md)
- Forum thread for the plugin: no multi-person support stated; a user tip says two people can be tracked by processing first, then occluding the tracked performer; processing runs in passes, one user warns it "might be very long"; 29.97/30 fps frame-rate issue; install errors with antivirus and Smart App Control; "no cloud, no credits" Source: [Epic forum thread](https://forums.unrealengine.com/t/epic-games-metahuman-animator-markerless-motion-capture-plugin/2729293.md)
- Epic ran an "Inside Unreal" deep dive livestream on 19 Nov 2026 with Michael Black from Epic's research team; a user asked whether the MAMMA pipeline will be integrated for multi-camera input; no answer shown Source: [Epic forum announcement](https://forums.unrealengine.com/t/metahuman-animator-markerless-motion-capture-deep-dive-inside-unreal/2858734)
- Third-party tool TechAnim (Enter Reality, 30 Sep 2026) batch-solves multiple takes with the plugin in UE 5.8, confirming it is a batch workflow Source: [Epic forum](https://forums.unrealengine.com/t/enter-reality-techanim-markerless-mocap/2835805)
- Epic acquired Meshcapade (reported 24 Feb 2026, closing reportedly April); the core technology is expected to be integrated into MetaHuman and Unreal Engine Source: [80.lv](https://80.lv/articles/ai-motion-capture-startup-meshcapade-now-part-of-epic-games)

**Move AI** (Move Live, Move One, Gen 2)
- Move Live 2.0 docs: minimum 4 cameras for 1 actor, 6 to 8 for larger volumes, up to 4 actors only in a 12 to 14 m volume with 8 cameras, 2 actors with 6 cameras; about 100 ms latency; Live Link plugin for Unreal; Ubuntu 22.04 with RTX A6000; runs locally, no internet in normal operation; virtual licence tied to the host; price by contract Source: [Move Live 2.0 docs](https://docs.move.ai/knowledge/move-live-2.0-documentation)
- Move's real-time page lists 4 to 8 FLIR cameras, up to 2 people, 100 ms, UE5 plugin, no single-camera option, price on request (conflicts with the 4-actor figure above) Source: [move.ai/real-time](https://move.ai/real-time)
- Gen 2 (unveiled 6 Mar 2025): s2 and s2-light are single camera; s2 can track multiple actors from one camera; s2-light is up to 20x faster and aimed at near real-time uses; m2-xl tracks 20+ people with multiple cameras Source: [move.ai/gen-2](https://www.move.ai/gen-2)
- Developer docs for s2-light: processing type batch, about 0.5 to 1x real time, ONE person, single camera, FBX/BVH/JSON/CSV output, "Enterprise-only", lower quality than multi-camera models, price via sales Source: [developers.move.ai s2-light](https://developers.move.ai/docs/models/s2-light)
- A July 2024 independent-style write-up of Move Live (4 to 8 cameras, under 100 ms, used for Nike activations) gives no independent test numbers Source: [Creative Bloq](https://www.creativebloq.com/entertainment/vfx/the-future-of-motion-tracking-is-ai-markerless-and-real-time)

**RADiCAL (Live, Core)**
- Autodesk bought the core technology and IP; Radical Core was an offline single-camera service exporting FBX; Radical Live was a cloud service streaming to Blender, Maya, Unity or UE5; the web portal closed 6 July 2026; user data not transferred; article dated 9 Apr 2026 Source: [CG Channel](https://www.cgchannel.com/?p=175200)
- RADiCAL's older Live for Unreal plugin pages existed (v1.3, 1.4) but the Notion pages did not load; so people count and version support are [unverified] Source: [RADiCAL Notion](https://radicalmotion.notion.site/RADiCAL-Live-for-Unreal-Engine-1-4-0f02dc8deb1a469987ab8556243f36b6)

**DeepMotion (Animate 3D, Real-Time SDK)**
- Animate 3D page: "real time body tracking" and an "Animate 3D Real-Time SDK", described as a lightweight version; up to 8 people from a single video; both API and Real-Time SDK are "Contact Sales"; accounts are free with paid upgrades; newest dated item on the page is June 2025; Unreal listed as a companion tool (a UE5 retargeting blog post dated 3 Dec 2024) Source: [DeepMotion Animate 3D](https://deepmotion.com/animate-3d)
- Release notes: multi-person tracking beta added Oct 2023 (V5.0) for up to 8 people; newest release entry is Dec 2023 (V5.1); no real-time or SDK details Source: [DeepMotion release updates](https://deepmotion.com/release-updates)

**Dollars MoCap (MONO, VIVA, DEEP)**
- Dollars MONO: markerless full-body skeleton from a simple webcam, no depth; tracks a single 3D skeleton including fingers and face; free trial with limits; lifetime licence exists; 25 percent discount code for vvvv users Source: [vvvv blog 2025](https://vvvv.org/blog/2025/introducing-dollarsmocap)
- A directory listing says Windows only, $99 one-time, real-time from webcam or video file, integrates with Unity and Unreal, BVH recording (aggregator, treat as soft) Source: [ToolPilot](https://www.toolpilot.ai/products/dollars-mono)
- VIVA and DEEP: I could not find what these are or whether they differ in camera count [unverified].

**Nuitrack (3DiVi)**
- SDK with a classical lightweight skeleton engine and a deep-learning AI engine; Unreal Engine 5 MetaHuman native support listed (25Q2, v0.38.2); supported sensors listed are mostly depth cameras; RGB-only webcam support not stated Source: [Nuitrack SDK GitHub](https://github.com/3DiVi/nuitrack-sdk)
- Site lists a Creative AI Subscription at $199 per year per sensor and a Nuitrack AI Subscription at $49.99 licensed annually per sensor, Unreal plugin included, UE 5.6 mentioned; perpetual licence exists, price not shown Source: [nuitrack.com](https://nuitrack.com/)
- Unreal forum users report joints "not stable in AI mode" in one version, with a suggestion to use an older version Source: [Epic forum Nuitrack thread](https://forums.unrealengine.com/t/ue-store-real-time-full-body-tracking-for-ue5-nuitrack-plugin/1331349?page=2)

**LIPSense 3D Body Pose SDK (LIPS)**
- Real-time tracking of up to 43 people (depending on host), 32 full-body points (Professional adds 40 hand points), XYZ output; free for development, sessions up to 20 minutes; production needs a runtime licence; camera type and Unreal support not stated on the page, and LIPS is a depth-camera company, so RGB-only operation is doubtful [unverified] Source: [LIPS InnoZone 2026](https://www.lips-hci.com/post/lips-innozone-2026)

**Pose AI**
- PoseAI Studio/PoseCam: stream or record real-time mocap from a Windows webcam, plugin slug "poseai-livelink", $14.99 per year with one-week trial, not a replacement for multi-camera studio mocap, multi-person not mentioned; post dated 6 Feb 2024, so 2026 status unknown Source: [Epic forum](https://forums.unrealengine.com/t/poseai-studio-posecam-for-windows-new-ue-built-tool-for-quick-and-easy-motion-capture-recording/1669740)

**Others, one line each**
- Captury Live: real-time multi-actor, streams to Unity and Unreal, sold as turnkey hardware plus software; the only webcam product on the page is CapturyFace (face only); multi-camera body capture so out Source: [captury.com](https://captury.com/)
- Vicon Markerless / Theia: multi-subject tracking from "video cameras", batch video processing described, no real-time or Unreal statement found, multi-camera so out Source: [Vicon markerless](https://www.vicon.com/software/markerless)
- Rokoko Vision 3.0 (16 Jul 2026): monocular, cloud upload, replaces the old dual-camera mode; Basic $10/month (10 min), Pro $50/month (250 min); offline so out Source: [Rokoko](https://www.rokoko.com/insights/introducing-rokoko-vision-3-0)
- Autodesk Flow Studio (ex Wonder Studio): cloud, any camera including webcams, scenes importable to Maya, Blender, Unreal; not real time so out Source: [Autodesk](https://www.autodesk.com/solutions/markerless-motion-capture)
- Reallusion iClone Motion LIVE: body devices listed are suits and optical systems; webcam is listed for face only; AccuFACE 2 is offline video face tracking; so no live webcam body tracking from this page Source: [Reallusion](https://www.reallusion.com/iclone/motion-capture)
- Remocapp: needs "two webcams or two cellphone cameras", real-time, 14-day trial, UE 5.6 Live Link tutorial exists; multi-camera so out Source: [remocapp.com](https://www.remocapp.com/)
- Webcam Motion Capture: single-user VTuber tool using device camera, live capable, tracks head, upper body, fingers and face, free beta; full-body legs not described; 10 Jun 2025 article Source: [80.lv](https://80.lv/articles/full-body-motion-tracking-for-vtubers-using-only-your-webcam)
- Warudo: built-in webcam tracking via MediaPipe or OpenSeeFace; people count and Unreal not mentioned; single-avatar VTuber platform Source: [Warudo docs](https://docs.warudo.app/docs/mocap/overview)
- Stereolabs ZED Live Link for UE5 exists but the product is built around their stereo camera, so out; I did not open the page and rely on general knowledge here [unverified] Source: [Stereolabs docs listing](https://stereolabs.com/docs/livelink/livelink-ue5)

### Inferences
- A single live skeleton per camera crop is the only way most live single-camera tools could serve 4 to 5 guests: run one tracker instance per person on a cropped virtual camera. This is my inference, not a vendor feature, and it multiplies GPU load while Unreal is also rendering.
- Because the Epic plugin and Move s2 both take whole video files, a "live" use would need a take-length delay. That breaks the project rule "live only".

### Gaps
- I could not read the pages for: MocapForAll, ThreeDPoseTracker (TDPT), XR Animator, QuickMagic, Plask, Kinetix, Theia pricing, Dollars MONO official site. From memory only (not verified): TDPT and XR Animator are free single-person tools and MocapForAll uses multiple cameras. Treat as [unverified]. QuickMagic, Plask and Kinetix are upload-based cloud services in my recollection [unverified]; I found no 2026 evidence that any is live.
- What Dollars VIVA and DEEP are.
- Whether DeepMotion's Real-Time SDK exists as a shippable product in 2026 and how many people it tracks (the page names it, with no details).
- Whether any new 2026 live multi-person single-camera commercial product exists that my searches missed; two broad searches returned only academic papers (XNect etc.) and the open-source tools covered by other researchers.

## 2. Has Epic Games shipped markerless body capture of its own (MetaHuman Animator, Live Link, UE 5.6 to 5.9)?

### Takeaway
Yes, in June 2026 with UE/MetaHuman 5.8, and improved in 5.9, but it is offline, experimental, Windows only, and not a Live Link real-time feed. I found no Epic statement of a live or multi-person version.

### Cited Findings
- Offline on your machine, single off-actor camera, webcam enough, experimental, from Meshcapade technology Source: [MetaHuman 5.8](https://www.metahuman.com/news/metahuman-5-8-is-now-available)
- Free plugin (Fab) including commercial use, local processing Source: [Digital Production](https://digitalproduction.com/2026/06/23/metahuman-gets-markerless-mocap/)
- 5.9 adds tilt correction, SMPL-FN skeleton, better single-camera accuracy; no live mention Source: [MetaHuman 5.9 released](https://forums.unrealengine.com/t/metahuman-5-9-released/2880278.md)
- Epic bought Meshcapade, an MPI SMPL-based team, announced Feb 2026 Source: [80.lv](https://80.lv/articles/ai-motion-capture-startup-meshcapade-now-part-of-epic-games)
- Separate from this, MetaHuman Animator's real-time face capture via Live Link Face already existed (face only; the earlier PC Gamer piece covers UE 5.6 integration) Source: [PC Gamer](https://www.pcgamer.com/hardware/unreals-metahuman-animator-can-generate-surprisingly-lifelike-animation-with-just-your-phone-and-its-now-integrated-directly-into-unreal-engine-5-6)

### Inferences
- Epic now owns a top-tier academic markerless body model team, and Michael Black's involvement suggests the same models underlie any future real-time effort, but this is speculation with no source stating a live roadmap.
- The Epic plugin is useful as an offline reference to score the live pipelines against (ground truth proxy), not as a shipping solution.

### Gaps
- No documentation page body loaded (Epic docs fetched as empty), so exact limits (max people, duration, camera tilt) are not confirmed. The CG Channel article (18 Jun 2026) was blocked to the fetch tool.
- No independent quality tests (feet, jitter, occlusion) found.

## 3. Local or cloud, GPU needs, latency

### Takeaway
Live products with published numbers (Move Live) are local with about 100 ms latency but need 4 to 8 cameras and a workstation GPU. The cloud single-camera services (RADiCAL Live, Rokoko, Flow Studio, DeepMotion cloud) are off the table for a venue that needs deterministic latency, and RADiCAL is closed anyway.

### Cited Findings
- Move Live: local, no internet in normal operation, about 100 ms, RTX A6000, Ubuntu 22.04 Source: [Move Live 2.0 docs](https://docs.move.ai/knowledge/move-live-2.0-documentation)
- Epic markerless: local, DX12, 8 GB VRAM class GPU recommended, 16 cores Source: [Digital Production](https://digitalproduction.com/2026/06/23/metahuman-gets-markerless-mocap/)
- RADiCAL Live and Rokoko Vision 3.0 and Flow Studio are cloud services Source: [CG Channel](https://www.cgchannel.com/?p=175200), [Rokoko](https://www.rokoko.com/insights/introducing-rokoko-vision-3-0), [Autodesk](https://www.autodesk.com/solutions/markerless-motion-capture)
- Move s2-light processes at about 0.5 to 1x real time (batch) Source: [developers.move.ai](https://developers.move.ai/docs/models/s2-light)
- Dollars MONO and Nuitrack run on the local PC (Windows SDK/app); latency not published for either Source: [ToolPilot](https://www.toolpilot.ai/products/dollars-mono), [Nuitrack GitHub](https://github.com/3DiVi/nuitrack-sdk)

### Inferences
- A 5090 has ample headroom for one or several local trackers alongside Unreal, but I have no vendor figure on per-person GPU cost for any commercial tracker.

### Gaps
- No published end-to-end latency for any single-camera live product (Dollars, Nuitrack, DeepMotion SDK, Pose AI).
- Whether Dollars MONO or Nuitrack AI need internet for licence checks.

## 4. Quality: independent reviews, comparisons, user reports

### Takeaway
Independent evidence is very thin. Nothing found compares commercial single-camera trackers side by side on jitter, foot sliding, occlusion and multi-person identity.

### Cited Findings
- Epic plugin: one forum user says results are "pretty good" for a first release; others report setup problems; no foot sliding or occlusion tests Source: [Epic forum](https://forums.unrealengine.com/t/epic-games-metahuman-animator-markerless-motion-capture-plugin/2729293.md)
- Move s2-light is documented as lower quality than multi-camera models, with smaller capture areas Source: [developers.move.ai](https://developers.move.ai/docs/models/s2-light)
- Nuitrack AI mode: a user reports unstable joints in one version Source: [Epic forum](https://forums.unrealengine.com/t/ue-store-real-time-full-body-tracking-for-ue5-nuitrack-plugin/1331349?page=2)
- Move Live: OMM reports no noticeable latency at Nike activations (vendor-sourced anecdote, multi-camera) Source: [Creative Bloq](https://www.creativebloq.com/entertainment/vfx/the-future-of-motion-tracking-is-ai-markerless-and-real-time)

### Inferences
- With a 5090 and controlled lighting the head-to-head test the project plans is the only way to get real quality numbers for these products.

### Gaps
- No YouTube, Reddit, 80.lv or fxguide comparison found that covers foot contact, occlusion or multi-person ID for any product. I did not search Reddit directly beyond general queries.

## 5. Price, licence, SDK, trial

### Takeaway
Prices that are public: Dollars MONO about $99 lifetime, Nuitrack $49.99 to $199 per sensor per year, Pose AI $14.99/year, Rokoko $10 to $50/month, Epic plugin free. Everything with real multi-person or SDK capability is "contact sales".

### Cited Findings
- Epic plugin: free including commercial use (per Fab listing as reported) Source: [Digital Production](https://digitalproduction.com/2026/06/23/metahuman-gets-markerless-mocap/); Fab page itself could not be fetched, so confirm the licence text before relying on it.
- Dollars MONO: free trial with limits and lifetime licence; about $99 per aggregator Source: [vvvv](https://vvvv.org/blog/2025/introducing-dollarsmocap), [ToolPilot](https://www.toolpilot.ai/products/dollars-mono)
- Nuitrack: $49.99 annual (Nuitrack AI) or $199 per year (Creative AI) per sensor, Unreal plugin included, perpetual licence price not shown Source: [nuitrack.com](https://nuitrack.com/)
- Move: Move Live licensing by contract, s2-light Enterprise-only with sales pricing Source: [Move docs](https://docs.move.ai/knowledge/move-live-2.0-documentation), [developers.move.ai](https://developers.move.ai/docs/models/s2-light)
- DeepMotion Animate 3D API and Real-Time SDK: Contact Sales Source: [DeepMotion](https://deepmotion.com/animate-3d)
- LIPSense SDK: free dev evaluation (20-minute sessions), production runtime licence required Source: [LIPS](https://www.lips-hci.com/post/lips-innozone-2026)
- Rokoko Vision: Basic $10/month, Pro $50/month, free trial Source: [Rokoko](https://www.rokoko.com/insights/introducing-rokoko-vision-3-0)
- Pose AI: $14.99 per year, one-week free trial (2024) Source: [Epic forum](https://forums.unrealengine.com/t/poseai-studio-posecam-for-windows-new-ue-built-tool-for-quick-and-easy-motion-capture-recording/1669740)

### Inferences
- None of the cheap per-seat licences state terms for a paid public attraction; for any shortlisted product, ask the vendor in writing for a commercial public-venue licence (not done here, per rules).

### Gaps
- Commercial-use and public-installation terms are not stated for Dollars, Nuitrack (beyond per-sensor licensing), Pose AI, DeepMotion SDK. DeepMotion, Move and Dollars prices beyond those shown unknown.

## 6. Company health and support in late 2026

### Takeaway
The sector consolidated in 2026: RADiCAL closed, Move AI sold for a small sum, Meshcapade absorbed into Epic. Only Epic, Rokoko, Autodesk, Reallusion and Vicon look stable; the small vendors carry more risk.

### Cited Findings
- RADiCAL: tech sold to Autodesk, portal closed 6 Jul 2026 Source: [CG Channel](https://www.cgchannel.com/?p=175200)
- Move AI: Oxford Metrics paid £525,000 in cash for the assets (about £725,000 with costs), reported 9 Oct 2026; Move AI had unaudited 2025 revenue of £1.1m; the page does not say what happens to the products Source: [Dealroom](https://dealroom.co/news/161110-oxford-metrics-buys-move-ai-for-525-000-cuts-profit-outlook/)
- Meshcapade: acquired by Epic, 2026 Source: [80.lv](https://80.lv/articles/ai-motion-capture-startup-meshcapade-now-part-of-epic-games)
- DeepMotion: newest dated site item June 2025, newest release note Dec 2023; no 2026 activity seen Source: [DeepMotion](https://deepmotion.com/animate-3d), [release notes](https://deepmotion.com/release-updates)
- Nuitrack: latest SDK entry 25Q2 (0.38.2) on GitHub (checked via cached page Nov 2026) Source: [GitHub](https://github.com/3DiVi/nuitrack-sdk)
- Rokoko shipped Vision 3.0 on 16 Jul 2026; Reallusion shipped AccuFACE 2 in July 2026 Source: [Rokoko](https://www.rokoko.com/insights/introducing-rokoko-vision-3-0), [CG Channel](https://www.cgchannel.com/2026/07/reallusion-launches-accuface-2/) (title seen in search result only)

### Inferences
- DeepMotion looks quiet in 2026 and its SDK would need a direct support check before relying on it.
- Move Live support after the Vicon deal is uncertain.

### Gaps
- Status in 2026 of Dollars MoCap, Pose AI, Plask, Kinetix, QuickMagic, XR Animator, TDPT not verified.

## 7. Ranked shortlist and commercial versus open

### Takeaway
No commercial product is verified to meet the brief. Ranked by closeness to constraints and by chance of surviving a head-to-head test, with explicit risk. The best commercial quality known (Epic/Meshcapade) is offline, so it can only serve as a reference.

### Ranked shortlist (top 3 for our constraints)
1. **DeepMotion Animate 3D Real-Time SDK** (contact sales). Why: only commercial offering found that claims real-time plus single camera plus a multi-person tracker (Animate 3D tracks up to 8 people, but that figure is for the offline product). Risks: no 2026 activity, no latency, Unreal path or live multi-person proof, feet unknown. Test first by asking for an evaluation build.
2. **Dollars MONO, one instance per guest** (about $99 lifetime, trial available). Why: cheapest, live, webcam only, single skeleton output with Unreal/Unity claims. Risks: one skeleton per instance so we would crop the webcam image into five regions; unproven feet quality and Unreal route; commercial-venue terms unknown.
3. **Nuitrack AI (or LIPSense 3D Body Pose SDK as the alternative)** ($49.99 to $199 per sensor per year; LIPS free dev trial). Why: mature real-time SDKs with Unreal plugin (Nuitrack) and up to 43 people (LIPSense). Risk: both are built around depth sensors; RGB-only operation is unconfirmed and could eliminate them immediately. Check this before spending time.

Not shortlisted but useful: Epic MetaHuman Animator Markerless Mocap (free, local, SMPL-based, improving in 5.9) as the offline quality yardstick for scoring the live candidates; Move Gen 2 s2 as a second offline yardstick if Enterprise access is obtainable.

### Do commercial products beat the best open models for our case?
No evidence that any does. The commercial products that are actually live from a single camera are single-person tools; the multi-person single-camera products are offline; and the highest quality commercial work (Epic/Meshcapade, Move s2) is also offline. The open models are covered by other researchers, so I do not compare accuracy numbers; my statement is that commercial products offer integration convenience (Unreal plugins, support, licences), not demonstrated quality or capability advantage, for a live 4 to 5 person feet-accurate scene. Revisit if Epic announces a real-time version of the markerless plugin or if DeepMotion returns evidence on its Real-Time SDK.

### Inferences
- Rankings are provisional: all three rest on vendor claims and one aggregator page and have not been confirmed.

### Gaps
- No vendor was contacted (rules), so every "contact sales" feature (people count, latency, licence terms) is unanswered.
- Foot contact quality (heel and toe direction) is not documented for any live commercial product.
