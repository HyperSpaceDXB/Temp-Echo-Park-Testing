# Echo Park v2 laptop preflight | Job 0001

2026-12-21 10:00 +04:00 | D:\UE\EchoParkv2

## A. Tool versions

~~~text
codex | C:\Users\Hammad\AppData\Local\Programs\OpenAI\Codex\bin\codex.exe
codex-cli 0.177.4
git | C:\Program Files\Git\cmd\git.exe
git version 2.56.1.windows.1
git-lfs | C:\Program Files\Git\cmd\git-lfs.exe
git-lfs/3.8.1 (GitHub; windows amd64; go 1.27.3; git a662a6db)
python | C:\Users\Hammad\AppData\Local\Microsoft\WindowsApps\python.exe
Python was not found; run without arguments to install from the Microsoft Store, or disable this shortcut from Settings > Apps > Advanced app settings > App execution aliases.
py not found
uv | C:\Users\Hammad\.local\bin\uv.exe
uv 0.13.9 (6b2d39dcc 2026-11-17 x86_64-pc-windows-msvc)
pip not found
node | C:\Program Files\nodejs\node.exe
v26.13.1
npm | C:\Program Files\nodejs\npm.ps1
11.20.0
claude | C:\Users\Hammad\.local\bin\claude.exe
2.1.333 (Claude Code)
dotnet | C:\Program Files\dotnet\dotnet.exe
9.0.321
cmake not found
ninja not found
ffmpeg not found
wsl | C:\Windows\system32\wsl.exe
wsl --version
WSL version: 3.0.5.0
Kernel version: 6.18.58.1-1
WSLg version: 1.0.79
MSRDC version: 1.2.7391
Direct3D version: 1.611.1-81528511
DXCore version: 10.0.26100.1-240331-1435.ge-release
Windows version: 10.0.26200.9974
exit 0
wsl --status
Default Distribution: docker-desktop
Default Version: 2
WSL1 is not supported with your current machine configuration.
Please enable the "Windows Subsystem for Linux" optional component to use WSL1.
exit 0
wsl -l -v
  NAME              STATE           VERSION
* docker-desktop    Running         2
exit 0
PowerShell 5.1.26100.9818 C:\Windows\System32\WindowsPowerShell\v1.0
Microsoft Windows 11 Home 25H2 build 26200.9974
C: free 618.87 GiB / total 924.22 GiB
D: free 1,806.59 GiB / total 1,863.00 GiB
~~~
py -0p failed. The term 'py' is not recognized as the name of a cmdlet, function, script file, or operable program. Check the spelling of the name, or if a path was included, verify that the path is correct and try again.

## B. GPU and drivers

NVIDIA GeForce RTX 5060 Laptop GPU. WDDM reports N/A for individual process memory. CUDA 13.1 is the driver capability. No standalone toolkit or TensorRT found in the locations checked.

nvidia-smi
~~~text
Mon Dec 21 10:00:50 2026
+-----------------------------------------------------------------------------------------+
| NVIDIA-SMI 591.91                 Driver Version: 591.91         CUDA Version: 13.1     |
+-----------------------------------------+------------------------+----------------------+
| GPU  Name                  Driver-Model | Bus-Id          Disp.A | Volatile Uncorr. ECC |
| Fan  Temp   Perf          Pwr:Usage/Cap |           Memory-Usage | GPU-Util  Compute M. |
|                                         |                        |               MIG M. |
|=========================================+========================+======================|
|   0  NVIDIA GeForce RTX 5060 ...  WDDM  |   00000000:01:00.0 Off |                  N/A |
| N/A   46C    P8              6W /   80W |    2756MiB /   8151MiB |      6%      Default |
|                                         |                        |                  N/A |
+-----------------------------------------+------------------------+----------------------+

+-----------------------------------------------------------------------------------------+
| Processes:                                                                              |
|  GPU   GI   CI              PID   Type   Process name                        GPU Memory |
|        ID   ID                                                               Usage      |
|=========================================================================================|
|    0   N/A  N/A           49312    C+G   ...s\Win64\LiveCodingConsole.exe      N/A      |
|    0   N/A  N/A           57196    C+G   ...aries\Win64\EpicWebHelper.exe      N/A      |
|    0   N/A  N/A           61232    C+G   ...naries\Win64\UnrealEditor.exe      N/A      |
+-----------------------------------------------------------------------------------------+
~~~
CUDA_PATH = unset. TensorRT and CUDA checks at drive roots, Program Files, NVIDIA folders, home, Downloads, local Programs and on PATH for trtexec and nvinfer DLLs. Matches = 0.
nvcc --version failed. The term 'nvcc' is not recognized as the name of a cmdlet, function, script file, or operable program. Check the spelling of the name, or if a path was included, verify that the path is correct and try again.

## C. Cameras

Get-PnpDevice -Class Camera -PresentOnly
~~~text


Status       : OK
Class        : Camera
FriendlyName : ASUS IR camera
InstanceId   : USB\VID_3277&PID_0096&MI_02\6&EAD33BB&0&0002

Status       : OK
Class        : Camera
FriendlyName : ASUS FHD webcam
InstanceId   : USB\VID_3277&PID_0096&MI_00\6&EAD33BB&0&0000
~~~

Get-PnpDevice -Class Image -PresentOnly
No matching Win32_PnPEntity objects found by CIM query for instances of the ROOT\cimv2\Win32_PnPEntity class on the  CIM server: SELECT * FROM Win32_PnPEntity  WHERE ((PNPClass = 'Image')) AND ((Present = TRUE)). Verify query parameters and retry.
ffmpeg not found on PATH. DirectShow device and mode enumeration skipped. No video recorded.

## D. Unreal Engine

~~~text
C:\Users\Hammad\Epic Games\UE_5.9
Build\Build.version = True
Build\BatchFiles\Build.bat = True
Build\BatchFiles\RunUAT.bat = True
Binaries\Win64\UnrealEditor-Cmd.exe = True
{
	"MajorVersion": 5,
	"MinorVersion": 9,
	"PatchVersion": 0,
	"Changelist": 61469031,
	"CompatibleChangelist": 0,
	"IsLicenseeVersion": 0,
	"IsPromotedBuild": 1,
	"BranchName": "++UE5+Release-5.9"
}
UnrealEditor PID 61232 | EchoParkv2 - Unreal Editor
C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe
Visual Studio Community 2022
17.14.38010.16
C:\Program Files\Microsoft Visual Studio\2022\Community
Installed workloads from Visual Studio Installer state.json, instance 11b5e366
Microsoft.VisualStudio.Workload.CoreEditor
Microsoft.VisualStudio.Workload.NetCrossPlat
Microsoft.VisualStudio.Workload.ManagedDesktop
Microsoft.VisualStudio.Workload.NativeDesktop
Microsoft.VisualStudio.Workload.NativeGame
~~~

### Matching plugin roots (148)

Case-insensitive substring match on each folder containing a .uplugin descriptor.
~~~text
HTNPlanner | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\AI\HTNPlanner
ControlRig | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\ControlRig
ControlRigModules | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\ControlRigModules
ControlRigSpline | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\ControlRigSpline
IKRig | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\IKRig
LiveLink | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\LiveLink
LiveLinkCurveDebugUI | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\LiveLinkCurveDebugUI
LiveLinkDevice | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\LiveLinkDevice
LiveLinkExampleDevice | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\LiveLinkExampleDevice
LiveLinkGenericRecordingDevice | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\LiveLinkGenericRecordingDevice
LiveLinkHub | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\LiveLinkHub
LiveLinkUnrealDevice | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Animation\LiveLinkUnrealDevice
Composite | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Compositing\Composite
CompositeCore | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Compositing\CompositeCore
Composure | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Compositing\Composure
ComposureShared | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Compositing\ComposureShared
HoldoutComposite | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Compositing\HoldoutComposite
OpenCVLensDistortion | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Compositing\OpenCVLensDistortion
MeshLODToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Editor\MeshLODToolset
ModularTestRunnerEditor | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Editor\ModularTestRunnerEditor
BackChannel | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\BackChannel
ControlRigDynamics | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\ControlRigDynamics
ControlRigPhysics | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\ControlRigPhysics
DynamicMaterialMediaStreamBridge | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\DynamicMaterialMediaStreamBridge
HairModelingToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\HairModelingToolset
LiveLinkControlRig | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\LiveLinkControlRig
LiveLinkFaceImporter | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\LiveLinkFaceImporter
LiveLinkOpenVR | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\LiveLinkOpenVR
MediaStream | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\MediaStream
MeshModelingToolsetExp | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\MeshModelingToolsetExp
MetaHumanCalibrationDiagnostics | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\MetaHuman\MetaHumanCalibrationDiagnostics
MetaHumanCharacterUAF | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\MetaHuman\MetaHumanCharacterUAF
MetaHumanRuntime | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\MetaHuman\MetaHumanRuntime
ModelContextProtocol | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\ModelContextProtocol
MovieSceneMixedControlRig | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\MovieSceneMixedControlRig
NNEModelTests | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\NNE\NNEModelTests
NNERuntimeLiteRT | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\NNE\NNERuntimeLiteRT
NNERuntimeBasicCpu | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\NNERuntimeBasicCpu
NNERuntimeCoreML | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\NNERuntimeCoreML
NNERuntimeIREE | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\NNERuntimeIREE
NNERuntimeRDG | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\NNERuntimeRDG
ToolsetRegistry | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\ToolsetRegistry
AgentPluginToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\AgentPluginToolset
AIModuleToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\AIModuleToolset
AllMetaHumanToolsets | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\AllMetaHumanToolsets
AllToolsets | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\AllToolsets
AnimationAssistantToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\AnimationAssistantToolset
AnimBlueprintToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\AnimBlueprintToolset
AutomationTestToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\AutomationTestToolset
BlueprintToolsets | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\BlueprintToolsets
CaptureManagerToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\CaptureManagerToolset
ChaosClothAssetToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\ChaosClothAssetToolset
CheatsToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\CheatsToolset
CommonUIToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\CommonUIToolset
ConfigSettingsToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\ConfigSettingsToolset
ConversationToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\ConversationToolset
DataRegistryToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\DataRegistryToolset
EditorToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\EditorToolset
FileSystemToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\FileSystemToolset
GameFeaturesToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\GameFeaturesToolset
GameplayTagsToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\GameplayTagsToolset
GASToolsets | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\GASToolsets
GeometryToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\GeometryToolset
InputToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\InputToolset
KnowledgeBaseToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\KnowledgeBaseToolset
LiveCodingToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\LiveCodingToolset
MCPClientToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\MCPClientToolset
MediaToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\MediaToolset
MetaHumanGenerator | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\MetaHumanGenerator
MetaSoundToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\MetaSoundToolset
MovieRenderPipelineToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\MovieRenderPipelineToolset
MVVMToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\MVVMToolset
NavMeshToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\NavMeshToolset
NiagaraToolsets | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\NiagaraToolsets
PCGToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\PCGToolset
PerfToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\PerfToolset
PhysicsToolsets | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\PhysicsToolsets
PluginToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\PluginToolset
RewindDebuggerToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\RewindDebuggerToolset
SceneCaptureToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\SceneCaptureToolset
SequencerAnimMixerToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\SequencerAnimMixerToolset
ShellToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\ShellToolset
SlateInspectorToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\SlateInspectorToolset
StateTreeToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\StateTreeToolset
TextureGraphToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\TextureGraphToolset
WidgetStaticAnalysisToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\WidgetStaticAnalysisToolset
WorldConditionsToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\Toolsets\WorldConditionsToolset
UAFControlRig | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\UAF\UAFControlRig
AjaMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\AjaMedia
AndroidMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\AndroidMedia
AppleProResMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\AppleProResMedia
AvfMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\AvfMedia
AvidDNxMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\AvidDNxMedia
BinkMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\BinkMedia
BlackmagicMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\BlackmagicMedia
HAPMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\HAPMedia
ImgMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\ImgMedia
MediaCompositing | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\MediaCompositing
MediaFrameworkUtilities | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\MediaFrameworkUtilities
MediaIOFramework | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\MediaIOFramework
MediaMovieStreamer | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\MediaMovieStreamer
MediaPlate | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\MediaPlate
MediaPlayerEditor | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\MediaPlayerEditor
MediaProfile | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\MediaProfile
MediaViewer | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\MediaViewer
MfMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\MfMedia
NDIMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\NDIMedia
RTSPMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\RTSPMedia
SharedMemoryMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\SharedMemoryMedia
TmvMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\TmvMedia
TmvMediaUtils | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\TmvMediaUtils
WebMMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\WebMMedia
WmfMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Media\WmfMedia
MetaHumanAnimationTools | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanAnimationTools
MetaHumanAnimator | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanAnimator
MetaHumanCalibrationProcessing | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanCalibrationProcessing
MetaHumanCharacter | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanCharacter
MetaHumanCoreML | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanCoreML
MetaHumanCoreTechLib | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanCoreTechLib
MetaHumanCrowd | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanCrowd
MetaHumanLiveLink | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanLiveLink
MetaHumanSDK | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanSDK
NNEDenoiser | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\NNE\NNEDenoiser
NNERuntimeORT | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\NNE\NNERuntimeORT
LiveLinkOvernDisplay | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Runtime\LiveLinkOvernDisplay
MeshModelingToolset | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Runtime\MeshModelingToolset
nDisplay | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Runtime\nDisplay
nDisplayModularFeatures | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Runtime\nDisplayModularFeatures
OpenCV | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Runtime\OpenCV
OpenXRMsftHandInteraction | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Runtime\OpenXRMsftHandInteraction
PropertyBindingUtils | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Runtime\PropertyBindingUtils
WorldConditions | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Runtime\WorldConditions
ModularTestRunnerUITests | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Tests\ModularTestRunnerUITests
CompositePlane | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\CompositePlane
LiveLinkCamera | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkCamera
LiveLinkFreeD | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkFreeD
LiveLinkInputDevice | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkInputDevice
LiveLinkKiProDevice | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkKiProDevice
LiveLinkLens | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkLens
LiveLinkMasterLockit | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkMasterLockit
LiveLinkOBSDevice | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkOBSDevice
LiveLinkOpenTrackIO | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkOpenTrackIO
LiveLinkPrestonMDR | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkPrestonMDR
LiveLinkSoundDevice | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkSoundDevice
LiveLinkVRPN | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkVRPN
LiveLinkXR | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\LiveLinkXR
RivermaxMedia | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\Rivermax\RivermaxMedia
TextureShare | C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\VirtualProduction\TextureShare
~~~

## E. Editor MCP and proxy

C:\Users\Hammad\Epic Games\UE_5.9\Engine\Plugins\Experimental\ModelContextProtocol\Extras\Proxy
~~~text
golang.org_x_oauth2_v0.35.0.tps
golang.org_x_sync_v0.20.0.tps
golang.org_x_sys_v0.41.0.tps
golang.org_x_time_v0.15.0.tps
jsonschema-go_v0.4.3.tps
MCP Go SDK_v1.8.0.tps
segmentio_asm_v1.1.3.tps
segmentio_encoding_v0.5.4.tps
yosida95_uritemplate_v3.0.2.tps
~~~

The folder contains only third-party notices. No README or executable exists there, so there is no text to copy or proxy --help to run. No matching MCP proxy executable was found elsewhere under Engine.

The host offered no unreal-mcp tools directly. Used the configured http://127.0.0.1:8000/mcp endpoint over JSON-RPC. An initial tools/list returned -32600 "Missing required Mcp-Session-Id header for 'tools/list'". Initializing a session resolved it. Only discovery and description calls were made.

### list_toolsets (120)

