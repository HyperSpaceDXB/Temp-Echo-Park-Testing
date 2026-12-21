# Echo Park v2: questions and decisions

Every question Claude asks and every answer Hammad gives, dated. Nothing is assumed: if it is not answered here, it is still open.

Labels: [H] Hammad said it. [S] read in a named source. [?] not verified yet.

## Decided so far

| # | Decision | Source |
|---|---|---|
| D1 | Research first, then the 3 best solutions documented, then all 3 implemented. | [H: 18 Dec] |
| D2 | Original brief: only free libraries, open source software, or our own Python or C++ code. Widened the same day by D6. | [H: 18 Dec] |
| D3 | Webcam input. Target at least 4 to 5 people. | [H: 18 Dec] |
| D4 | Claude plans and directs. Codex and Claude agents execute, in parallel, with model and effort set per task. | [H: 18 Dec] |
| D5 | Everything is written to disk so work can pause and resume. | [H: 18 Dec] |
| D6 | No limit on licences. Paying is possible for the right one. The only test is the best possible result. The R&D compares methods, and for whichever gives the best results the company will do what is needed. | [H: 18 Dec, round 1] |
| D7 | Single webcam only for now. Blocked views between people are handled with pose prediction and interpolation. | [H: 18 Dec, round 1] |
| D8 | Design and tune for the park PC, installed on site, dedicated to Echo Park. Development happens on the laptop (RTX 5060, 8 GB). On 18 Dec the GPU was given as an RTX 5090. Corrected to an RTX 4090 on 21 Dec, see D29. | [H: 18 Dec, round 1] |
| D9 | Live tracking only. What the guest sees live is what gets recorded. No second, slower pass. | [H: 18 Dec, round 1] |
| D10 | The dancers must copy limbs, torso, head and feet. Fingers and facial expression are not required for this milestone. | [H: 18 Dec, round 1] |
| D11 | Pose only: a dancer stays on its mark and copies the body pose. It does not travel across the stage. | [H: 18 Dec, round 1] |
| D12 | The room is a closed green room with studio lights that can be tuned as much as needed, a projector and a camera. | [H: 18 Dec, round 1] |
| D13 | The guest's own video stays: the keyed guest appears in the 3D venue next to the dancers. Unreal and the tracker therefore share the one camera. | [H: 18 Dec, round 2] |
| D14 | One dancer per guest. 5 guests, 5 dancers, each copying a different guest. Crews per guest and "one lead, all follow" were not picked. | [H: 18 Dec, round 2] |
| D15 | On its mark a dancer still does everything the guest does on the spot: crouch and bend, jump, turn around, step in place. It only does not travel across the stage. | [H: 18 Dec, round 2] |
| D16 | Dancers for the first milestone are the Unreal mannequins (Manny and Quinn). | [H: 18 Dec, round 2] |
| D17 | All R&D and development happens on this laptop only (RTX 5060, 8 GB). When the R&D is complete, the park PC is tested by remote build deployment. | [H: 18 Dec, round 2] |
| D18 | Work that must run on the laptop is executed through a runner script: Hammad starts it once, Claude drops task files with a model and effort level per task, the runner launches local Codex agents and writes logs and results to disk. | [H: 18 Dec, round 3] |
| D19 | Local agents have full access on this laptop. No sandbox. | [H: 18 Dec, round 3] |
| D20 | Try to connect the running Unreal Editor to this chat through Epic's local MCP proxy in the Claude desktop app. If it fails, local agents only. | [H: 18 Dec, round 3] |
| D21 | Local git repository now, in `D:\UE\EchoParkv2`, with Unreal ignore rules and LFS for binary assets. No remote yet. | [H: 18 Dec, round 3] |
| D22 | First milestone: the dancers copy the guests live, plus the guest's keyed green-screen video inside the scene, with the camera shared between Unreal and the tracker. Countdown, timed take and video file come later. | [H: 18 Dec, round 3] |
| D23 | "Production ready" for the first milestone means a packaged Windows build that runs without the editor. Unattended running, operator tools and a fresh-PC setup were not picked as musts. | [H: 18 Dec, round 3] |
| D24 | If the PC cannot hold top quality for 5 people: adaptive. Top quality when few guests are in view, a lighter model as more join. | [H: 18 Dec, round 3] |
| D25 | During the R&D the laptop uses its own webcam for now. | [H: 18 Dec, round 3] |
| D26 | The three solutions are accepted: A, the mesh recovery ladder (FAB and InstantHMR). B, the NVIDIA Maxine body pose SDK. C, RTMW3D keypoints plus our own IK. | [H: 21 Dec] |
| D27 | The short throwaway bake-off is approved and runs first. | [H: 21 Dec] |
| D28 | Park camera: Mokose 3G / HD-SDI camera. The product page Hammad linked gives the model as SHD60. | [H: 21 Dec] [S: mokose.com] |
| D29 | Park PC graphics card: GeForce RTX 4090. Hammad gave this as the confirmed detail, so it replaces the RTX 5090 in D8. | [H: 21 Dec] |
| D30 | The SDI signal is captured by a Blackmagic DeckLink in the park PC. The exact card model is not known yet. | [H: 21 Dec, 11:38] |
| D31 | The park PC runs Windows 11. | [H: 21 Dec, 11:38] |
| D32 | Hammad set his NGC key in the runner's session at 11:37 and is getting Hugging Face access for the SAM 3D Body reference. "Meanwhile you continue." | [H: 21 Dec, 11:38] |
| D33 | Dollars MONO joins the bake-off. Hammad installed the trial, registered, and has it running on the laptop. | [H: 21 Dec, 11:50] |
| D34 | Hammad set his Hugging Face token in the runner's session (access to the SAM 3D Body checkpoint approved) and restarted the runner at 12:06. | [H: 21 Dec, 12:02] |
| D35 | Hammad accepts NVIDIA's Software License Agreement so that the Maxine SDK can be run on this laptop for the bake-off. Asked and answered "Yes". This covers testing only, not use in the venue. | [H: 21 Dec, 12:06] |
| D36 | Licences are out of scope for now. "Don't worry about the licenses, we'll sort it out at a later step. Keep your focus on the quality of the tracking and our requirements only." Candidates are judged on tracking quality and the requirements, and reports leave licences out. The licence facts already found stay on file. | [H: 21 Dec, 14:03] |
| D37 | The Echo Park PC can stay on tonight (21 Dec) for our tests, from 22:00 onwards. Access is remote desktop from this laptop. No people will be in the green room, so PC only. | [H: 21 Dec, 14:05 and 14:10] |
| D38 | Allowed on the Echo Park PC tonight: copy a test folder onto a data drive, close the Echo Park app during the tests, install small tools (Codex CLI), and use its internet access. Corrected at 14:15: the park PC already has OBS installed, so Dollars MONO is tested there too ("you can continue with mono there"). | [H: 21 Dec, 14:10 and 14:15] |
| D39 | Jobs and results travel between the laptop and the Echo Park PC through a small private GitHub repo. Hammad signs in to GitHub once on the park PC. He will be at the laptop at 22:00 for about 20 minutes of setup and again at the end to restart the Echo Park app. | [H: 21 Dec, 14:15] |
| D40 | The link repo is `https://github.com/HyperSpaceDXB/Temp-Echo-Park-Testing` (private, created by Hammad). | [H: 21 Dec, 14:24] |

