# Job 0001: preflight inventory of the laptop, and git setup

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. This job collects facts about the machine and the tools on it, and puts the project under git. It changes nothing else. Read `AGENTS.md` and `docs/STATE.md` first.

## Rules for this job

- Read-only, except for the files this brief tells you to write and the git setup in part G.
- Do not install, update or uninstall anything. Do not change any setting. Do not start, stop or restart the Unreal Editor.
- Do not print or store secrets. Skip environment variables whose names contain KEY, TOKEN, SECRET or PASSWORD. Never copy the launcher login code from `Saved/Logs`.
- If a command is missing or fails, record that as a finding and move on. A missing tool is a useful answer.
- Write findings into `docs/method/PC_PREFLIGHT.md` as you go, so partial results survive.

## A. Tool versions

Record the version and the path, or "not found", for each: codex, git, git lfs, python (also `py -0p`), uv, pip, node, npm, claude, dotnet, cmake, ninja, ffmpeg, and WSL (`wsl --status` and `wsl -l -v`). Also record the PowerShell version, the Windows version and build, and the free and total disk space on C: and D:.

## B. GPU and drivers

Record the full `nvidia-smi` output: GPU name, driver version, total and used memory, and which processes hold GPU memory right now. Is a CUDA toolkit installed (`nvcc --version`, the `CUDA_PATH` variable)? Is TensorRT installed anywhere obvious?

## C. Cameras

List the camera devices (`Get-PnpDevice -Class Camera -PresentOnly`, and the same for `-Class Image`). If ffmpeg is present, list the DirectShow devices, and for each camera list its supported modes (`ffmpeg -f dshow -list_options true -i video="<name>"`). Do not record any video.

## D. Unreal Engine

- Engine root: expected at `C:\Users\Hammad\Epic Games\UE_5.9`. Confirm it, and record the engine version from `Engine\Build\Build.version`.
- Confirm these exist: `Engine\Build\BatchFiles\Build.bat`, `Engine\Build\BatchFiles\RunUAT.bat`, `Engine\Binaries\Win64\UnrealEditor-Cmd.exe`.
- Is the Unreal Editor running now? Give the process name and which project it has open.
- List the engine plugin folders whose names contain any of these words: LiveLink, NNE, Composite, Composure, MetaHuman, IKRig, ControlRig, OpenCV, TextureShare, Spout, NDI, Media, Mocap, Markerless, ModelContextProtocol, Toolset. Give names and paths only, one per line.
- Visual Studio: which versions and workloads are installed (use `vswhere` if it is present).

## E. The editor's MCP server and its proxy

- List the files in `Engine\Plugins\Experimental\ModelContextProtocol\Extras\Proxy`. Copy the full text of its README into the report. Run the proxy executable with `--help` and record the output. Do not install the proxy and do not change any config file.
- Using your `unreal-mcp` tools (set up in `.codex/config.toml`): call `list_toolsets` and record every toolset name with its one-line description. Then describe the toolsets that deal with any of these, and record each tool name with one line on what it does: animation blueprints, IK rigs or retargeting, Live Link, live coding or compiling, automation tests, scene capture or screenshots, shell or file system access, Python or script execution. Read-only calls only: do not create or change anything in the editor. If the tools are not available, record the exact error.

## F. Codex itself

- Record `codex --version`, and the sandbox mode and approval policy this job is running with.
- For each of these model names, run `codex exec --skip-git-repo-check -s read-only -m <name> "Reply with the single word ok"` with a limit of 120 seconds, and record whether it answered or what the error said: `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna`. Also record which model this job itself is running on, if you can tell.
- Record which reasoning effort values `codex exec --help` or the local documentation mentions.

## G. Git setup

The project is not a git repository yet. Hammad asked for a local repository with no remote.

1. If `D:\UE\EchoParkv2\.git` already exists, skip to step 5 and report its state.
2. Run `git init -b main` in `D:\UE\EchoParkv2`. A `.gitignore` is already there. Do not change it.
3. If `git lfs version` works, run `git lfs install --local` and create `.gitattributes` with exactly these lines:

   ```
   *.uasset filter=lfs diff=lfs merge=lfs -text
   *.umap filter=lfs diff=lfs merge=lfs -text
   *.fbx filter=lfs diff=lfs merge=lfs -text
   *.wav filter=lfs diff=lfs merge=lfs -text
   *.mp4 filter=lfs diff=lfs merge=lfs -text
   ```

   If git lfs is not installed, do not create `.gitattributes`, and say so in the report.
4. Stage and commit only these paths: `.gitignore`, `.gitattributes` (if you created it), `AGENTS.md`, `EchoParkv2.uproject`, `Config`, `Source`, `.codex/config.toml`, `docs`, `tools`, `agent_jobs/briefs`. Use the commit message `Initial commit: blank UE 5.9 project, docs, agent runner`. If git has no user name or email configured, set them for this repository only to `Echo Park agents` and `echopark-agents@localhost`, and say so in the report.
5. Record the output of `git status --short` (first 30 lines) and `git log --oneline -3`.

## H. Report

Write everything to `docs/method/PC_PREFLIGHT.md`: one section per part above, facts first, then a short list titled "Surprises and problems". Append a dated entry to `docs/BUILD_LOG.md`. Commit both files.

Your final message: the ten most important facts, then every problem you hit.