Descriptions from describe_toolsets, condensed to one line.
~~~text
EaseCurveTool.EaseCurveToolSubsystem | Scripting entry points of the Ease Curve Tool.
SequencerScripting.MovieSceneTimeWarpExtensions | Function library containing methods that relate to time-warp within Sequencer
SequencerScripting.MovieSceneDoubleVectorTrackExtensions | Function library containing methods that should be hoisted onto UMovieSceneDoubleVectorTrack for scripting.
SequencerScripting.MovieSceneFloatVectorTrackExtensions | Function library containing methods that should be hoisted onto UMovieSceneFloatVectorTrack for scripting.
SequencerScripting.MovieSceneBindingExtensions | Function library containing methods that should be hoisted onto FMovieSceneBindingProxies for scripting
SequencerScripting.MovieSceneSequenceExtensions | Reads and edits sequence tracks, bindings, root folders, frame rates and playback bounds.
SequencerScripting.MovieSceneSectionEasingExtensions | Function library containing easing methods that should be hoisted onto UMovieSceneSections for scripting
SequencerScripting.MovieSceneSectionExtensions | Reads and edits section channels, keys, ranges and evaluation settings.
SequencerScripting.MovieSceneBindingTagExtensions | Extension methods for reading and writing Sequencer binding tags.
SequencerScripting.MovieScenePropertyTrackExtensions | Function library containing methods that should be hoisted onto UMovieScenePropertyTrack for scripting
SequencerScripting.MovieSceneTrackExtensions | Creates, lists, and removes sections owned by movie scene tracks. Section operations reject invalid inputs and inaccessible assets; transactions are caller-owned.
SequencerScripting.MovieSceneFolderExtensions | Organizes movie scene folders, their display names, colors and sorting orders, and their child folders, tracks, and object bindings.
SequencerScripting.MovieSceneEventTrackExtensions | Function library containing methods that should be hoisted onto UMovieSceneEventTrack for scripting
SequencerScripting.MovieSceneConditionExtensions | Manages runtime evaluation conditions on movie scene sections, tracks, and track rows.
SequencerScriptingEditor.SequencerToolsFunctionLibrary | This is a set of helper functions to access various parts of the Sequencer API via Python.
SequencerAnimTools.SequencerAnimToolsEditorLibrary | Scripting for the Sequencer animation tools: motion trails, Time Posing and the Edit Pivot tool.
PCGEditor.PCGEditorSubsystem | Editor scripting operations for building, inspecting and executing PCG graphs
Engine.WorldPartitionBlueprintLibrary | World Partition of the editor world for scripts: actor descriptors, actor loading and pinning, world bounds.
UMGEditor.UMGDebuggerSubsystem | Debugs UMG at runtime.
UMGEditor.WidgetBlueprintEditorSubsystem | Creates and edits UMG Widget Blueprints: builds and rearranges the widget tree, manages named slots, UI components and widget animations, wraps and replaces widgets, and compiles.
UnrealEd.EditorActorSubsystem | Actors of the open level's editor world for scripts.
WidgetExecutor.WidgetExecutorSubsystem | Acts on live Slate widgets: pointer, keyboard, focus and window actions.
WidgetFinder.WidgetFinderSubsystem | Locates live Slate widgets with the Widget Finder query grammar, for agents, C++ and Python.
BlueprintToolsets.BlueprintToolset | Provides tools for working with Blueprints: graphs, functions, events, event dispatchers, nodes, pins, comment boxes, node notes, variables, and interfaces.
BlueprintToolsets.BlueprintDslToolset | Graph DSL tools for Blueprint assets, including Level Blueprints, whose path is "<MapPath>.<MapName>:PersistentLevel.<MapName>".
AnimBlueprintToolset.AnimBlueprintDslToolset | Graph DSL tools for Animation Blueprint assets: AnimGraphs, state machines, and transition rules.
FabToolset.FabToolset | Searches Fab, reads listing details, and installs assets and code plugins that the user has a license to or that are free.
Engine.ConsoleSubsystem | Drive engine console operations: read and write console variables (CVars), enumerate exec commands, dispatch exec commands.
Engine.LogSubsystem | Provides tools for reading the Unreal Engine output log and controlling log category verbosity.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem | Creates, edits, inspects and compiles Customizable Objects and their graphs, and creates and edits Macro Libraries.
SkeletalMeshEditor.SkeletalMeshEditorSubsystem | Subsystem for exposing skeletal mesh functionality to scripts.
SkeletalMeshModelingTools.SkeletalMeshConversionSubsystem | Python and MCP access to the content browser's Convert to Skeletal Mesh action.
DataflowEditor.DataflowScriptingSubsystem | Builds, edits and inspects Dataflow graphs (UDataflow), standalone or embedded in an asset (e.g. a cloth asset).
ToolsetRegistry.AgentSkillToolset | Provides tools for listing, reading, and creating/updating skills.
AIAssistantEditor.AIAssistantToolset | These functions help the AI assistant inspect its state as it relates to the larger Unreal Editor.
SourceControl.SourceControlHelpers | Editor source control common functionality. Functions tagged AICallable are also exposed over MCP as the toolset "SourceControl.SourceControlHelpers".
TemplateSequenceEditor.TemplateSequenceEditorSubsystem | Script access to template sequences and camera animation sequences, without needing them open in Sequencer.
SequenceValidator.SequenceValidatorSubsystem | Script access to the Sequence Validator rules, which check sequences for common authoring mistakes such as duplicate keys, sections a frame or two off notable times, sections on sub-frames, and missing assets or bindings.
LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Level Sequence Editor Blueprint Library
LevelSequenceEditor.LevelSequenceEditorSubsystem | ULevelSequenceEditorSubsystem Subsystem for level sequence editor related utilities to scripts
ControlRigEditor.ControlRigSequencerEditorLibrary | Helper functions to animate Control Rigs in level sequences from Python, Blueprints, and AI tools.
OptimusScripting.DeformerGraphScriptingSubsystem | Builds, edits, inspects and compiles Deformer Graph assets (UOptimusDeformer).
IKRigEditor.IKRigToolset | AI tools that edit and inspect IK Rig assets: the preview mesh, solvers, goals, bone settings, retarget chains and the retarget root.
IKRigEditor.IKRigSolverToolset | AI tools that read and change the settings of an IK Rig's solvers, by the solver's index in the solver stack (see the IK Rig toolset for adding, removing and listing solvers).
IKRigEditor.IKRetargeterToolset | AI tools that edit and inspect IK Retargeter assets: IK Rigs and preview meshes, the op stack, chain mapping, retarget poses, override sets and variables.
IKRigEditor.IKRetargetOpToolset | AI tools that read and change the settings of the ops in an IK Retargeter's op stack, by the op's name (see the IK Retargeter toolset for adding, removing and listing ops).
IKRigEditor.IKRetargetEvaluationToolset | AI tools that run IK Rigs and IK Retargeters without changing them (retarget a pose or frames of an animation, solve an IK Rig), run a batch retarget that creates retargeted copies of animations, set up IK Rigs and a retargeter for two meshes, and generate or check Python scripts that rebuild an IK Rig or IK Retargeter.
SlateDebugger.SlateDebuggerSubsystem | Debugs Slate at runtime.
AgentPluginToolset.AgentPluginToolset | Reads Claude and Codex plugins, skills, and agents from configured directories, plus CLAUDE.md and AGENTS.md from the current working directory.
AIModuleToolset.BehaviorTreeToolset | Inspect and edit BehaviorTree assets in the editor: create trees and blackboards, build, rearrange, and traverse the node graph, configure nodes, and manage blackboard keys.
AIModuleToolset.EnvironmentQueryToolset | Inspect and edit Environment Query (EQS) assets in the editor: create a query, add and arrange its options (each option runs one generator) and each option's tests, enable or disable tests, and read the generator and test instances that hold the settings.
AnimationAssistantToolset.SequencerDirectorToolset | Sequencer Director Blueprint toolset.
ChaosClothAssetToolset.ChaosClothAssetToolset | Provides tools for creating and assigning ChaosClothAsset clothing data to skeletal meshes.
AutomationTestToolset.AutomationTestToolset | Automation test discovery and execution toolset.
DataflowAgent.DataflowAgentToolset | Dataflow Agent Toolset - exposes Dataflow graph editing operations as AI agent tools.
DataRegistryToolset.DataRegistryTools | Provides tools for querying and inspecting Data Registries.
CheatsToolset.CheatsToolset | Provides tools for listing and running cheat commands on the local player, the same commands you would type into the console.
GameFeaturesToolset.GameFeaturesToolset | Provides tools for inspecting Game Feature Plugins, driving them through their lifecycle of load, activate, deactivate and unload, and editing their descriptor metadata.
ConfigSettingsToolset.ConfigSettingsToolset | Tools for listing, inspecting, and editing Config Settings sections
FileSystemToolset.FileSystemToolset | Reads and manages files and directories, edits text, and downloads HTTPS resources.
GASToolsets.GameplayAbilityToolset | Provides tools for creating Gameplay Ability Blueprints.
GASToolsets.GameplayCueToolset | Provides tools for inspecting, executing, and managing gameplay cues and their notify assets.
GASToolsets.AttributeSetToolset | Provides tools for discovering AttributeSet classes and their gameplay attributes.
GASToolsets.AbilitySystemInspectorToolset | Provides tools for inspecting the runtime state of an AbilitySystemComponent.
EditorToolset.ActorToolset | Provides tools for inspecting and modifying actors, including their transforms, labels, parent-child relationships, and components.
EditorToolset.AssetToolset | Generic, type-agnostic operations on project assets: finding and loading them; managing the asset and folder lifecycle; inspecting class, tags, metadata, and dependencies; and running content validation.
EditorToolset.CurveAtlasToolset | Creates and edits curve atlas assets and the linear color gradients they contain.
EditorToolset.CurveTableToolset | Creates, imports, and edits CurveTable assets whose rows are simple (non-rich) curves.
EditorToolset.DataAssetToolset | Creates and diffs DataAsset assets.
EditorToolset.DataTableToolset | Creates, imports, and edits DataTable assets.
EditorToolset.EditorAppToolset | Tools for querying and modifying Unreal Editor state: asset imaging, actor, asset, and asset-editor selection, scene outliner folder selection, viewport camera, content browser navigation, content browser collections, and Play-In-Editor session control.
EditorToolset.LevelToolset | Provides tools for working with the currently loaded level, including loading levels, placing, replacing, and removing actors, organizing and hiding actors in the outliner, looking up an OFPA actor's asset path, and managing the world's data layers.
EditorToolset.MaterialInstanceToolset | Creates and modifies MaterialInstanceConstant assets.
EditorToolset.MaterialToolset | Creates and edits Material and MaterialFunction assets: their expression graphs, parameter groups, and compiled output.
EditorToolset.ObjectToolset | Inspects and modifies the properties of Unreal Objects and Classes, including those defined by Blueprints, and discovers classes and subclasses.
EditorToolset.PrimitiveToolset | Provides tools for adding primitive geometry components to actors.
EditorToolset.SkeletalMeshToolset | Imports mesh files as SkeletalMesh assets, and inspects and modifies a SkeletalMesh's LODs, materials, bone hierarchy, physics asset, morph targets, and sockets.
EditorToolset.SoundWaveToolset | Imports audio files as SoundWave assets, and exports SoundWave assets to WAV files on disk.
EditorToolset.StaticMeshToolset | Imports mesh files as StaticMesh assets, and inspects and modifies StaticMesh LODs, materials, collision, Nanite, and per-quality-level Min LOD settings.
EditorToolset.StringTableToolset | Creates, imports, and edits StringTable assets.
EditorToolset.TextureToolset | Imports image files as Texture2D assets, reads texture dimensions and pixel data, and exports Texture2D assets to PNG files on disk.
EditorToolset.UndoHistoryToolset | Tools for inspecting the Unreal Editor's undo history (the same queue shown in the Undo History panel).
EditorToolset.UserDefinedEnumToolset | Creates and edits user-defined enum assets and the enumerators they contain.
EditorToolset.UserDefinedStructToolset | Creates and edits user-defined struct assets and the variables they contain.
GameplayTagsToolset.GameplayTagsToolset | Provides tools for reading and managing gameplay tags in INI tag source files via the project's GameplayTagsManager.
InputToolset.InputToolset | Presses, holds and releases keys or Enhanced Input actions for the player in a running game (PIE or standalone), e.g.
MediaToolset.MediaToolset | Reads images and samples video files. Paths resolve through FileSystemToolset, so native, Unreal virtual-content and plugin paths are all accepted.
LiveCodingToolset.LiveCodingToolset | Live Coding compile toolset.
MetaSoundToolset.MetaSoundDiscoveryToolset | What a MetaSound graph can be built from -- node classes, interfaces, data types and pages.
MetaSoundToolset.MetaSoundInspectionToolset | What is on a MetaSound builder right now. Read-only.
MetaSoundToolset.MetaSoundAuthoringToolset | Create MetaSound builders and edit their graphs.
MVVMToolset.MVVMToolset | Toolset for authoring ModelViewViewModel (MVVM) data on UMG Widget Blueprints.
NavMeshToolset.NavMeshToolset | Answers read-only questions about AI navigation meshes in a live session and the level editor: which navmeshes and agents exist, whether they are built, what shaped or carved them, and whether an agent can stand at or travel between points.
NiagaraToolsets.NiagaraToolset_Info | Niagara Toolset for general Niagara information and guidance.
NiagaraToolsets.NiagaraToolset_Component | Niagara Toolset for Niagara Component operations.
NiagaraToolsets.NiagaraToolset_Blueprint | Niagara Toolset for Niagara and Blueprint integration.
NiagaraToolsets.NiagaraToolset_System | Niagara Toolset for Niagara System operations.
NiagaraToolsets.NiagaraToolset_Assets | Niagara Toolset for asset-registry-backed discovery and metadata editing of UNiagaraScript assets.
PCGToolset.PCGToolset | Toolset for building and modifying PCG graphs
PCGToolset.PCGSpatialToolset | PCGSpatial Toolset
PerfToolset.CsvProfilerToolset | Reads CSV profiler captures (text .csv or compressed .csv.bin) named by a virtual content path, and reduces them to bounded summaries: stat and event names, per-stat aggregates over a frame range, a per-frame value window, and the event list.
PerfToolset.MemoryToolset | Memory use of the process this toolset runs in, as the platform reports it.
PerfToolset.StatsToolset | CPU performance telemetry from Unreal's stats system.
PerfToolset.GpuProfilerToolset | Per-pass GPU profiler. Captures the GPU work executed in a rendered frame as a nested tree of render passes, so callers can locate which pass or material is gating GPU cost.
PhysicsToolsets.PhysicsAssetToolset | Provides tools for creating and managing Physics Assets.
RewindDebuggerToolset.RewindDebuggerToolset | Rewind Debugger recording inspection toolset.
RewindDebuggerVLogToolset.RewindDebuggerVLogToolset | Rewind Debugger Visual Logger inspection toolset.
PluginToolset.PluginToolset | Tools for creating, editing, enabling, and querying Unreal plugins
SceneCaptureToolset.SceneCaptureToolset | Captures what a world or viewport shows, as video or still images: records the Game/PIE viewport or any editor viewport to an MP4, takes viewport screenshots, and renders offscreen diagnostic views of a world.
ShellToolset.ShellToolset | Runs executable files and noninteractive shell commands, then captures their output.
SlateInspectorToolset.SlateInspectorToolset | Slate UI automation toolset.
TextureGraphToolset.TextureGraphTools | Tools for creating, inspecting, and editing TextureGraph assets. TextureGraphs are procedural texture authoring graphs.
WorldConditionsToolset.WorldConditionTools | Inspect WorldCondition (FWorldConditionQueryDefinition, FWorldConditionBase) structs.
WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset | AI assistant static-analysis tools over UMG widgets: widget tree descriptions, property override tracing, and binding/event/delegate connection maps.
CommonUIToolset.CommonUIToolset | AI debugger for CommonUI activation & focus routing in the current PIE session.
state_tree_toolset.state_tree.StateTreeToolset | Inspect and edit StateTree (ST) assets via the existing engine K2 API.
editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools | Compares versions of a Blueprint and writes the changed graphs as HTML that looks like the Blueprint editor, using the same node matching as the editor's Diff window.
editor_toolset.toolsets.python_scripting.PythonScriptingTools | Executes arbitrary, unsandboxed Python in the editor with full access to the `unreal` module, and looks up that module's API.
conversation_toolset.toolsets.conversation.ConversationTools | Inspect Conversation Graph (UConversationDatabase) dialogue assets.
animation_toolset.toolsets.controlrig.ControlRigTools | Tools for creating and editing Control Rig assets, including hierarchy management, graph operations, and node/pin manipulation.
~~~

### Tools by capability

No dedicated Live Link toolset appeared in the catalog. Live Link plugins are present on disk. The following 23 groups include related compilers, viewport and widget screenshots, console and media utilities. Descriptions are excerpts from metadata. Missing descriptions are marked. No listed operation was executed.

#### UMGEditor.WidgetBlueprintEditorSubsystem