## Claude's working calls (Hammad can overrule any of them)

| # | Call | Why |
|---|---|---|
| C1 | State, research, designs and plans live in `D:\UE\EchoParkv2\docs\`. | It is the folder attached for this build, and local agents work from the project root. To be confirmed in round 2. |
| C2 | Nothing is built until Hammad has approved a written design. Research and reading are fine before that. | Building three solutions is expensive to redo. |
| C3 | Reading of D6: anything free to obtain (open source, research-only models, free SDKs, free trials) is used freely in the R&D. Anything that costs money is researched and proposed with its price, and is bought only by Hammad. Every candidate's licence and cost are still recorded, so the company knows what "doing the needful" would mean. | Claude does not spend money. |

## The guest journey today [H: 18 Dec, round 1]

In Hammad's words: "A guest selects a song, picks a venue and dancers, or can shuffle them all. Then they go into a room, tap their band on the wall and the experience begins with their choices. They stand in a marked box in the green room with the pre-adjusted lighting and they see a screen in front of them which shows them the 3d environment with their selected venue (with many dynamic things happening inside the level) and 3 2 1 shows up then their recording starts. After like 30s of recording the experience stop and renders their video and sends it to the backend system which delivers it to the user".

There is no Echo Park 2.0 concept document. [H]

## Round 1: scope and limits (asked and answered 18 Dec 2026)

| # | Question | Answer, in Hammad's words |
|---|---|---|
| 1 | Which kinds of "free" software may the three solutions use? | "No limitation on licenses. For the right one we can pay as well. All we need is the best possible result. This RnD will test that, and whichever method we feel has the best results, we'll do the needful" |
| 2 | May one of the three solutions use more than one webcam? | "Single webcam only for now. We can use pose prediction and interpolation to compute when people block each other" |
| 3 | Which machine to design and tune for? | "a stronger park PC. it has rtx 5090 and is installed in the park on site dedicated only for echo park" |
| 4 | Live tracking only, or may a take be re-tracked afterwards? | "Live only" |
| 5 | How much of the body must the dancers copy? | "Limbs, torso, head" and "Feet" |
| 6 | What should a dancer do when the guest moves, jumps or turns? | "Pose only" |
| 7 | Which webcam, and what is the booth like? | "We have a green room with studio lights setup so we can tweak the lighting as much as necessary to reach the ideal scenario. This is a closed room with a project and a camera. I'll share the camera specs shortly" |
| 8 | Is this the Echo Park 2.0 concept, and what is the guest journey? | "No concept doc." Then the journey quoted above. |

## Round 2: the experience (asked and answered 18 Dec 2026)

| # | Question | Answer, in Hammad's words |
|---|---|---|
| 1 | Beyond "dancers copy the guests live", which parts of the full flow belong in the first milestone? (countdown and take / video file / song, venue, dancer choice / band tap and delivery) | Left blank. The question said to leave it blank if the milestone is tracking and dancers only, but a blank is not treated as an answer. To be confirmed. |
| 2 | Does the guest's own video still appear in the venue? | "Guest video stays" |
| 3 | Which set-ups with several guests? | "One dancer per guest" |
| 4 | What should a dancer still do on its mark? | "Crouch and bend", "Jump", "Turn around", "Step in place" |
| 5 | Which characters for the first milestone? | "Unreal mannequins" |
| 6 | What is today's Echo Park built with, and can Claude read it? | "Unreal. I don't have access to the project yet. I'll provide that to you later." |
| 7 | What else is in the park PC, and how do we test on it? | "Development RnD is supposed to happen on this laptop only. When the RnD is complete, we can test by remote build deployment. For the pc specs I'll let you know when I receive them" |
| 8 | Is there a date for a first demo or a decision? | Left blank. No date is assumed. |

## Open after round 2

- Camera specs. Hammad will share them. [H]
- Park PC specs beyond the RTX 5090. Hammad will share them when he has them. [H]
- Today's Echo Park Unreal project. Hammad will provide access later. [H]
- First milestone scope: answered in round 3 (D22).
- A demo or decision date. Not answered. [?]
- How do 4 to 5 guests fit a flow that has one marked box today? [?]

## Round 3: working method (asked and answered 18 Dec 2026)

| # | Question | Answer, in Hammad's words |
|---|---|---|
| 1 | How should work that must run on the laptop get executed? | "Runner script (Recommended)" |
| 2 | How much may local agents do without asking each time? | "Full access on this laptop" |
| 3 | Should Claude also try to connect the running editor to this chat? | "Yes, try it" |
| 4 | Version control? | "Local git now" |
| 5 | What is in the first milestone? | "Dancers plus keyed guest" |
| 6 | What must "production ready" include? | "Packaged Windows build" |
| 7 | Most accurate for 2 to 3 people, or slightly less accurate for 5? | "Adaptive" |
| 8 | Which camera during the R&D? | "Laptop webcam for now" |

## What the camera page says [S: mokose.com product page, read 21 Dec]

- Model SHD60. 1/2.8 inch CMOS sensor, 1920 x 1080.
- Outputs: 3G / HD-SDI and analogue CVBS. No USB and no HDMI.
- Modes: 1080p at 60, 50, 30 and 25. 1080i at 60 and 50. 720p at 60, 50, 30 and 25.
- Lens options on the page: 3.2 mm fixed (77 degrees), 2.8 to 12 mm varifocal (42 to 110 degrees), and longer zooms. Which one the park has is not known. [?]
- Automatic backlight compensation and automatic white balance.
- Not stated on the page: rolling or global shutter, any manual shutter or gain control, lens mount, latency figures, and what is needed to connect it to a PC.

## Outcome of D20 (editor connected to this chat) [S: job 0001, 21 Dec]

Epic's MCP proxy is not in this engine build: its folder holds only third-party notices, no program and no README. So the route planned for D20 does not exist. Local Codex agents reach the editor's MCP server directly at `http://127.0.0.1:8000/mcp`, which job 0001 proved. As D20 said: local agents only.