~~~text
UMGEditor.WidgetBlueprintEditorSubsystem.WrapWidgets | Wraps one or more widgets in a new panel widget of the specified class.
UMGEditor.WidgetBlueprintEditorSubsystem.ToggleWidgetAsVariable | Sets the bIsVariable flag.
UMGEditor.WidgetBlueprintEditorSubsystem.SetWidgetMaterialTrackBrushPropertyPath | Sets the brush property that a Widget Material track animates, and names the track after it.
UMGEditor.WidgetBlueprintEditorSubsystem.SetWidgetAnimationLength | Sets the playback range of a widget animation to start at 0 and last LengthSeconds.
UMGEditor.WidgetBlueprintEditorSubsystem.SetWidgetAnimationDisplayLabel | Sets the label the Animations tab shows for a widget animation. The animation's name does not change.
UMGEditor.WidgetBlueprintEditorSubsystem.SetTransformMask2D | Sets which channels of a 2D transform section are active, as the Active Channels menu of the animation editor does. Inactive channels keep their keys.
UMGEditor.WidgetBlueprintEditorSubsystem.SetPaletteCategory | Sets the category the widget blueprint is listed under in the designer Palette, and rebuilds open palettes.
UMGEditor.WidgetBlueprintEditorSubsystem.SetNamedSlotContent | Moves or adds content for a named slot.
UMGEditor.WidgetBlueprintEditorSubsystem.ReplaceWidgetWithTemplate | Replaces a widget instance in the blueprint's widget tree with a new instance created from a different template widget class.
UMGEditor.WidgetBlueprintEditorSubsystem.ReplaceWidgetWithNamedSlot | Replaces a host widget with the content of one of its named slots.
UMGEditor.WidgetBlueprintEditorSubsystem.ReplaceWidgetWithChild | Replaces a panel widget with its first child, removing the panel from the tree. The widget to replace must be a UPanelWidget with only one child.
UMGEditor.WidgetBlueprintEditorSubsystem.RenameWidgetAnimation | Renames a widget animation, its movie scene and its display label, and updates the graph nodes that use its variable. Not supported during PIE.
UMGEditor.WidgetBlueprintEditorSubsystem.RenameWidget | Renames a widget and updates the references to it.
UMGEditor.WidgetBlueprintEditorSubsystem.RemoveWidgetBinding | Removes a binding and its tracks from a widget animation.
UMGEditor.WidgetBlueprintEditorSubsystem.RemoveWidgetAnimation | Deletes a widget animation from a widget blueprint. An open editor that shows the animation shows no animation after. Not supported during PIE.
UMGEditor.WidgetBlueprintEditorSubsystem.RemoveWidget | Removes a widget and its children from the tree.
UMGEditor.WidgetBlueprintEditorSubsystem.RemoveUIComponent | Removes a UI component of the given class from the named widget.
UMGEditor.WidgetBlueprintEditorSubsystem.RemovePaletteFavorite | Removes a Palette entry from the Favorites category and saves the per-project user settings.
UMGEditor.WidgetBlueprintEditorSubsystem.MoveWidgetAnimation | Moves a widget animation to a new position in the blueprint's animation list (the order of the Animations tab). Not supported during PIE.
UMGEditor.WidgetBlueprintEditorSubsystem.MoveWidget | Moves a widget to a new parent panel at the specified position, within one widget blueprint.
UMGEditor.WidgetBlueprintEditorSubsystem.MoveUIComponent | Moves a UI component before or after another component on the same widget.
UMGEditor.WidgetBlueprintEditorSubsystem.ListWidgetClasses | Lists available widget classes, optionally filtered by name substring.
UMGEditor.WidgetBlueprintEditorSubsystem.ListWidgetBlueprints | Lists widget blueprints in a content folder.
UMGEditor.WidgetBlueprintEditorSubsystem.ListWidgetAnimations | Lists the animations of a widget blueprint in the order of the Animations tab.
UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgets | Returns blueprint info and all widgets in depth-first order.
UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgetMaterialTrackBrushPropertyPath | Returns the brush property path of a Widget Material track. Empty when the track has none.
UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgetClassInfo | Returns the Category, Description, and panel flag for a single widget class. Returns an empty entry if WidgetClass is null.
UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgetAnimationBindings | Lists the bindings of a widget animation.
UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgetAnimationBindingInfos | Lists the bindings of a widget animation with the widget each one animates and whether that widget still exists, so a binding left behind by a deleted or renamed widget can be found and passed to RemoveWidgetBinding.
UMGEditor.WidgetBlueprintEditorSubsystem.GetTransformMask2D | Returns which channels of a 2D transform section are active (translation X/Y, rotation, scale X/Y, shear X/Y).
UMGEditor.WidgetBlueprintEditorSubsystem.GetPaletteFavorites | Returns the Palette entry names in the Favorites category, as stored in the per-project user settings.
UMGEditor.WidgetBlueprintEditorSubsystem.GetPaletteCategory | Returns the category the widget blueprint is listed under in the designer Palette.
UMGEditor.WidgetBlueprintEditorSubsystem.GetNamedSlots | Returns available named slots and their content, if any (separate from tree hierarchy).
UMGEditor.WidgetBlueprintEditorSubsystem.GetContainerWidgetNavigationDoc | Returns navigation/focus documentation for a container widget class - both layout panels (UScrollBox, UVerticalBox, ...) and list views (UListView, UTileView, ...).
UMGEditor.WidgetBlueprintEditorSubsystem.GetBindWidgetRequirements | Returns the BindWidget and BindWidgetAnim properties the blueprint's parent and skeleton classes declare, with whether the blueprint satisfies each one (the Bind Widgets tab of the widget editor).
UMGEditor.WidgetBlueprintEditorSubsystem.FindWidgetAnimation | Finds an animation of a widget blueprint by name.
UMGEditor.WidgetBlueprintEditorSubsystem.ExportWidgetPreviewToPNG | Renders the designer preview and saves it as a PNG file (File > Export as PNG in the widget editor, without the save dialog).
UMGEditor.WidgetBlueprintEditorSubsystem.DuplicateWidgetAnimation | Duplicates a widget animation with its tracks and bindings, and adds the copy to the end of the blueprint's animation list.
UMGEditor.WidgetBlueprintEditorSubsystem.CreateWidgetBlueprint | Creates a new Widget Blueprint asset. Returns the blueprint or nullptr on failure.
UMGEditor.WidgetBlueprintEditorSubsystem.CreateWidgetAnimation | Creates a widget animation the way the Animations tab's "+ Animation" button does: an empty movie scene at the project's default widget animation frame rate, and a display label equal to the name.
UMGEditor.WidgetBlueprintEditorSubsystem.CreateAndAddWidget | Adds a widget to the tree at the specified position. When ParentWidget is null and no root exists, the new widget becomes the root of the tree.
UMGEditor.WidgetBlueprintEditorSubsystem.CompileWidgetBlueprint | Compiles a widget blueprint.
UMGEditor.WidgetBlueprintEditorSubsystem.CaptureWidgetThumbnail | Renders the designer preview at 256x256 and sets it as the blueprint's Content Browser thumbnail, in a texture saved with the asset, as one undoable step (Asset > Thumbnail > Capture and Set as Thumbnail in the widget editor).
UMGEditor.WidgetBlueprintEditorSubsystem.BindToEventProperty | Adds a Blueprint event handler graph node bound to a widget's multicast delegate event.
UMGEditor.WidgetBlueprintEditorSubsystem.AddWidgetToAnimation | Binds a widget, or a panel slot with content, to a widget animation. Compiles the blueprint first when it has no generated class.
UMGEditor.WidgetBlueprintEditorSubsystem.AddUIComponent | Adds a UI component of the given class to the named widget.
UMGEditor.WidgetBlueprintEditorSubsystem.AddPaletteFavorite | Adds a Palette entry to the Favorites category and saves the per-project user settings.
~~~

#### WidgetExecutor.WidgetExecutorSubsystem

~~~text
WidgetExecutor.WidgetExecutorSubsystem.Type | Type text into a widget, focusing it first, and optionally press Enter after.
WidgetExecutor.WidgetExecutorSubsystem.TouchStart | Debugging only: put a finger down on a widget, or a screen point when Ref is None, and leave it until TouchEnd.
WidgetExecutor.WidgetExecutorSubsystem.TouchMove | Move a finger TouchStart put down. Eg: {"request": {"screenPosition": {"x": 640, "y": 360}, "touchIndex": 0}}
WidgetExecutor.WidgetExecutorSubsystem.TouchEnd | Lift a finger TouchStart put down. Eg: {"request": {"touchIndex": 0}}
WidgetExecutor.WidgetExecutorSubsystem.SelectOption | Pick an option from a combo box, or any widget that shows a list of options when clicked: clicks it, waits over the next frames for the option with the requested text to appear, and clicks it.
WidgetExecutor.WidgetExecutorSubsystem.Scroll | Send mouse wheel notches over a widget.
WidgetExecutor.WidgetExecutorSubsystem.Screenshot | Capture a widget or window as an image, to verify the result of an action.
WidgetExecutor.WidgetExecutorSubsystem.ResizeWindow | Resize the window holding a widget, or maximize it to the primary work area.
WidgetExecutor.WidgetExecutorSubsystem.ReleaseHeldInput | Release everything MouseDown, TouchStart, KeyDown and AnalogInput still hold, a timed AnalogInput included.
WidgetExecutor.WidgetExecutorSubsystem.PressKey | Press and release a key (eg: "Escape", "Ctrl+A", "Gamepad_DPad_Down"), optionally held for DurationSeconds or with auto-repeats.
WidgetExecutor.WidgetExecutorSubsystem.MouseUp | Release a mouse button where the pointer is, ending a MouseDown.
WidgetExecutor.WidgetExecutorSubsystem.MouseMove | Move the pointer and the OS cursor to a point in a widget, or a screen point when Ref is None.
WidgetExecutor.WidgetExecutorSubsystem.MouseDown | Debugging only: press a mouse button on a widget, or at a screen point when Ref is None, and leave it held until MouseUp, to inspect pressed visuals, capture or drag detection.
WidgetExecutor.WidgetExecutorSubsystem.KeyUp | Release a key held by KeyDown. Refused, with nothing sent, when the key is not held. Eg: {"request": {"key": "LeftShift"}}
WidgetExecutor.WidgetExecutorSubsystem.KeyDown | Debugging only: press a key and leave it held until KeyUp, to inspect the state between the two halves (eg: focus moving on press).
WidgetExecutor.WidgetExecutorSubsystem.Hover | Move the pointer over a widget and leave it there, so tooltips and hover-opened menus can appear.
WidgetExecutor.WidgetExecutorSubsystem.HitTest | Check, without acting, whether pointer input would reach a widget at a point or across an N x N lattice, and what is in the way, eg: a covering widget, or a Hidden or Collapsed one.
WidgetExecutor.WidgetExecutorSubsystem.GetInputState | List the input that is active right now, without changing it: mouse buttons down and the widget holding the pointer, fingers down, keyboard and gamepad keys held, gamepad axes away from rest, the focused widget of each Slate user, and the calls still running.
WidgetExecutor.WidgetExecutorSubsystem.Focus | Give a widget focus for a Slate user, eg: before PressKey or gamepad navigation. Eg: {"request": {"ref": "q_12"}}
WidgetExecutor.WidgetExecutorSubsystem.Drag | Drag from one widget and drop on another, or drag a widget by itself by MoveBy pixels (EndRef None), eg: a splitter, slider or graph node.
WidgetExecutor.WidgetExecutorSubsystem.CloseWindow | Ask the window holding a widget to close, as its close button would. On the main window this asks the editor or the game to quit. Eg: {"request": {"ref": "q_12"}}
WidgetExecutor.WidgetExecutorSubsystem.Click | Click a widget with a mouse button, optionally double-click, with modifiers held or held down for DurationSeconds, at a normalized point inside it, or tap it with a finger (bTouch).
WidgetExecutor.WidgetExecutorSubsystem.AnalogInput | Push a gamepad axis (eg: "Gamepad_LeftX") to a value for DurationSeconds, then back to 0, for analog navigation or an analog cursor.
WidgetExecutor.WidgetExecutorSubsystem.ActivateWindow | Bring the window holding a widget (or the window itself) to front and give it focus, keeping the focus of a widget already focused inside it.
~~~

#### BlueprintToolsets.BlueprintToolset

~~~text
BlueprintToolsets.BlueprintToolset.SetVariableTooltip | Sets the tooltip shown for a Blueprint variable in the editor.
BlueprintToolsets.BlueprintToolset.SetVariableReplication | Sets the replication mode on a Blueprint member variable.
BlueprintToolsets.BlueprintToolset.SetVariableReadOnly | Sets whether a member variable is Blueprint Read Only.
BlueprintToolsets.BlueprintToolset.SetVariableInstanceEditable | Sets whether a member variable is editable per-instance on actors placed in the level.
BlueprintToolsets.BlueprintToolset.SetVariableFlags | Sets detail-panel flags of a Blueprint member variable.
BlueprintToolsets.BlueprintToolset.SetVariableCategory | Sets the user-defined category on a Blueprint variable. Pass an empty string to reset to the default (the Blueprint's name).
BlueprintToolsets.BlueprintToolset.SetPinValue | Sets the value of a Blueprint graph pin. Must be an input pin that supports default values.
BlueprintToolsets.BlueprintToolset.SetParent | Reparents a Blueprint to a new parent class. The Blueprint must be recompiled afterward.
BlueprintToolsets.BlueprintToolset.SetNodePosition | Sets a new position for the node.
BlueprintToolsets.BlueprintToolset.SetNodeNotePinned | Sets whether a node's note bubble is pinned (always visible), vs. only shown on hover.
BlueprintToolsets.BlueprintToolset.SetNodeNote | Sets the note text on a Blueprint node (its comment bubble). The bubble is made immediately visible in the graph editor when a non-empty note is set.
BlueprintToolsets.BlueprintToolset.SetFunctionParamType | Changes the type of an input or output of a function, clearing its default value.
BlueprintToolsets.BlueprintToolset.SetFunctionFlags | Sets detail-panel settings on a Blueprint function.
BlueprintToolsets.BlueprintToolset.SetEventReplication | Sets where calls to a custom event run. The Blueprint must be recompiled for the change to take effect.
BlueprintToolsets.BlueprintToolset.SetDispatcherSignature | Replaces an event dispatcher's params with copies of a function's params, as the dispatcher's Copy Signature From option does.
BlueprintToolsets.BlueprintToolset.SetCreateEventFunction | Binds a function to a Create Event node. Use ListCompatibleEventFunctions to find valid function names.
BlueprintToolsets.BlueprintToolset.SetCommentBoxText | Sets the text on a comment box.
BlueprintToolsets.BlueprintToolset.SetClassSettings | Sets Class Settings of a Blueprint. The Blueprint must be recompiled for the change to take effect.
BlueprintToolsets.BlueprintToolset.RetargetNodeClass | Replaces a node's baked-in class reference from OldClass to NewClass in place, and reconstructs the node so its pins reflect the new type.
BlueprintToolsets.BlueprintToolset.RenameVariable | Renames a member or local variable of a Blueprint. Nodes that read or write the variable follow the new name, and a local variable keeps its default value.
BlueprintToolsets.BlueprintToolset.RenameGraph | Renames a function, macro or event graph page of a Blueprint.
BlueprintToolsets.BlueprintToolset.RenameFunctionParam | Renames an input or output of a function.
BlueprintToolsets.BlueprintToolset.RenameDispatcher | Renames an event dispatcher of a Blueprint. Nodes that call, bind, unbind or clear it, in this Blueprint and in other loaded Blueprints, follow the new name.
BlueprintToolsets.BlueprintToolset.RemoveVariable | Removes a member or local variable from a Blueprint.
BlueprintToolsets.BlueprintToolset.RemoveNodePin | Removes a specific pin from a node that supports dynamic pin removal.
BlueprintToolsets.BlueprintToolset.RemoveInterface | Removes an implemented interface from a Blueprint. The Blueprint must be recompiled afterward.
BlueprintToolsets.BlueprintToolset.RemoveFunctionParam | Removes an input or output from a function or event dispatcher.
BlueprintToolsets.BlueprintToolset.RemoveFunctionGraph | Removes a function graph, macro, event graph page or event dispatcher from the Blueprint. The first event graph page cannot be removed.
BlueprintToolsets.BlueprintToolset.RemoveCommentBox | Removes a comment box from its graph.
BlueprintToolsets.BlueprintToolset.MoveVariableToParent | Moves a member variable this Blueprint declares up to its parent Blueprint, as the editor's Move to Parent Class does: the parent declares it with this Blueprint's default value, and this Blueprint's nodes keep using it, now inherited.
BlueprintToolsets.BlueprintToolset.MoveVariable | Moves a member variable to another place in the order the My Blueprint panel and the details panel list the Blueprint's variables in.
BlueprintToolsets.BlueprintToolset.MoveGraph | Moves a function or macro graph just before another of the same kind in the order the My Blueprint panel lists them in, as dragging one onto the other there does.
BlueprintToolsets.BlueprintToolset.MoveFunctionParam | Moves an input or output of a function to a new position in the function's signature.
BlueprintToolsets.BlueprintToolset.MoveCategory | Moves a member category ahead of another in the order the My Blueprint panel lists categories in, as dragging one category onto another there does.
BlueprintToolsets.BlueprintToolset.ListVariables | Lists a Blueprint's variables in one scope, leaving out ones a graph cannot read.
BlueprintToolsets.BlueprintToolset.ListInterfaces | Lists the interfaces implemented by a Blueprint.
BlueprintToolsets.BlueprintToolset.ListGraphs | Lists all graphs in the Blueprint.
BlueprintToolsets.BlueprintToolset.ListFunctions | Lists all functions visible on the Blueprint - locally defined plus inheritable ones from the parent class chain and implemented interfaces.
BlueprintToolsets.BlueprintToolset.ListEvents | Lists all events visible on the Blueprint - locally defined custom events plus inheritable events from the parent class chain and implemented interfaces.
BlueprintToolsets.BlueprintToolset.ListEventDispatchers | Lists all event dispatchers defined on a Blueprint.
BlueprintToolsets.BlueprintToolset.ListComponentEvents | Lists the bindable delegate events available on a component.
BlueprintToolsets.BlueprintToolset.ListCompatibleEventFunctions | Lists functions that can be bound to a Create Event node.
BlueprintToolsets.BlueprintToolset.ListCommentBoxes | Lists all comment boxes in a Blueprint graph.
BlueprintToolsets.BlueprintToolset.IsNodeNotePinned | Returns whether a node's note bubble is pinned (always visible).
BlueprintToolsets.BlueprintToolset.GetVariableTooltip | Gets the tooltip shown for a Blueprint variable in the editor.
BlueprintToolsets.BlueprintToolset.GetVariableReplication | Gets the replication mode of a Blueprint member variable.
BlueprintToolsets.BlueprintToolset.GetVariableReadOnly | Gets whether a member variable is Blueprint Read Only (graphs can read but not write it).
BlueprintToolsets.BlueprintToolset.GetVariableFlags | Gets the detail-panel flags of a Blueprint member variable.
BlueprintToolsets.BlueprintToolset.GetVariableCategory | Gets the user-defined category of a Blueprint variable.
BlueprintToolsets.BlueprintToolset.GetPinValue | Gets the value of a Blueprint graph pin. Must be an input pin that supports default values.
BlueprintToolsets.BlueprintToolset.GetParent | Returns the parent class of a Blueprint.
BlueprintToolsets.BlueprintToolset.GetNodeTypePins | Returns the pin names and types of the node a reference names, without adding it to the graph.
BlueprintToolsets.BlueprintToolset.GetNodesInCommentBox | Returns the nodes grouped inside a comment box.
BlueprintToolsets.BlueprintToolset.GetNodeNote | Returns the note text on a Blueprint node (the small comment bubble shown over an individual node).
BlueprintToolsets.BlueprintToolset.GetNodeInfos | Retrieves detailed information for a list of Blueprint graph nodes.
BlueprintToolsets.BlueprintToolset.GetGraph | Retrieves a specific graph from a Blueprint asset by name.
BlueprintToolsets.BlueprintToolset.GetFunctionFlags | Returns the detail-panel settings of a Blueprint function.
BlueprintToolsets.BlueprintToolset.GetEventReplication | Gets where calls to a custom event run.
BlueprintToolsets.BlueprintToolset.GetDelegateSignature | Returns the signature a Create Event node's bound function must implement.
BlueprintToolsets.BlueprintToolset.GetDefaultObject | Returns the Class Default Object (CDO) for a Blueprint.
BlueprintToolsets.BlueprintToolset.GetCreateEventFunction | Returns the function currently bound to a Create Event node.
BlueprintToolsets.BlueprintToolset.GetConnectedSubgraph | Returns detailed information for all nodes connected to the given node, including itself.
BlueprintToolsets.BlueprintToolset.GetCommentBoxText | Returns the text of a comment box.
BlueprintToolsets.BlueprintToolset.GetClassSettings | Gets the Class Settings of a Blueprint.
BlueprintToolsets.BlueprintToolset.FindReferencesForPaletteEntry | Finds the references for a node as it appears in the editor's palette.
BlueprintToolsets.BlueprintToolset.FindNodes | Finds nodes in a graph by title, class, and/or execution role. All filters are optional and ANDed together.
BlueprintToolsets.BlueprintToolset.FindNodeReferences | Finds the nodes a graph can create whose palette text or reference matches a query.
BlueprintToolsets.BlueprintToolset.DisconnectPins | Breaks two connected pins.
BlueprintToolsets.BlueprintToolset.DiffGraphs | Compares two versions of a graph with the same matching the editor's Diff window uses.
BlueprintToolsets.BlueprintToolset.DeleteNode | Deletes the node from its graph.
BlueprintToolsets.BlueprintToolset.CreateNode | Adds the node a reference names to the graph.
BlueprintToolsets.BlueprintToolset.CreateMacroLibrary | Creates a new Blueprint Macro Library asset in the project.
BlueprintToolsets.BlueprintToolset.CreateFromActor | Creates a new Blueprint asset from an actor placed in a level.
BlueprintToolsets.BlueprintToolset.Create | Creates a new Blueprint asset in the project.
BlueprintToolsets.BlueprintToolset.ConnectPins | Makes a connection between source (output) and dest (input) pins.
BlueprintToolsets.BlueprintToolset.CompileBlueprint | Compiles the given Blueprint.
BlueprintToolsets.BlueprintToolset.ChangeVariableType | Changes the type of a member or local variable, container included.
BlueprintToolsets.BlueprintToolset.ArrangeNodes | Arranges Nodes in a readable left-to-right layout, using every other node in Graph as a fixed anchor so the arranged subset integrates cleanly with the rest of the graph.
BlueprintToolsets.BlueprintToolset.ArrangeGraphLayered | Arranges a whole graph in a readable left-to-right layout, per connected component: each component becomes a horizontal band, execution chains hold a single straight row, and comment boxes are honored as nested groups and rebuilt around their members.
BlueprintToolsets.BlueprintToolset.ApplyInstanceChanges | Copies the property values and added components of a placed instance of a Blueprint class into that Blueprint's class defaults, then compiles the Blueprint.
BlueprintToolsets.BlueprintToolset.AddVariable | Adds a member or local variable to a Blueprint. Function Library, Interface and Macro Library Blueprints hold no member variables.
BlueprintToolsets.BlueprintToolset.AddTimeline | Adds a timeline to the Blueprint and its node to an event graph.
BlueprintToolsets.BlueprintToolset.AddStructVariable | Adds a member or local variable of a struct type to a Blueprint.
BlueprintToolsets.BlueprintToolset.AddStructFunctionParam | Adds a struct input or output to a function or event dispatcher. Output params are not supported on event dispatchers.
BlueprintToolsets.BlueprintToolset.AddObjectVariable | Adds a member or local variable that holds an object reference to a Blueprint.
BlueprintToolsets.BlueprintToolset.AddObjectFunctionParam | Adds an object reference input or output to a function or event dispatcher. Output params are not supported on event dispatchers.
BlueprintToolsets.BlueprintToolset.AddNodePin | Adds a pin to a node that supports dynamic pin addition (Switch, Sequence, commutative binary operators like Add/Multiply, Make Array, etc.).
BlueprintToolsets.BlueprintToolset.AddMatchingDelegateFunction | Adds a function graph matching a Create Event node's delegate signature and binds it.
BlueprintToolsets.BlueprintToolset.AddMatchingDelegateEvent | Adds a custom event matching a Create Event node's delegate signature and binds it.
BlueprintToolsets.BlueprintToolset.AddInterface | Adds an interface to a Blueprint's implemented interfaces.
BlueprintToolsets.BlueprintToolset.AddFunctionParam | Adds an input or output to a function or event dispatcher. Output params are not supported on event dispatchers.
BlueprintToolsets.BlueprintToolset.AddFunctionGraph | Adds a function graph to the Blueprint.
BlueprintToolsets.BlueprintToolset.AddEventGraph | Adds an event graph page to the Blueprint. Idempotent - if an event graph page with that name already exists, that graph is returned.
BlueprintToolsets.BlueprintToolset.AddEventDispatcher | Adds an event dispatcher to a Blueprint.
BlueprintToolsets.BlueprintToolset.AddEvent | Adds an event node to the Blueprint's event graph. Idempotent - if the event already has a node, that node is returned.
BlueprintToolsets.BlueprintToolset.AddComponentBoundEvent | Creates a component bound event node in the event graph.
BlueprintToolsets.BlueprintToolset.AddCommentBox | Adds a comment box (the resizable labeled rectangle) to a Blueprint graph.
~~~

#### AnimBlueprintToolset.AnimBlueprintDslToolset

~~~text
AnimBlueprintToolset.AnimBlueprintDslToolset.Write | Transactionally applies a DSL document and returns its canonical form and a new revision. A failure leaves the asset unchanged.
AnimBlueprintToolset.AnimBlueprintDslToolset.Schema | Returns one anim graph node type's schema as a DSL form: its pose inputs and writable properties. Query unfamiliar node types before writing.
AnimBlueprintToolset.AnimBlueprintDslToolset.Read | Reads an Animation Blueprint scope as canonical DSL and returns the revision required by Edit.
AnimBlueprintToolset.AnimBlueprintDslToolset.Edit | Applies ordered exact replacements to the latest session text.
AnimBlueprintToolset.AnimBlueprintDslToolset.Docs | Returns the common grammar followed by the Animation Blueprint dialect reference. Read it before the first Write or Edit.
~~~

#### Engine.ConsoleSubsystem

~~~text
Engine.ConsoleSubsystem.SetCVarValue | Sets the value of a console variable. The value is parsed according to the variable's declared type.
Engine.ConsoleSubsystem.SearchCVars | Finds all console variables that contain a given name.
Engine.ConsoleSubsystem.SearchConsoleCommands | Returns exec commands whose name contains the search string (case-insensitive).
Engine.ConsoleSubsystem.RunConsoleCommand | Executes an arbitrary UE exec command.
Engine.ConsoleSubsystem.GetCVarValue | Reads the current value of a console variable as its canonical string representation (e.g. "true"/"false" for bools, "1.5" for floats).
~~~

#### CustomizableObjectEditor.CustomizableObjectScriptingSubsystem

~~~text
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.UpdateCustomizableObjectInstance | Generates the meshes, materials and textures of an instance from its parameters, in the background.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetTransformParameter | Sets the value of a Transform parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetTextureParameter | Sets the value of a Texture parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetSkeletalMeshParameter | Sets the value of a Skeletal Mesh parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetProjectorParameter | Sets the value of a Projector parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetPrimitiveParameter | Sets the value of a Primitive parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetPinType | Changes the type or subtype of a pin, as the "Pin Type" and "Pin Subtype" entries of the pin's context menu in the graph editor do, for pins with AllowedPinTypes or AllowedPinSubTypes: e.g.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetPinProperties | Sets settings of a pin, as listed in its Properties (in its node's PinDetails), as the node's Pin Viewer edits them, as one undo step: e.g.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetPinName | Sets the name typed in a pin's name box in the graph editor (EditableName), for pins that have one (bCanRename): e.g.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetPinHidden | Hides or shows a pin, as the visibility box of the node's Pin Viewer does.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetParentObject | Makes a Customizable Object a child of another one, attached to a Group node of the parent, or a root object again.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetNodeProperties | Sets properties of a node, as listed in its Properties, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetNodePosition | Moves a node in the graph editor.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetNodeComment | Sets the comment of a node: the text of a comment box, or the comment bubble shown above any other node.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetMaterialParameter | Sets the value of a Material parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetMacroVariableProperties | Sets settings of an input or an output of a macro, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetMacroProperties | Sets settings of a macro, as one undo step. Nothing is set if any setting cannot be.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetLayoutProperties | Sets settings of a UV layout (its Properties), as its layout editor does, as one undo step: a mesh pin's layout, or a node's own (e.g.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetLayoutBlockProperties | Sets the same field values on blocks of a UV layout, as the layout editor does on the selected blocks, as one undo step, keeping their Ids.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetInstanceState | Sets the state of an instance, as the instance editor's state selector does, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetInstancedStructParameter | Sets the value of a InstancedStruct parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetInstanceCustomizableObject | Makes an instance an instance of another Customizable Object.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetFloatParameter | Sets the value of a Float parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetExternalPinSource | Sets the Expose Pin node an External Pin node takes its value from, as its details panel does: the External Pin's output then carries what is linked to the Expose Pin's input, in the same or another object.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetEnumParameter | Sets the value of a Enum parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetCustomizableObjectProperties | Sets settings of a Customizable Object itself, as listed in its info's Properties, as the Customizable Object editor's details panel and its Compile Options menu set them, as one undo step: e.g.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetColorParameter | Sets the value of a Color parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetBoolParameter | Sets the value of a Bool parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.SetAnimClassParameter | Sets the value of a Anim Class parameter of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.ResetInstanceParameters | Sets parameters of an instance back to their object's defaults, as the instance editor's reset buttons do, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.RemovePin | Removes a pin the node allows to remove (bCanRemove), as the graph editor's "Remove pin" menu entry does: usually a pin added with AddPin.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.RemoveNodes | Removes nodes and comment boxes, and their links, as the graph editor's Delete command does, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.RemoveMacroVariable | Removes an input or an output of a macro, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.RemoveMacro | Removes a macro from a Macro Library, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.RemoveLink | Removes the link between an output pin and an input pin, also of an orphaned pin (see PinDetails' bIsOrphaned).
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.RemoveLayoutBlocks | Removes blocks of a UV layout, as the layout editor's Delete does, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.RemoveAllLinks | Removes every link of a pin, as the graph editor's "Break All Pin Links" menu entry does, also of an orphaned pin (see PinDetails' bIsOrphaned).
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.RandomizeInstanceParameters | Sets random values to the Float (between 0 and 1, whatever the parameter's range), Bool, enum and Color parameters of an instance, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.ListNodeTypes | Lists the node types that can be added, without their pins and properties (see GetNodeTypeInfo).
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.ImportInstanceParameters | Sets all the parameter values of an instance from text that ExportInstanceParameters returned, or that the instance editor's "Copy All Parameters" copied, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetTransformParameter | Returns the value of a Transform parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetTextureParameter | Returns the value of a Texture parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetSkeletalMeshParameter | Returns the value of a Skeletal Mesh parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetProjectorParameter | Returns the value of a Projector parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetPrimitiveParameter | Returns the value of a Primitive parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetNodeTypeInfo | Returns a node type with the pins and settable properties of a new node of that type.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetNodeInfo | Returns a node with its pins, their links, and its settable properties.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetMaterialParameter | Returns the value of a Material parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetMacroLibraryInfo | Returns the macros of a Macro Library, with their inputs and outputs.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetMacro | Returns a macro of a Macro Library, to pass to the graph functions to edit its graph, as a Customizable Object is passed.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetLayoutUVInfo | Returns what a UV layout's layout editor shows of its mesh: the grid cells its UVs fall in, those no block covers, and the automatic blocks.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetLayoutInfo | Returns a UV layout: its settings and its blocks, with the Ids the block functions take.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetInstancedStructParameter | Returns the value of a InstancedStruct parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetGraphInfo | Returns the nodes of the graph of a Customizable Object or macro, with their pins, and its links.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetFloatParameter | Returns the value of a Float parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetEnumParameter | Returns the value of a Enum parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetCustomizableObjectInstanceInfo | Returns the object of an instance, its current state and its parameters with their values: every parameter of its compiled object, or, before the object is compiled, the values the instance set.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetCustomizableObjectInfo | Returns the parent of a Customizable Object, its own settings (Properties: compile options...) and, once it is compiled, its components, parameters (with their types, values and default values) and states with their runtime parameters and settings (mesh and texture streaming, live update mode, forced parameter values).
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetColorParameter | Returns the value of a Color parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetBoolParameter | Returns the value of a Bool parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.GetAnimClassParameter | Returns the value of a Anim Class parameter of an instance, or no value if it raises.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.ExportInstanceParameters | Returns all the parameter values of an instance and its state as text, as the instance editor's "Copy All Parameters" copies them but without the instance's object or the parameters' Ids, which belong to one compilation of the object, and with the values in parameter name order: the same values always give the same text.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.DeleteCustomizableObjectInstance | Deletes a Customizable Object instance asset.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.DeleteCustomizableObject | Deletes a Customizable Object asset.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.CreateMacroLibrary | Creates a Macro Library asset holding one macro, with an empty graph and no inputs or outputs.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.CreateCustomizableObjectInstance | Creates a Customizable Object instance asset, as the Customizable Object's "Create New Instance" menu entry does.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.CreateCustomizableObject | Creates a Customizable Object asset, with a graph holding its base Object node.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.CompileCustomizableObject | Compiles a Customizable Object in the background, so the editor stays responsive.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.BakeCustomizableObjectInstance | Bakes an instance into regular assets (skeletal meshes, materials, textures...), as the Customizable Object editor's "Bake Instance" does, in the background.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.ApplyInstanceToSkeletalMeshComponent | Applies what an instance generated for one of its components to a skeletal mesh component, as one undo step, as the instance's update does on the components it is used by: the mesh, override materials, overlay materials, and the anim class and physics asset when the object manages them.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.AddPin | Adds a pin to a node that has an "Add pin" button in the graph editor (bCanAddPin), as pressing it does: e.g.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.AddNode | Adds a node.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.AddMacroVariable | Adds an input or an output to a macro, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.AddMacro | Adds a macro to a Macro Library, with an empty graph and no inputs or outputs, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.AddLink | Links an output pin to an input pin, as the graph editor does.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.AddLayoutBlock | Adds a block to a UV layout, with a new Id, as the layout editor's Add Block does, as one undo step.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.AddComment | Adds a comment box: a frame with a title, to group and describe the nodes inside it.
CustomizableObjectEditor.CustomizableObjectScriptingSubsystem.AddAutomaticLayoutBlocks | Adds the automatic blocks (GetLayoutUVInfo's AutomaticBlocks) to a UV layout's blocks, as the layout editor's Consolidate Blocks does, as one undo step, so that they can be edited.
~~~

#### OptimusScripting.DeformerGraphScriptingSubsystem

~~~text
OptimusScripting.DeformerGraphScriptingSubsystem.SetVariableDefaultValue | set variable default value (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.SetVariableDataType | Changes the type, which resets the default value and removes links the new type cannot keep.
OptimusScripting.DeformerGraphScriptingSubsystem.SetResourceDataType | Set Resource Data Type
OptimusScripting.DeformerGraphScriptingSubsystem.SetResourceDataDomain | Set Resource Data Domain
OptimusScripting.DeformerGraphScriptingSubsystem.SetResourceComponentBinding | Sets the component binding that sizes a resource, which also resets its data domain to the binding's first execution domain: set the data domain afterwards.
OptimusScripting.DeformerGraphScriptingSubsystem.SetPreviewMesh | set preview mesh (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.SetPinValue | Sets the value of a pin whose FDeformerGraphPinInfo::bHasValue is true.
OptimusScripting.DeformerGraphScriptingSubsystem.SetNodePosition | set node position (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.SetLoopCount | set loop count (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.SetKernelSource | Sets the HLSL source. Errors in it are only reported by Compile.
OptimusScripting.DeformerGraphScriptingSubsystem.SetKernelName | set kernel name (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.SetKernelGroupSize | set kernel group size (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.SetKernelExecutionDomain | set kernel execution domain (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.SetKernelBindingOptions | Sets the options of an output binding.
OptimusScripting.DeformerGraphScriptingSubsystem.SetKernelAdditionalSources | Sets the shader source assets the kernel includes before its own source, e.g. to share HLSL functions between kernels.
OptimusScripting.DeformerGraphScriptingSubsystem.SetFunctionSettings | Set Function Settings
OptimusScripting.DeformerGraphScriptingSubsystem.SetDataInterfaceSetting | Sets a setting of a data interface node, as listed in FDeformerGraphNodeInfo::Settings.
OptimusScripting.DeformerGraphScriptingSubsystem.SetComponentBindingSource | Changes the kind of component a binding reads from.
OptimusScripting.DeformerGraphScriptingSubsystem.SetComment | Set Comment
OptimusScripting.DeformerGraphScriptingSubsystem.SetBindingDataType | Sets the data type of a binding and its pins, which removes their links.
OptimusScripting.DeformerGraphScriptingSubsystem.SetBindingDataDomain | Sets the data domain of a binding and its pins, which removes the links the new data domain is incompatible with.
OptimusScripting.DeformerGraphScriptingSubsystem.RenameVariable | rename variable (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.RenameResource | rename resource (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.RenameKernelInputGroup | Renames a secondary input group, which is also the HLSL namespace of its bindings. Links are kept.
OptimusScripting.DeformerGraphScriptingSubsystem.RenameGraph | Renames a trigger graph, function graph or sub-graph. The setup and update graphs keep their names.
OptimusScripting.DeformerGraphScriptingSubsystem.RenameComponentBinding | The primary binding keeps its name.
OptimusScripting.DeformerGraphScriptingSubsystem.RenameBinding | Renames a binding and its pins. Links are kept.
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveVariable | Removes a variable and every node reading it.
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveResource | Removes a resource and every node accessing it.
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveNodes | Removes nodes and their links, as one undo step. Nothing is removed if any path is invalid.
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveLoopBinding | Remove Loop Binding
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveLink | Remove Link
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveKernelInputGroup | Removes a secondary input group, with its bindings, pins and links.
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveKernelBinding | Removes a binding, with its pin and links.
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveGraphBinding | Removes a binding from the signature of a sub-graph, with its pins and links.
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveGraph | Removes a graph and its nodes. The update graph cannot be removed.
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveComponentBinding | Removes a binding and every node reading it. The primary binding cannot be removed.
OptimusScripting.DeformerGraphScriptingSubsystem.RemoveAllLinks | remove all links (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.ListNodeTypes | Lists the node types that can be added to the deformer's graphs, including nodes reading its own variables, resources, component bindings and functions.
OptimusScripting.DeformerGraphScriptingSubsystem.ListDataTypes | List Data Types
OptimusScripting.DeformerGraphScriptingSubsystem.ListComponentSources | List Component Sources
OptimusScripting.DeformerGraphScriptingSubsystem.GetNodeInfo | Nodes
OptimusScripting.DeformerGraphScriptingSubsystem.GetLoopInfo | get loop info (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.GetKernelInfo | Kernels
OptimusScripting.DeformerGraphScriptingSubsystem.GetGraphInfo | Graphs
OptimusScripting.DeformerGraphScriptingSubsystem.GetDeformerInfo | Returns the compile status, graphs, variables, resources and component bindings of a deformer.
OptimusScripting.DeformerGraphScriptingSubsystem.CreateDeformer | Creates a deformer asset with an empty UpdateGraph and the primary component binding.
OptimusScripting.DeformerGraphScriptingSubsystem.ConvertSubGraphToFunction | Turns a sub-graph into a function graph of the deformer, and the sub-graph node into a node calling it.
OptimusScripting.DeformerGraphScriptingSubsystem.Compile | Compiles the graphs and their shaders.
OptimusScripting.DeformerGraphScriptingSubsystem.AddVariable | Adds a variable, set per deformer instance at runtime and read with "Variable/<Name>" nodes.
OptimusScripting.DeformerGraphScriptingSubsystem.AddResource | Adds a resource: a GPU buffer kernels write and read, kept between frames, accessed with "Resource/<Name>", "ResourceGet/<Name>" and "ResourceSet/<Name>" nodes.
OptimusScripting.DeformerGraphScriptingSubsystem.AddNode | Adds a node. Data interface nodes read from the primary component binding unless a component binding node is linked to them.
OptimusScripting.DeformerGraphScriptingSubsystem.AddLoopBinding | Adds a value carried through the loop: an input and an output pin on both loop nodes.
OptimusScripting.DeformerGraphScriptingSubsystem.AddLinkWithNewPin | Adds a pin to a node that supports it (a kernel adds a binding) with the name, type and data domain of SourcePinPath, and links the two.
OptimusScripting.DeformerGraphScriptingSubsystem.AddLink | Links an output pin to an input pin, replacing the input pin's existing link if any.
OptimusScripting.DeformerGraphScriptingSubsystem.AddKernelInputGroup | Adds a secondary input group: inputs read from another component binding than the kernel's primary group, declared in the HLSL namespace GroupName.
OptimusScripting.DeformerGraphScriptingSubsystem.AddKernelBinding | Adds a binding and its pin.
OptimusScripting.DeformerGraphScriptingSubsystem.AddKernel | Adds a custom compute kernel with no bindings and an empty source.
OptimusScripting.DeformerGraphScriptingSubsystem.AddGraphBinding | Adds a binding to the signature of a sub-graph: a pin on its entry node (input) or return node (output), and on the node that runs it.
OptimusScripting.DeformerGraphScriptingSubsystem.AddGraph | add graph (inferred from name)
OptimusScripting.DeformerGraphScriptingSubsystem.AddComponentBinding | Adds a binding to another component of the actor than the one the deformer is applied to.
OptimusScripting.DeformerGraphScriptingSubsystem.AddComment | add comment (inferred from name)
~~~

#### IKRigEditor.IKRigToolset

~~~text
IKRigEditor.IKRigToolset.ValidateIKRig | Check whether the IK Rig can run on a skeletal mesh, and if not why, by setting it up the way the IK Rig editor and the animation nodes do.
IKRigEditor.IKRigToolset.SortRetargetChains | Sort the Chains from root to tip, based on the Start Bone of each Chain. This does not change how retargeting behaves.
IKRigEditor.IKRigToolset.SetStartBone | Set the root bone on a given solver. (not all solvers support root bones, checks CanSetStartBone() first)
IKRigEditor.IKRigToolset.SetSolverEnabled | Set enabled/disabled status of the given solver.
IKRigEditor.IKRigToolset.SetSkeletalMesh | Sets the preview mesh to use.
IKRigEditor.IKRigToolset.SetRootMotionBone | Set the bone used to store root motion for the skeleton (could be different from the root of the hierarchy).
IKRigEditor.IKRigToolset.SetRetargetRoot | Set the Pelvis Bone of the retargeting (can only be one).
IKRigEditor.IKRigToolset.SetRetargetChainStartBone | Set the Start Bone for the given Chain. Returns true if operation was successful.
IKRigEditor.IKRigToolset.SetRetargetChainGoal | Set the Goal for the given Chain. Returns true if operation was successful.
IKRigEditor.IKRigToolset.SetRetargetChainEndBone | Set the End Bone for the given Chain. Returns true if operation was successful.
IKRigEditor.IKRigToolset.SetGoalCurrentTransform | Set the Goal to the given global-space transform. Raises a script error, and changes nothing, if there is no Goal with that name.
IKRigEditor.IKRigToolset.SetGoalBone | The the Bone that the given Goal should be parented to / associated with.
IKRigEditor.IKRigToolset.SetEndBone | Set the end bone on a given solver. (not all solvers require extra end bones, checks CanSetEndBone() first)
IKRigEditor.IKRigToolset.SetBoneExcluded | Include/exclude a bone from all the solvers. All bones are included by default.
IKRigEditor.IKRigToolset.ResetGoalTransforms | Reset all Goals back to the transforms of the bones they are attached to (the same as Reset Goals in the editor).
IKRigEditor.IKRigToolset.RenameRetargetChain | Renamed the given Chain. Returns the new name. Raises a script error, returns ChainName and changes nothing, if there is no Chain with that name.
IKRigEditor.IKRigToolset.RenameGoal | Rename a Goal. Returns new name, which may be different after being sanitized.
IKRigEditor.IKRigToolset.RemoveSolver | Remove the solver at the given stack index.
IKRigEditor.IKRigToolset.RemoveRetargetChain | Remove a Chain with the given name. Returns true if a Chain was removed.
IKRigEditor.IKRigToolset.RemoveGoal | Remove the Goal by name.
IKRigEditor.IKRigToolset.RemoveBoneSetting | Remove settings for the given Bone/Solver.
IKRigEditor.IKRigToolset.MoveSolverInStack | Move the solver at the given index to the target index.
IKRigEditor.IKRigToolset.MoveRetargetChain | Move the given Chain to the given position in the list of Chains (0 is the first).
IKRigEditor.IKRigToolset.MirrorRetargetChain | Add a copy of the given Chain on the opposite side of the skeleton (the chain the editor's Mirror Chain makes), and return its name.
IKRigEditor.IKRigToolset.IsSkeletalMeshCompatible | Returns true if the provided skeletal mesh could be used with this IK Rig. Raises a script error, and returns false, if the mesh is not available.
IKRigEditor.IKRigToolset.IsGoalConnectedToSolver | Returns true if the given Goal is connected to the given Solver. False otherwise.
IKRigEditor.IKRigToolset.IsGoalConnectedToAnySolver | Returns true if the given Goal is connected to ANY solver. False otherwise.
IKRigEditor.IKRigToolset.GetStartBone | Get the name of the root bone on a given solver. (not all solvers support start bones, checks CanSetStartBone() first)
IKRigEditor.IKRigToolset.GetSolverTypes | Get the types of solver that can be added to the stack, as the full package path of each UStruct type (the form AddSolver() takes).
IKRigEditor.IKRigToolset.GetSolverType | Get the type of the solver at the given stack index, as the full package path of its UStruct type (the form AddSolver() takes).
IKRigEditor.IKRigToolset.GetSolverName | Get the display name of the solver at the given stack index, for example "Full Body IK". Raises a script error if there is no solver at SolverIndex.
IKRigEditor.IKRigToolset.GetSolverEnabled | Get enabled status of the given solver.
IKRigEditor.IKRigToolset.GetSkeletalMesh | Get the skeletal mesh this asset is initialized with
IKRigEditor.IKRigToolset.GetRootMotionBone | Get the bone used to store root motion for the skeleton (could be different from the root of the hierarchy).
IKRigEditor.IKRigToolset.GetRetargetRoot | Get the name of the Pelvis Bone of the retargeting (can only be one).
IKRigEditor.IKRigToolset.GetRetargetDefinition | Get a copy of the whole retarget definition: the root motion bone, the pelvis and every chain.
IKRigEditor.IKRigToolset.GetRetargetChainStartBone | Get the Start Bone name for the given Chain.
IKRigEditor.IKRigToolset.GetRetargetChains | Get read-only access to the list of Chains.
IKRigEditor.IKRigToolset.GetRetargetChainGoal | Get the Goal name for the given Chain.
IKRigEditor.IKRigToolset.GetRetargetChainEndBone | Get the End Bone name for the given Chain.
IKRigEditor.IKRigToolset.GetRefPoseTransformOfBone | Get the global-space retarget pose transform of the given Bone.
IKRigEditor.IKRigToolset.GetNumSolvers | Get the number of solvers in the stack.
IKRigEditor.IKRigToolset.GetGoalsWithSettings | Get the Goals that have their own settings in the given Solver, in the order the Goals are listed.
IKRigEditor.IKRigToolset.GetGoalNameForBone | Get the Goal associated with the given Bone (may be NAME_None)
IKRigEditor.IKRigToolset.GetGoalCurrentTransform | Get the global-space transform of the given Goal.
IKRigEditor.IKRigToolset.GetEndBone | Get the name of the end bone on a given solver. (not all solvers require extra end bones, checks CanSetEndBone() first)
IKRigEditor.IKRigToolset.GetCharacterizationReport | Analyse the skeleton the same way ApplyAutoGeneratedRetargetDefinition() does, but only report what it found: which template matched and how well, the bones that were missing, and the retarget definition it would apply.
IKRigEditor.IKRigToolset.GetBonesWithSettings | Get the Bones that have settings in the given Solver, in skeleton order. Raises a script error if there is no solver at SolverIndex.
IKRigEditor.IKRigToolset.GetBoneForGoal | The the Bone associated with the given Goal.
IKRigEditor.IKRigToolset.GetBoneExcluded | Returns true if the given Bone is excluded, false otherwise.
IKRigEditor.IKRigToolset.DoesSolverHaveCustomGoalSettings | returns true if the goal has custom settings for the given solver
IKRigEditor.IKRigToolset.DoesBoneHaveSettings | Returns true if the given Bone has settings in any Solver. A Bone that is not in the skeleton has none.
IKRigEditor.IKRigToolset.DisconnectGoalFromSolver | Disconnect the given Goal from the given Solver. This removes the Effector that associates the Goal with the Solver.
IKRigEditor.IKRigToolset.CreateIKRig | Create a new IK Rig rig asset at a specified location in your project's content folder.
IKRigEditor.IKRigToolset.ConnectGoalToSolver | Connect the given Goal to the given Solver. This creates an "Effector" with settings specific to this Solver.
IKRigEditor.IKRigToolset.ApplyRetargetDefinition | Replace the whole retarget definition, for example with one read from another rig using GetRetargetDefinition().
IKRigEditor.IKRigToolset.ApplyAutoGeneratedRetargetDefinition | Analyse the skeleton to see if it matches a known template and automatically generates all retarget chains and sets the pelvis Returns true if a matching skeletal template was found and the retarget definition for it was applied.
IKRigEditor.IKRigToolset.ApplyAutoFBIKWithReport | Same as ApplyAutoFBIK(), and also reports why it did not succeed (see FIKRigAutoFBIKReport::Outcome for the possible outcomes).
IKRigEditor.IKRigToolset.ApplyAutoFBIK | Analyse the skeleton to see if it matches a known template and automatically generates a full body IK setup Returns true if a matching skeletal template was found and the FBIK setup for it was applied.
IKRigEditor.IKRigToolset.AddSolver | Add a new solver of the given type to the bottom of the stack.
IKRigEditor.IKRigToolset.AddRetargetChain | Add a new chain with the given Chain and Bone names.
IKRigEditor.IKRigToolset.AddNewGoal | Add a new Goal associated with the given Bone.
IKRigEditor.IKRigToolset.AddBoneSetting | Add settings to the given Bone/Solver.
~~~

#### IKRigEditor.IKRigSolverToolset

~~~text
IKRigEditor.IKRigSolverToolset.SetStretchLimbSolverSettings | Set the solver settings.
IKRigEditor.IKRigSolverToolset.SetStretchLimbBoneSettings | Apply settings to a given bone.
IKRigEditor.IKRigSolverToolset.SetSetTransformSolverSettings | Set the solver settings. Input is a custom struct type for this solver.
IKRigEditor.IKRigSolverToolset.SetPoleSolverSettings | Set the solver settings. Input is a custom struct type for this solver.
IKRigEditor.IKRigSolverToolset.SetLimbSolverSettings | Set the solver settings. Input is a custom struct type for this solver.
IKRigEditor.IKRigSolverToolset.SetFullBodyIKSolverSettings | Set the solver settings. Input is a custom struct type for this solver.
IKRigEditor.IKRigSolverToolset.SetFullBodyIKGoalSettings | Set the settings for the specified goal.
IKRigEditor.IKRigSolverToolset.SetFullBodyIKBoneSettings | Apply settings to a given bone.
IKRigEditor.IKRigSolverToolset.SetBodyMoverSolverSettings | Set the solver settings. Input is a custom struct type for this solver.
IKRigEditor.IKRigSolverToolset.SetBodyMoverGoalSettings | Set the settings for the specified goal.
IKRigEditor.IKRigSolverToolset.GetStretchLimbSolverSettings | Get the current solver settings as a struct.
IKRigEditor.IKRigSolverToolset.GetStretchLimbBoneSettings | Get the settings associated with a particular bone.
IKRigEditor.IKRigSolverToolset.GetSetTransformSolverSettings | Get the current solver settings as a struct.
IKRigEditor.IKRigSolverToolset.GetPoleSolverSettings | Get the current solver settings as a struct.
IKRigEditor.IKRigSolverToolset.GetLimbSolverSettings | Get the current solver settings as a struct.
IKRigEditor.IKRigSolverToolset.GetFullBodyIKSolverSettings | Get the current solver settings as a struct.
IKRigEditor.IKRigSolverToolset.GetFullBodyIKGoalSettings | Get the settings for the specified goal.
IKRigEditor.IKRigSolverToolset.GetFullBodyIKBoneSettings | Get the settings associated with a particular bone. Note that you must AddBoneSettings() using the IK Rig controller before a bone will have settings on it.
IKRigEditor.IKRigSolverToolset.GetBodyMoverSolverSettings | Get the current solver settings as a struct.
IKRigEditor.IKRigSolverToolset.GetBodyMoverGoalSettings | Get the settings for the specified goal.
~~~

#### IKRigEditor.IKRetargeterToolset

~~~text
IKRigEditor.IKRetargeterToolset.ValidateRetargeter | Check whether the retargeter can retarget between two skeletal meshes, and if not why, by setting it up the way the IK Retarget editor, the animation nodes and the batch retarget do.
IKRigEditor.IKRetargeterToolset.SnapBoneToGround | Moves the entire skeleton vertically until the specified bone is the same height off the ground as in the reference pose.
IKRigEditor.IKRetargeterToolset.SetVariableValueType | Change the type of a variable, as picking a type in the Variables tab does.
IKRigEditor.IKRetargeterToolset.SetVariableDefaultValue | Set the default value of a variable from text, in the form GetVariableDefaultValue() returns.
IKRigEditor.IKRetargeterToolset.SetVariableContainerType | Make a variable hold one value, an array, a set or a map of values of its type, as the container picker in the Variables tab does.
IKRigEditor.IKRetargeterToolset.SetSourceChain | Assign a source chain to the given target chain. Animation will be copied from the source to the target.
IKRigEditor.IKRetargeterToolset.SetRotationOffsetForRetargetPoseBone | Set a delta rotation for a given bone in the current retarget pose.
IKRigEditor.IKRetargeterToolset.SetRootOffsetInRetargetPose | Set the translation offset on the retarget pelvis bone for the current retarget pose.
IKRigEditor.IKRetargeterToolset.SetRetargetPoseRootOffset | Set the translation offset on the retarget pelvis bone in a retarget pose.
IKRigEditor.IKRetargeterToolset.SetRetargetPoseBoneRotationOffset | Set the rotation offset of a bone in a retarget pose.
IKRigEditor.IKRetargeterToolset.SetRetargetOpEnabled | Toggle an op on/off.
IKRigEditor.IKRetargeterToolset.SetPropertyOverrideValue | Set the value of a property override from text, in the form GetPropertyOverrideValue() returns.
IKRigEditor.IKRetargeterToolset.SetPreviewMesh | Set the preview skeletal mesh for either source or target Raises a script error, and changes nothing, if the editor's asset reference filter does not let this retargeter reference the mesh (the asset pickers in the editor would not offer it), or, while a filter is bound, if called on another thread than the game thread.
IKRigEditor.IKRetargeterToolset.SetParentOverrideSet | Assign a parent to the given override set. NOTE: Override sets can be applied hierarchically to make for easy composition of property overrides.
IKRigEditor.IKRetargeterToolset.SetParentOpByName | Set the name of the op to parent this op to Children ops are forced to execute before their parent
IKRigEditor.IKRetargeterToolset.SetOverrideSetActiveByDefault | Set the given override set to be active by default (unless otherwise overridden by the user).
IKRigEditor.IKRetargeterToolset.SetOpName | Set the name of the op at the given index in the stack.
IKRigEditor.IKRetargeterToolset.SetIKRig | Set the IK Rig to use as the source or target (to copy animation FROM/TO) The ops that use their own target IK Rig keep it.
IKRigEditor.IKRetargeterToolset.SetCurrentRetargetPose | Change which retarget pose is used by the retargeter at runtime.
IKRigEditor.IKRetargeterToolset.RunOpInitialSetup | Force the op to run the initial setup.
IKRigEditor.IKRetargeterToolset.ResetRetargetPose | Reset a retarget pose for the specified bones.
IKRigEditor.IKRetargeterToolset.ResetChainSettingsToDefault | Reset the settings for the given chain in the given op back to the defaults.
IKRigEditor.IKRetargeterToolset.ResetChainSettingsInAllOps | Tell each op to reset any settings associated with this chain
IKRigEditor.IKRetargeterToolset.RenameVariable | Renames an existing variable and updates all internal property bindings to reflect the new name.
IKRigEditor.IKRetargeterToolset.RenameRetargetPose | Rename current retarget pose.
IKRigEditor.IKRetargeterToolset.RenameRetargetOverrideSet | Rename an existing override set.
IKRigEditor.IKRetargeterToolset.RemoveRetargetPose | Remove a retarget pose.
IKRigEditor.IKRetargeterToolset.RemoveRetargetOverrideSet | Remove an override set by name.
IKRigEditor.IKRetargeterToolset.RemoveRetargetOp | Remove the retarget op at the given stack index NOTE: if this op is a parent, all it's children will be removed as well
IKRigEditor.IKRetargeterToolset.RemovePropertyOverrideFromOp | Remove a given property override for a specific op within a specific override set.
IKRigEditor.IKRetargeterToolset.RemoveAllPropertyOverridesFromSet | Remove all property overrides from all ops stored in the given override set.
IKRigEditor.IKRetargeterToolset.RemoveAllOps | Remove all ops in the stack.
IKRigEditor.IKRetargeterToolset.MoveRetargetOpInStack | Move the retarget op at the given index to the target index.
IKRigEditor.IKRetargeterToolset.ImportRetargetPoseFromPoseAsset | Create a retarget pose from a pose in a Pose Asset, the same way the retarget editor's Import Retarget Pose does, and make it the current pose.
IKRigEditor.IKRetargeterToolset.ImportRetargetPoseFromAnimSequence | Create a retarget pose from a frame of an animation sequence, the same way the retarget editor's Import Retarget Pose from Sequence does, and make it the current pose.
IKRigEditor.IKRetargeterToolset.HasPropertyOverride | Returns true if the given override set has an override for the given property on the given op.
IKRigEditor.IKRetargeterToolset.GetVariableValueTypeObject | Get the enum, struct or class that completes the type of a variable whose type is Enum, Struct, Object, SoftObject, Class or SoftClass (null for the other types).
IKRigEditor.IKRetargeterToolset.GetVariableValueType | Get the type of a variable. Raises a script error, and returns None, if there is no variable with that name.
IKRigEditor.IKRetargeterToolset.GetVariableNames | Get the names of all the variables in this retarget asset.
IKRigEditor.IKRetargeterToolset.GetVariableExists | Check if a variable with the given name exists in this asset.
IKRigEditor.IKRetargeterToolset.GetVariableDefaultValue | Get the default value of a variable as text, in the form its type is written in (for example "0.500000" or "True").
IKRigEditor.IKRetargeterToolset.GetVariableBoundToPropertyOverride | Get the name of the variable bound to the given property override.
IKRigEditor.IKRetargeterToolset.GetTargetIKRigForOp | Get the target IK Rig associated with the given Op.
IKRigEditor.IKRetargeterToolset.GetSourceChain | Get the name of the source chain mapped to a given target chain (the chain animation is copied FROM).
IKRigEditor.IKRetargeterToolset.GetRotationOffsetForRetargetPoseBone | Get a delta rotation for a given bone in the current retarget pose.
IKRigEditor.IKRetargeterToolset.GetRootOffsetInRetargetPose | Get the translation offset on the retarget pelvis bone for the current retarget pose.
IKRigEditor.IKRetargeterToolset.GetRetargetPoses | Get access to array of retarget poses.
IKRigEditor.IKRetargeterToolset.GetRetargetPoseRootOffset | Get the translation offset on the retarget pelvis bone stored in a retarget pose.
IKRigEditor.IKRetargeterToolset.GetRetargetPoseBoneRotationOffsets | Get all the bone rotation offsets stored in a retarget pose.
IKRigEditor.IKRetargeterToolset.GetRetargetOpTypes | Get the types of op that can be added to the stack (the ones the editor's add op menu offers), sorted by type.
IKRigEditor.IKRetargeterToolset.GetRetargetOpEnabled | Get enabled status of the given Op.
IKRigEditor.IKRetargeterToolset.GetPropertyOverrideValue | Get the value of a property override as text, in the form the property's type is written in (for example "0.5", "True" or "(X=0.000000,Y=0.000000,Z=10.000000)").
IKRigEditor.IKRetargeterToolset.GetPropertyOverridePaths | Get the paths of the properties of the given op that are overridden in the given override set (empty if the op has no overrides in it).
IKRigEditor.IKRetargeterToolset.GetPreviewMesh | Get the preview skeletal mesh
IKRigEditor.IKRetargeterToolset.GetParentOverrideSet | Get the name of the parent for the given override set.
IKRigEditor.IKRetargeterToolset.GetParentOpByName | Get the name of the parent op for the given op.
IKRigEditor.IKRetargeterToolset.GetOverrideSetNames | Get the names of all the override sets in the retargeter. Use GetParentOverrideSet() to read how they are nested.
IKRigEditor.IKRetargeterToolset.GetOverrideSetActiveByDefault | Get if the given override set is configured to be active by default.
IKRigEditor.IKRetargeterToolset.GetOverridablePropertyPaths | Get the paths of the properties of the given op that can be overridden, in the form AddPropertyOverrideToOp() takes.
IKRigEditor.IKRetargeterToolset.GetOpTypeByName | Get the type of the op with the given name, as the full path of its UStruct type (the form AddRetargetOp() takes).
IKRigEditor.IKRetargeterToolset.GetOpsWithOverrides | Get the names of the ops that have property overrides in the given override set.
IKRigEditor.IKRetargeterToolset.GetOpsWithChainMaps | Get the names of the ops that have a chain map (a mapping from target chains to source chains), in stack order.
IKRigEditor.IKRetargeterToolset.GetOpName | Get the name of the op at the given index in the stack.
IKRigEditor.IKRetargeterToolset.GetNumRetargetOps | Get the number of Ops in the stack.
IKRigEditor.IKRetargeterToolset.GetIndexOfOpByName | Get the index of an op.
IKRigEditor.IKRetargeterToolset.GetIKRig | Get either source or target IK Rig
IKRigEditor.IKRetargeterToolset.GetCurveBoundToPropertyOverride | Get the name of the curve bound to the given property override.
IKRigEditor.IKRetargeterToolset.GetCurrentRetargetPoseName | Get the name of the current retarget pose.
IKRigEditor.IKRetargeterToolset.GetCurrentRetargetPose | Get the current retarget pose.
IKRigEditor.IKRetargeterToolset.GetChildOpsByName | Get the names of the ops that are parented to the op with the given name, in stack order (empty if it has none).
IKRigEditor.IKRetargeterToolset.GetChainMap | Get the chain map of the given op: each target chain mapped to the source chain it copies animation from (None if it is not mapped), from the root to the tip of the target IK Rig, as the editor lists them.
IKRigEditor.IKRetargeterToolset.GetAllTargetIKRigs | Get all target IK Rigs referenced by all ops
IKRigEditor.IKRetargeterToolset.ExportRetargetPoseToPoseAsset | Create a Pose Asset holding a retarget pose, like the retarget editor's Export Retarget Pose.
IKRigEditor.IKRetargeterToolset.DuplicateRetargetPose | Duplicate a retarget pose.
IKRigEditor.IKRetargeterToolset.DuplicateRetargetOverrideSet | Duplicate an existing override set, creating a new set with all the same property overrides.
IKRigEditor.IKRetargeterToolset.DeleteVariable | Deletes a variable from the retargeter and clears any associated property bindings. Raises a script error, and returns false, if there is no variable with that name.
IKRigEditor.IKRetargeterToolset.CreateRetargetPose | Add new retarget pose.
IKRigEditor.IKRetargeterToolset.ClearPropertyOverrideBinding | Clear all bindings on the given property override.
IKRigEditor.IKRetargeterToolset.BindPropertyOverrideToVariable | Bind the given variable to the given property override.
IKRigEditor.IKRetargeterToolset.BindPropertyOverrideToCurve | Bind a property override to a curve, so that while the retargeter runs the curve's value drives the property.
IKRigEditor.IKRetargeterToolset.AutoMapChains | Use string comparision to find "best" Source chain to map to each Target chain or clear the mappings Raises a script error and changes nothing if no op in the stack has a chain map (call AddDefaultOps, or add an op that maps chains), or if InOpName names an op that does not exist or has no chain map.
IKRigEditor.IKRetargeterToolset.AutoAlignBones | Automatically align an array of bones and store in the current retarget pose.
IKRigEditor.IKRetargeterToolset.AutoAlignAllBones | Automatically align all bones in mapped chains and store in the current retarget pose.
IKRigEditor.IKRetargeterToolset.AssignIKRigToAllOps | Force all ops to use the assigned IK Rig and update their chain mappings.
IKRigEditor.IKRetargeterToolset.AddRetargetOp | Add a new retarget op of the given type to the bottom of the stack.
IKRigEditor.IKRetargeterToolset.AddPropertyOverrideToOp | Add a property override for a specific op within a specific override set.
IKRigEditor.IKRetargeterToolset.AddNewVariable | Adds a new variable to the retargeter's variable container (defaults to float type)
IKRigEditor.IKRetargeterToolset.AddNewRetargetOverrideSet | Add a new override set to store retarget op setting overrides.
IKRigEditor.IKRetargeterToolset.AddDefaultOps | Automatically add basic retargeting operations Adds these ops in the following order: Pelvis Motion, FK Chains, IK Chains, IK Solve and Root Motion If any of these ops are already present, they will not be re-added.
~~~

#### IKRigEditor.IKRetargetOpToolset

~~~text
IKRigEditor.IKRetargetOpToolset.SetWeaponGoalsOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetWeaponGoalsOpBone | Set the bone the op uses for one of its weapon bones.
IKRigEditor.IKRetargetOpToolset.SetStrideWarpingOpSettings | Set the solver settings.
IKRigEditor.IKRetargetOpToolset.SetStretchChainOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetStretchChainOpIKRig | Set the target IK Rig this op stretches the chains of.
IKRigEditor.IKRetargetOpToolset.SetSpeedPlantingOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetScaleSourceOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetScaleGoalsOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetRunIKRigOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetRunIKRigOpIKRig | Set the target IK Rig this op runs.
IKRigEditor.IKRetargetOpToolset.SetRootMotionOpTargetRootBone | Set the root bone for the target.
IKRigEditor.IKRetargetOpToolset.SetRootMotionOpTargetPelvisBone | Set the pelvis bone for the target.
IKRigEditor.IKRetargetOpToolset.SetRootMotionOpSourceRootBone | Set the root bone for the source.
IKRigEditor.IKRetargetOpToolset.SetRootMotionOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetRetargetPoseOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetPinBoneOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetPinBoneOpBonePair | Add a pair of bones to copy animation between.
IKRigEditor.IKRetargetOpToolset.SetPelvisMotionOpTargetPelvisBone | Set the pelvis bone for the target.
IKRigEditor.IKRetargetOpToolset.SetPelvisMotionOpSourcePelvisBone | Set the pelvis bone for the source.
IKRigEditor.IKRetargetOpToolset.SetPelvisMotionOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetOffsetGoalsOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetIKChainsOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetFloorConstraintOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetFKChainsOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetFilterBoneOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetCurveRemapOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetCopyBasePoseOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetCopyBasePoseOpCopyFromStart | Set the name of the bone to use as the "Copy From Start" in the op
IKRigEditor.IKRetargetOpToolset.SetBlendToSourceOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetAlignPoleVectorOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.SetAlignPoleVectorOpIKRig | Set the target IK Rig whose chains this op aligns the pole vectors of.
IKRigEditor.IKRetargetOpToolset.SetAdditivePoseOpSettings | Set the op settings. Input is a custom struct type for this op.
IKRigEditor.IKRetargetOpToolset.ResetCopyBasePoseOpBonesToExclude | Reset the array of Bones to Exclude
IKRigEditor.IKRetargetOpToolset.RemovePinBoneOpBonePair | Remove the bone pair that copies animation to a bone (the first one, if the list has more than one for that bone).
IKRigEditor.IKRetargetOpToolset.RemoveFilterBoneOpBoneToFilter | Remove a target bone so it is no longer filtered (the first entry for it, if the list has more than one).
IKRigEditor.IKRetargetOpToolset.GetWeaponGoalsOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetWeaponGoalsOpBone | Get the bone the op uses for one of its weapon bones. Raises a script error, and returns None, if InWeaponBone is not one of the bones (Count).
IKRigEditor.IKRetargetOpToolset.GetStrideWarpingOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetStretchChainOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetSpeedPlantingOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetScaleSourceOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetScaleGoalsOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetRunIKRigOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetRootMotionOpTargetRootBone | Get the root bone for the target.
IKRigEditor.IKRetargetOpToolset.GetRootMotionOpTargetPelvisBone | Get the pelvis bone for the target.
IKRigEditor.IKRetargetOpToolset.GetRootMotionOpSourceRootBone | Get the root bone for the source.
IKRigEditor.IKRetargetOpToolset.GetRootMotionOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetRetargetPoseOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetPinBoneOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetPinBoneOpAllBonePairs | Get all the bone pairs currently stored in the op.
IKRigEditor.IKRetargetOpToolset.GetPelvisMotionOpTargetPelvisBone | Get the pelvis bone for the target.
IKRigEditor.IKRetargetOpToolset.GetPelvisMotionOpSourcePelvisBone | Get the pelvis bone for the source.
IKRigEditor.IKRetargetOpToolset.GetPelvisMotionOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetOffsetGoalsOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetIKChainsOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetFloorConstraintOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetFKChainsOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetFilterBoneOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetFilterBoneOpAllBonesToFilter | Get all the bones currently stored in the op.
IKRigEditor.IKRetargetOpToolset.GetCurveRemapOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetCopyBasePoseOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetCopyBasePoseOpCopyFromStart | Get the name of the bone to use as the "Copy From Start" in the op
IKRigEditor.IKRetargetOpToolset.GetCopyBasePoseOpBonesToExclude | Get an array of all the excluded bones.
IKRigEditor.IKRetargetOpToolset.GetBlendToSourceOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetAlignPoleVectorOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.GetAdditivePoseOpSettings | Get the current op settings as a struct.
IKRigEditor.IKRetargetOpToolset.ClearPinBoneOpAllBonePairs | Clear all the bone pairs
IKRigEditor.IKRetargetOpToolset.ClearFilterBoneOpBonesToFilter | Clear all the bones
IKRigEditor.IKRetargetOpToolset.AddFilterBoneOpBoneToFilter | Add a target bone to filter.
IKRigEditor.IKRetargetOpToolset.AddCopyBasePoseOpBoneToExclude | Add a bone to the "BonesToExclude" array
~~~

#### IKRigEditor.IKRetargetEvaluationToolset

~~~text
IKRigEditor.IKRetargetEvaluationToolset.SolveIKRig | Solve an IK Rig on a pose with the given goals, and return the solved pose.
IKRigEditor.IKRetargetEvaluationToolset.RunBatchRetargetWithResults | Run a batch animation retarget like RunBatchRetarget, and return what happened to each asset instead of only the new ones.
IKRigEditor.IKRetargetEvaluationToolset.RunBatchRetargetAsync | Run a batch animation retarget like UIKRetargetBatchOperation::RunBatchRetargetWithResults, without blocking the editor, and return a result to await (in Python, await it in an async function, or poll is_complete) whose value is the result for each asset, as RunBatchRetargetWithResults returns them.
IKRigEditor.IKRetargetEvaluationToolset.RetargetPose | Retarget a single pose from the source mesh to the target mesh with the given retargeter, and return the target pose.
IKRigEditor.IKRetargetEvaluationToolset.RetargetFrames | Retarget a range of frames of an animation with the given retargeter, exactly as the batch retarget does, and return the target pose of each.
IKRigEditor.IKRetargetEvaluationToolset.RetargetFrame | Retarget one frame of an animation with the given retargeter, exactly as the batch retarget does, and return the target pose.
IKRigEditor.IKRetargetEvaluationToolset.GetRetargeterUnsettableFields | List the settings of InRetargeter that the script GenerateRetargeterPythonCommands makes cannot set, each as "<property path>: <reason>" (the same settings the script names in comments).
IKRigEditor.IKRetargetEvaluationToolset.GetIKRigUnsettableFields | List the settings of InIKRig that the script GenerateIKRigPythonCommands makes cannot set, each as "<property path>: <reason>" (the same settings the script names in comments).
IKRigEditor.IKRetargetEvaluationToolset.GenerateRetargeterPythonCommands | Generate a Python script that creates a new IK Retargeter and rebuilds InRetargeter into it through the IK Retargeter controller and its op controllers: source and target IK Rigs and preview meshes, the asset's other editable properties that differ from their defaults, retarget poses (root offset and bone rotation offsets) and the current poses, the op stack in order (type, name, parent, IK Rig and settings), the chain mapping of each op, variables (type and default value) and override sets (parent, active by default, property overrides, their values and bindings).
IKRigEditor.IKRetargetEvaluationToolset.GenerateIKRigPythonCommands | Generate a Python script that creates a new IK Rig and rebuilds InIKRig into it through the IK Rig controller and its solver controllers: preview mesh, excluded bones, retarget root and root motion bone, goals and their settings, solvers (type, start and end bone, connected goals, settings, goal settings and bone settings, enabled), retarget chains, and the asset's other editable properties that differ from their defaults.
IKRigEditor.IKRetargetEvaluationToolset.CompareRetargeters | Compare two IK Retargeters property by property (IK Rigs, preview meshes, retarget poses, ops with their settings, profiles, override sets, variables and the other properties), and list each difference as "<property path>: <value in InRetargeter> | <value in InOtherRetargeter>".
IKRigEditor.IKRetargetEvaluationToolset.CompareIKRigs | Compare two IK Rigs property by property (skeleton, goals, solvers with their settings, retarget definition and the other properties), and list each difference as "<property path>: <value in InIKRig> | <value in InOtherIKRig>".
IKRigEditor.IKRetargetEvaluationToolset.AutoGenerateRetargetAssets | Set up an IK Rig for each mesh and an IK Retargeter between them, as the Retarget Animations window's Auto Generate Retargeter does, in assets the caller made: create them with AssetTools.create_asset (IKRigDefinitionFactory, IKRetargetFactory) to save them with EditorAssetLibrary, or with unreal.new_object to keep them in memory, for RunBatchRetarget.
~~~

#### AutomationTestToolset.AutomationTestToolset

~~~text
AutomationTestToolset.AutomationTestToolset.StopTests | Stop all currently running tests. Requires DiscoverTests() to have completed. If a RunTests async result is pending, it will be completed with an error.
AutomationTestToolset.AutomationTestToolset.RunTestsByFilter | Run automation tests selected by a filter expression.
AutomationTestToolset.AutomationTestToolset.RunTests | Run a set of automation tests by name.
AutomationTestToolset.AutomationTestToolset.ListTests | List available automation tests. Requires DiscoverTests() to have completed.
AutomationTestToolset.AutomationTestToolset.GetTestStatus | Get a lightweight status snapshot of the automation controller. Requires DiscoverTests() to have completed.
AutomationTestToolset.AutomationTestToolset.GetTestResults | Get detailed results for the current or most recent test run. Requires DiscoverTests() to have completed.
AutomationTestToolset.AutomationTestToolset.DiscoverTests | Initialize automation worker discovery and load the test list.
~~~

#### FileSystemToolset.FileSystemToolset

~~~text
FileSystemToolset.FileSystemToolset.WriteTextFile | Writes a complete UTF-8 text file and creates missing parent directories. Existing read-only files are checked out through source control before replacement.
FileSystemToolset.FileSystemToolset.ResolvePath | Resolves a native path, Unreal virtual-content path, or plugin path that the plugin manager finds to an absolute native path.
FileSystemToolset.FileSystemToolset.ReadTextFile | Reads lines or fragments without line numbers, budgeting the complete JSON response for EDA.
FileSystemToolset.FileSystemToolset.ListDirectory | Lists a range from the immediate contents of a directory. Directories with more than 100000 immediate entries are rejected before filtering or range selection.
FileSystemToolset.FileSystemToolset.EditTextByLineRange | Edits an inclusive range of one-based lines.
FileSystemToolset.FileSystemToolset.EditTextByAnchor | Edits the unique occurrence of a piece of text.
FileSystemToolset.FileSystemToolset.DownloadUrl | Downloads an HTTPS URL to a file.
FileSystemToolset.FileSystemToolset.DeleteFile | Deletes one file. Directories are rejected. Recursive deletion is unavailable. Source-controlled files are marked for deletion when source control is available.
FileSystemToolset.FileSystemToolset.CreateDirectory | Creates a directory and any missing parents. A directory that already exists is a success.
~~~

#### EditorToolset.MaterialToolset

~~~text
EditorToolset.MaterialToolset.RenameParameterGroup | Renames a parameter group across all parameter expressions in a Material or MaterialFunction.
EditorToolset.MaterialToolset.Recompile | Recompiles a Material or MaterialFunction after edits.
EditorToolset.MaterialToolset.ListParameterGroups | Returns the unique parameter group names defined in a Material or MaterialFunction.
EditorToolset.MaterialToolset.ListExpressionClasses | Returns MaterialExpression subclasses valid for the given context.
EditorToolset.MaterialToolset.LayoutExpressions | Automatically arranges all expression nodes in a Material or MaterialFunction graph.
EditorToolset.MaterialToolset.GetStatistics | Returns compiled shader statistics for a Material or MaterialInstance on the current shader platform: instruction counts, texture-sample counts, and sampler usage.
EditorToolset.MaterialToolset.GetReferencingMaterials | Returns asset data for all Materials that reference this MaterialFunction.
EditorToolset.MaterialToolset.GetPropertyInput | Returns the expression and output pin feeding a material output property.
EditorToolset.MaterialToolset.GetExpressions | Returns all expression nodes in a Material or MaterialFunction graph.
EditorToolset.MaterialToolset.GetExpressionOutputNames | Returns the names of all output pins on a material expression node.
EditorToolset.MaterialToolset.GetExpressionInputs | Returns the current wiring of each input pin on a material expression.
EditorToolset.MaterialToolset.GetExpressionInputNames | Returns the names of all input pins on a material expression node.
EditorToolset.MaterialToolset.DisconnectFromOutput | Disconnects the expression currently connected to a material output property.
EditorToolset.MaterialToolset.DisconnectExpressions | Disconnects the input pin of an expression node, removing whatever is connected to it.
EditorToolset.MaterialToolset.DiffMaterial | Returns a human-readable text diff between two Material assets.
EditorToolset.MaterialToolset.DiffFunction | Returns a human-readable text diff between two MaterialFunction assets.
EditorToolset.MaterialToolset.DeleteUnusedExpressions | Deletes all expression nodes not connected to any material output.
EditorToolset.MaterialToolset.DeleteParameterGroup | Removes a parameter group, ungrouping all parameters that belong to it.
EditorToolset.MaterialToolset.DeleteExpression | Removes an expression node from a Material or MaterialFunction graph.
EditorToolset.MaterialToolset.CreateParameterCollection | Creates a new empty MaterialParameterCollection (MPC) asset.
EditorToolset.MaterialToolset.CreateMaterial | Creates a new empty Material asset.
EditorToolset.MaterialToolset.CreateFunction | Creates a new empty MaterialFunction asset.
EditorToolset.MaterialToolset.ConnectToOutput | Connects an expression node's output to one of the material's output properties.
EditorToolset.MaterialToolset.ConnectExpressions | Connects an expression node's output pin to another expression node's input pin.
EditorToolset.MaterialToolset.AddExpression | Adds a new expression node to a Material or MaterialFunction graph.
~~~

#### MediaToolset.MediaToolset

~~~text
MediaToolset.MediaToolset.SkimVideo | Samples midpoint-spaced frames over the video's known duration. Windows only.
MediaToolset.MediaToolset.SampleFrames | Samples midpoint-spaced frames in a time range. Windows only.
MediaToolset.MediaToolset.ReadImageFile | Reads up to 64 MiB of encoded PNG, JPEG, GIF, BMP, or WebP data without re-encoding.
MediaToolset.MediaToolset.GetVideoInfo | Reads container metadata. Windows Media Foundation is required.
~~~

#### LiveCodingToolset.LiveCodingToolset

~~~text
LiveCodingToolset.LiveCodingToolset.IsLiveCodingReady | Poll before calling CompileLiveCoding to avoid blocking on the Broker's initial module load.
LiveCodingToolset.LiveCodingToolset.EnableLiveCoding | Call before CompileLiveCoding on a session launched with Live Coding off; starts the Broker/Agent.
LiveCodingToolset.LiveCodingToolset.CompileLiveCoding | Triggers a Live Coding compile and returns a pending result that resolves once the compile finishes. Live Coding must be enabled in Editor Preferences.
~~~

#### NiagaraToolsets.NiagaraToolset_System

~~~text
NiagaraToolsets.NiagaraToolset_System.SetSystemData | Sets property values on a Niagara System. Applies new values to system-level properties based on the provided data structure.
NiagaraToolsets.NiagaraToolset_System.SetStackInputData | Sets the value of a stack module input and returns the resulting stored value. Updates the value and configuration for a specific module input parameter.
NiagaraToolsets.NiagaraToolset_System.SetRendererData | Sets property values on a Niagara Renderer.
NiagaraToolsets.NiagaraToolset_System.SetModuleEnabled | Sets whether a module is enabled. Disabled modules remain in the stack but don't execute. Current state is visible in module topology.
NiagaraToolsets.NiagaraToolset_System.SetEmitterData | Sets property values on a Niagara Emitter. Applies new values to emitter-level properties based on the provided data structure.
NiagaraToolsets.NiagaraToolset_System.RemoveUserVariables | Removes user variables from a system. Deletes the specified user variables from the system's user parameter collection.
NiagaraToolsets.NiagaraToolset_System.RemoveSetParameterEntry | Removes a parameter from an existing SetParameters module by name.
NiagaraToolsets.NiagaraToolset_System.RemoveRenderer | Removes a renderer from an emitter. Deletes the specified renderer from the emitter's renderer list.
NiagaraToolsets.NiagaraToolset_System.RemoveModule | Removes a module from a script stack. Deletes the specified module and all its inputs from the script's execution stack.
NiagaraToolsets.NiagaraToolset_System.RemoveEmitter | Removes an emitter from a system. Deletes the specified emitter and all its associated scripts, modules, and renderers.
NiagaraToolsets.NiagaraToolset_System.GetUserVariables | Returns all user variables defined on the system. User variables are parameters exposed for external control and can be overridden per component instance.
NiagaraToolsets.NiagaraToolset_System.GetSystemSummary | Returns lightweight system metadata: name, user variables, and one summary entry per emitter.
NiagaraToolsets.NiagaraToolset_System.GetSystemSchema | Returns property schema for Niagara System. Describes all available properties and their types that can be set on a Niagara System.
NiagaraToolsets.NiagaraToolset_System.GetSystemDependencies | Returns the four Used* sets (renderers, data interfaces, modules, dynamic inputs) gathered across all emitters and system scripts.
NiagaraToolsets.NiagaraToolset_System.GetSystemData | Returns system property values. Retrieves the current values of all configurable system-level properties.
NiagaraToolsets.NiagaraToolset_System.GetSystemCompileState | Returns the current compile state of a Niagara System: aggregate status, per-script compile events, and summary flags.
NiagaraToolsets.NiagaraToolset_System.GetStackIssues | Returns all stack issues (errors, warnings, info) from the Niagara module stack, including dismissed ones.
NiagaraToolsets.NiagaraToolset_System.GetStackInputTopology | Returns stack input topology: name, type, visibility, editability.
NiagaraToolsets.NiagaraToolset_System.GetStackInputSchema | Returns schema for a single module input in the stack. Describes the type, metadata, and configuration options for a specific input parameter.
NiagaraToolsets.NiagaraToolset_System.GetStackInputData | Returns the value of a stack module input. Retrieves the current value and configuration for a specific module input parameter.
NiagaraToolsets.NiagaraToolset_System.GetScriptStackTopology | Returns script stack topology: all modules and their inputs in execution order. All fields always populated.
NiagaraToolsets.NiagaraToolset_System.GetScriptStackInputValues | Returns all resolved input values for every module in the given script stack. One FNiagaraExt_ModuleInputValues entry per module.
NiagaraToolsets.NiagaraToolset_System.GetRendererSchema | Returns property schema for a specific Renderer class. Describes all available properties and their types for the given renderer type.
NiagaraToolsets.NiagaraToolset_System.GetRendererData | Returns renderer property values. Retrieves the current values of all configurable renderer properties.
NiagaraToolsets.NiagaraToolset_System.GetModuleTopology | Returns module topology: metadata and all inputs (name/type/visibility only, no values). All fields always populated.
NiagaraToolsets.NiagaraToolset_System.GetModuleSchemaFromAsset | Returns schema for a module asset. Standalone function that doesn't require a system context - useful for browsing available modules.
NiagaraToolsets.NiagaraToolset_System.GetModuleSchema | Returns schema for a module and all its inputs. Call this after seeing a module in topology to understand what inputs it exposes.
NiagaraToolsets.NiagaraToolset_System.GetModuleInputValues | Returns resolved input values for a single module. Use when you need values for one specific module without walking the whole emitter.
NiagaraToolsets.NiagaraToolset_System.GetEmitterTopology | Returns full emitter topology: four script stacks with all modules and inputs, renderer references.
NiagaraToolsets.NiagaraToolset_System.GetEmitterSummary | Returns lightweight emitter metadata: name, enabled state, sim target, renderer classes.
NiagaraToolsets.NiagaraToolset_System.GetEmitterSchema | Returns property schema for Niagara Emitter. Describes all available properties and their types that can be set on a Niagara Emitter.
NiagaraToolsets.NiagaraToolset_System.GetEmitterInputValues | Returns all resolved input values for every module across all four emitter script stacks.
NiagaraToolsets.NiagaraToolset_System.GetEmitterData | Returns emitter property values as a single JSON-string blob in PropertyValues.
NiagaraToolsets.NiagaraToolset_System.GetDynamicInputSchemaFromAsset | Returns schema for a dynamic input asset.
NiagaraToolsets.NiagaraToolset_System.GetDynamicInputSchema | Returns schema for a dynamic input module in the stack. Describes the inputs and configuration for a procedural value generator.
NiagaraToolsets.NiagaraToolset_System.GetDynamicInputChain | Returns the full recursive chain for a dynamic input: topology metadata and resolved values at every level.
NiagaraToolsets.NiagaraToolset_System.GetDataInterfaceSchema | Returns property schema for a specific Data Interface class. Describes all available properties and their types for the given data interface type.
NiagaraToolsets.NiagaraToolset_System.GetAvailableDynamicInputs | Returns all available Dynamic Input Module assets compatible with the given type.
NiagaraToolsets.NiagaraToolset_System.CreateNiagaraSystem | Creates a new Niagara System asset. The new system will be based on the template system, inheriting its configuration and emitters.
NiagaraToolsets.NiagaraToolset_System.ApplyStackIssueFix | Applies a Fix-style stack issue fix identified by IssueId and FixId.
NiagaraToolsets.NiagaraToolset_System.AddUserVariables | Adds or updates user variables on a system. If a variable with the same name already exists, it will be replaced with the new definition.
NiagaraToolsets.NiagaraToolset_System.AddSetParametersModule | Adds a SetParameters module to a script stack.
NiagaraToolsets.NiagaraToolset_System.AddSetParameterEntry | Adds a single parameter to an existing SetParameters module.
NiagaraToolsets.NiagaraToolset_System.AddRenderer | Adds a renderer to an emitter.
NiagaraToolsets.NiagaraToolset_System.AddModule | Adds a module to a script stack.
NiagaraToolsets.NiagaraToolset_System.AddEmitter | Adds an emitter to a Niagara System.
~~~

#### SceneCaptureToolset.SceneCaptureToolset

~~~text
SceneCaptureToolset.SceneCaptureToolset.StopViewportRecording | Stops a recording and completes once its file is finalized. A recording that already ended returns its result.
SceneCaptureToolset.SceneCaptureToolset.StartViewportRecording | Starts recording a viewport to an MP4 as the user sees it and returns at once; StopViewportRecording finishes it.
SceneCaptureToolset.SceneCaptureToolset.RecordViewport | Records a viewport for DurationSeconds, then completes with the finalized file. Canceling the call stops the recording early and keeps the file.
SceneCaptureToolset.SceneCaptureToolset.ListWorlds | Lists Editor, PIE and Game worlds in the engine's world contexts, including non-renderable worlds.
SceneCaptureToolset.SceneCaptureToolset.ListViews | Snapshots actors with active camera components and player camera managers in the given world.
SceneCaptureToolset.SceneCaptureToolset.ListViewportRecordings | Lists this session's viewport recordings, including the active one.
SceneCaptureToolset.SceneCaptureToolset.ListModes | Lists canonical names of modes that can capture in this build and session.
SceneCaptureToolset.SceneCaptureToolset.ListEditorViewports | Lists the open level and asset editor viewports, with ids to pass as Options.ViewportId or to CaptureEditorViewport.
SceneCaptureToolset.SceneCaptureToolset.GetActiveEditorView | Snapshots a level editor viewport's world, camera and clipping planes: ViewportId's, or the active one.
SceneCaptureToolset.SceneCaptureToolset.DescribeMode | Describes a mode's purpose, interpretation, limits, registered sub-modes and default.
SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport | Captures the current Game or PIE viewport as Slate draws it, with UMG and any other UI over the viewport, such as the recording border.
SceneCaptureToolset.SceneCaptureToolset.CaptureEditorViewport | Redraws and captures an editor viewport with its view and post-process state: a level viewport or an asset editor viewport such as the Static Mesh or Skeletal Mesh Editor's.
SceneCaptureToolset.SceneCaptureToolset.CaptureActiveEditorView | Captures the active editor camera offscreen using the requested mode, without changing the viewport.
SceneCaptureToolset.SceneCaptureToolset.Capture | Renders offscreen from the given world and camera using the specified mode.
~~~

#### ShellToolset.ShellToolset

~~~text
ShellToolset.ShellToolset.RunShellCommand | Runs a command through Windows PowerShell.
ShellToolset.ShellToolset.RunProcess | Runs an executable with literal arguments.
ShellToolset.ShellToolset.GetWorkingDirectory | Returns the current tool working directory.
~~~

#### SlateInspectorToolset.SlateInspectorToolset

~~~text
SlateInspectorToolset.SlateInspectorToolset.Windows | List, select, close or resize top-level Slate editor windows.
SlateInspectorToolset.SlateInspectorToolset.WaitFor | Check once whether text is present or absent in the Slate widget tree (substring match); poll to wait.
SlateInspectorToolset.SlateInspectorToolset.Unobserve | Remove an observer by its identifier.
SlateInspectorToolset.SlateInspectorToolset.Type | Type text into a Slate text input widget, focusing it first; use PressKey for keys that are not characters.
SlateInspectorToolset.SlateInspectorToolset.TouchStart | Put a finger down and leave it there; it shares the left mouse button with the cursor, so do not mix it with a held MouseDown.
SlateInspectorToolset.SlateInspectorToolset.TouchMove | Move a finger held by an earlier TouchStart to an absolute screen position.
SlateInspectorToolset.SlateInspectorToolset.TouchEnd | Lift a finger held by an earlier TouchStart at an absolute screen position.
SlateInspectorToolset.SlateInspectorToolset.Snapshot | Capture a Slate UI accessibility snapshot.
SlateInspectorToolset.SlateInspectorToolset.SelectOption | Select an option in a Slate combobox by its text label. Opens the dropdown, finds the matching text, and clicks it.
SlateInspectorToolset.SlateInspectorToolset.Scroll | Scroll the mouse wheel over a Slate widget. Hit-tested like Click; returns false without scrolling if the point is covered, hidden or unarranged.
SlateInspectorToolset.SlateInspectorToolset.Screenshot | Screenshot a Slate widget or an editor window.
SlateInspectorToolset.SlateInspectorToolset.ReleaseHeldInput | Release every button MouseDown still holds, lift every finger TouchStart still holds and release every key KeyDown still holds, returning how many; buttons the user holds are left alone.
SlateInspectorToolset.SlateInspectorToolset.PressKey | Press and release a key on the focused Slate widget; gamepad keys route as controller input for the target user.
SlateInspectorToolset.SlateInspectorToolset.Observe | Register an observer on a widget subtree so its refs are continuously kept up to date (~100ms tick).
SlateInspectorToolset.SlateInspectorToolset.MouseUp | Release a mouse button at the pointer, to its captor or whatever lies under it; safe without a prior MouseDown.
SlateInspectorToolset.SlateInspectorToolset.MouseMoveTo | Move the pointer to a widget's center plus an offset; a held button stays held. Use MouseMove for an absolute position.
SlateInspectorToolset.SlateInspectorToolset.MouseMove | Move the pointer to an absolute screen position; a button held by MouseDown stays held, so MouseDown/MouseMove/MouseUp drags.
SlateInspectorToolset.SlateInspectorToolset.MouseDown | Press a mouse button at a widget's center and leave it held; idempotent for a button this widget already holds.
SlateInspectorToolset.SlateInspectorToolset.ListObservers | List all active observers as a JSON array for debugging.
SlateInspectorToolset.SlateInspectorToolset.LastRefusal | Why the last action tool refused, as JSON {seq, tool, target, reason}; seq is 0 when nothing has refused this session.
SlateInspectorToolset.SlateInspectorToolset.KeyUp | Release a key held by an earlier KeyDown for the same Slate user.
SlateInspectorToolset.SlateInspectorToolset.KeyDown | Press a key and leave it held; pair with KeyUp.
SlateInspectorToolset.SlateInspectorToolset.Hover | Hover over a Slate widget, triggering any hover state or tooltip.
SlateInspectorToolset.SlateInspectorToolset.HitTest | Report whether a widget is reachable by pointer input, without changing anything.
SlateInspectorToolset.SlateInspectorToolset.GetUMGInfo | Resolve a Slate widget ref back to the UMG UWidget that created it (for UMG and PIE UIs).
SlateInspectorToolset.SlateInspectorToolset.Focus | Set Slate keyboard/navigation focus to a widget, e.g. before gamepad navigation in PIE.
SlateInspectorToolset.SlateInspectorToolset.FillForm | Fill multiple Slate form fields at once.
SlateInspectorToolset.SlateInspectorToolset.Drag | Drag from one Slate widget to another (mouse down, stepped move, release).
SlateInspectorToolset.SlateInspectorToolset.Click | Click a Slate widget identified by its ref.
SlateInspectorToolset.SlateInspectorToolset.AnalogInput | Send an analog axis value along the target user's focus path; 1D axes only, send 0 afterwards to release.
~~~

#### state_tree_toolset.state_tree.StateTreeToolset

~~~text
state_tree_toolset.state_tree.StateTreeToolset.get_extension | Returns the first editor-data extension of the requested type, or None.
state_tree_toolset.state_tree.StateTreeToolset.remove_evaluator | Removes an evaluator by ID.
state_tree_toolset.state_tree.StateTreeToolset.move_evaluator | Moves an evaluator to a specific index in the asset's evaluator list.
state_tree_toolset.state_tree.StateTreeToolset.add_blueprint_evaluator | Adds a Blueprint-based evaluator to the asset. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.add_evaluator | Adds a struct-based evaluator to the asset. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.remove_global_task | Removes a global task by ID.
state_tree_toolset.state_tree.StateTreeToolset.move_global_task | Moves a global task to a specific index in the asset's global-task list.
state_tree_toolset.state_tree.StateTreeToolset.add_blueprint_global_task | Adds a Blueprint-based global task to the asset. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.add_global_task | Adds a struct-based global task to the asset. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.remove_consideration | Removes a consideration from a state by ID.
state_tree_toolset.state_tree.StateTreeToolset.move_consideration | Moves a consideration to a specific index in the state's consideration list.
state_tree_toolset.state_tree.StateTreeToolset.add_blueprint_consideration | Adds a Blueprint-based utility consideration to a state. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.add_consideration | Adds a struct-based utility consideration to a state. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.remove_enter_condition | Removes an enter condition from a state by ID.
state_tree_toolset.state_tree.StateTreeToolset.move_enter_condition | Moves an enter condition to a specific index in the state's enter-condition list.
state_tree_toolset.state_tree.StateTreeToolset.add_blueprint_enter_condition | Adds a Blueprint-based enter condition to a state. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.add_enter_condition | Adds a struct-based enter condition to a state. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.remove_task | Removes a task from a state by ID.
state_tree_toolset.state_tree.StateTreeToolset.move_task | Moves a task to a specific index in the state's task list.
state_tree_toolset.state_tree.StateTreeToolset.add_blueprint_task | Adds a Blueprint-based task to a state. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.add_task | Adds a struct-based task to a state. Returns the new node's ID.
state_tree_toolset.state_tree.StateTreeToolset.remove_child_state | Removes a child state from its parent.
state_tree_toolset.state_tree.StateTreeToolset.move_child_state | Moves a child state to a specific index in its parent's children list.
state_tree_toolset.state_tree.StateTreeToolset.add_child_state | Adds a new child state under the given parent state.
state_tree_toolset.state_tree.StateTreeToolset.remove_sub_tree | Removes a subtree from the asset.
state_tree_toolset.state_tree.StateTreeToolset.move_sub_tree | Moves an existing subtree to a specific index in the subtree list.
state_tree_toolset.state_tree.StateTreeToolset.add_sub_tree | Adds a new top-level subtree to the asset.
state_tree_toolset.state_tree.StateTreeToolset.get_node_execution_runtime_object | Returns the node's Execution Runtime UObject.
state_tree_toolset.state_tree.StateTreeToolset.set_node_execution_runtime_data | Sets the node's Execution Runtime struct. The struct types must match.
state_tree_toolset.state_tree.StateTreeToolset.get_node_execution_runtime_data | Returns the node's Execution Runtime struct (per-execution scratch data).
state_tree_toolset.state_tree.StateTreeToolset.get_node_instance_object | Returns the node's Instance UObject (per-state-tree-instance data, UObject-typed).
state_tree_toolset.state_tree.StateTreeToolset.set_node_instance_data | Sets the node's Instance struct. The struct types must match.
state_tree_toolset.state_tree.StateTreeToolset.get_node_instance_data | Returns the node's Instance struct (per-state-tree-instance data, struct-typed).
state_tree_toolset.state_tree.StateTreeToolset.set_node_template_data | Sets the node's Template struct. The struct types must match.
state_tree_toolset.state_tree.StateTreeToolset.get_node_template_data | Returns the node's Template struct (the type-defining, shared data).
state_tree_toolset.state_tree.StateTreeToolset.get_node_description | Returns a human-readable description of an editor node.
state_tree_toolset.state_tree.StateTreeToolset.get_evaluators | Returns the global evaluators.
state_tree_toolset.state_tree.StateTreeToolset.get_global_tasks | Returns the global tasks (running across all states).
state_tree_toolset.state_tree.StateTreeToolset.get_transitions | Returns the outgoing transitions on a state.
state_tree_toolset.state_tree.StateTreeToolset.get_considerations | Returns the utility considerations on a state.
state_tree_toolset.state_tree.StateTreeToolset.get_enter_conditions | Returns the enter conditions on a state.
state_tree_toolset.state_tree.StateTreeToolset.get_tasks | Returns the tasks on a state.
state_tree_toolset.state_tree.StateTreeToolset.get_children | Returns the immediate child states of a state.
state_tree_toolset.state_tree.StateTreeToolset.get_all_states | Returns every state in the tree (root + descendants), in hierarchy order.
state_tree_toolset.state_tree.StateTreeToolset.get_root_states | Returns the top-level (root) states of the asset.
state_tree_toolset.state_tree.StateTreeToolset.get_editor_data | Returns the editor data for the asset.
state_tree_toolset.state_tree.StateTreeToolset.request_ui_refresh | Requests a full refresh of the open StateTree editor (no-op if no editor is open).
state_tree_toolset.state_tree.StateTreeToolset.mark_as_modified | Marks the asset as dirty so a recompile and UI refresh happen on the next tick.
state_tree_toolset.state_tree.StateTreeToolset.compile | Compiles a StateTree. Returns whether it succeeded and the compiler's messages.
~~~

#### editor_toolset.toolsets.python_scripting.PythonScriptingTools

~~~text
editor_toolset.toolsets.python_scripting.PythonScriptingTools.get_symbol | Returns the documentation of a registered tool, or of a type, function, method, or property in the `unreal` Python API.
editor_toolset.toolsets.python_scripting.PythonScriptingTools.search_symbols | Searches the registered tools and the `unreal` Python API for types, functions, methods, and properties.
editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python | Runs a Python script in the editor's interpreter on the game thread.
editor_toolset.toolsets.python_scripting.PythonScriptingTools.read_me | Usage instructions for execute_python. Call this once per conversation before using execute_python.
~~~

## F. Codex

codex --version returned codex-cli 0.177.4. The current session turn_context reports gpt-6.3-astra, medium reasoning, danger-full-access sandbox mode and on-request approvals.

Each probe had a 120-second limit. All returned the single word ok with exit 0. Their CLI headers showed read-only, on-request and ultra reasoning.

~~~text
codex exec --skip-git-repo-check -s read-only -m <name> "Reply with the single word ok"
gpt-6.3-astra   ok
gpt-6.2-sol     ok
gpt-6.1-terra   ok
gpt-6-luna      ok
~~~

codex exec --help mentions model_reasoning_effort without enumerating values. docs/method/agent_tooling.md lists low, medium, high, xhigh, max and ultra as examples. Support for each value on each model was not tested.

## G. Git setup

.git was absent. git init -b main initialized the local repository. git lfs install --local initialized LFS and updated local hooks. Git identity was already configured. No identity, remote or .gitignore changes. git remote printed nothing. git check-attr filter returned lfs for all five requested extensions.

The initial commit included 37 files from the requested paths. Before creating this report, git status --short showed only .vsconfig and agent_jobs/done/ as untracked. Both remain outside the requested staging list.

git status --short | Select-Object -First 30 and git log --oneline -3 after the initial commit and before staging this report
~~~text
?? .vsconfig
?? agent_jobs/done/
?? docs/method/PC_PREFLIGHT.md
5336b91 Initial commit: blank UE 5.9 project, docs, agent runner
~~~

## H. Report

This inventory and the dated build log entry form the second commit. No editor changes, video capture, proxy installation or system configuration changes were made.

### Surprises and problems

- Python resolved to the Microsoft Store alias. py, pip, CMake, Ninja and ffmpeg were missing from PATH. Camera modes remain unknown. Image class returned no devices.
- WSL2 had only docker-desktop. WSL1 was unavailable.
- No nvcc, CUDA_PATH or obvious TensorRT installation. WDDM omitted per-process memory figures.
- The proxy README and binary were missing. Direct MCP discovery succeeded after session initialization. The live count was 120 toolsets versus 32 in the earlier project notes. No dedicated Live Link tools appeared. Thirteen Deformer Graph tools lacked descriptions.
- Git warned about future LF to CRLF conversion. The two untracked paths were left untouched.