## Still open

- The DeckLink model, which input is used, and the signal mode it locks to (for example 1080p60 or 1080p59.94). The card is confirmed (D30), the details are not. The model matters because only one program can open a DeckLink input at a time.
- **Which lens is on the camera, and does its menu allow a fixed shutter speed?** Asked 21 Dec.
- Park PC CPU and RAM. Hammad will confirm them, and the camera questions, after the park closes on 21 Dec. [H: 21 Dec]
- Today's Echo Park Unreal project. Hammad will provide access later. [H]
- A Hugging Face token with access to `facebook/sam-3d-body-dinov3` (Hammad accepts Meta's licence on the model page himself). Optional. It unlocks the offline quality reference (job 0007) and the FAB-H variant. Asked 21 Dec.
- Whether Hammad can lock shutter, gain and white balance in the camera menu, and how far the camera sits from the guests' box. Asked 21 Dec.
- Who is writing `docs/research/2026-12-21/`? Three notes appeared there on 21 Dec from a thread that is not this chat. One says Hammad confirmed a Blackmagic DeckLink. Not confirmed in this chat yet. [?]
- NVIDIA licence for a paying venue. A note from the other thread says the free route may not cover commercial multi-user installations and quotes USD 4,500 per GPU per year for AI Enterprise. Not checked by this chat. To settle with NVIDIA in writing if solution B wins. [?]
- A demo or decision date. Not answered. [?]
- How 4 to 5 guests fit a flow that has one marked box today. [?]
- Read-only access for this chat to the engine folder. The prompt timed out on 18 Dec. Not blocking: local agents can read the engine.
