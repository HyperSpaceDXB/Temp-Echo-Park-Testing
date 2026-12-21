# MHR bake-off summary

The released MHR v1.0.1 rig has **127 joints**, including a ball / toe-base joint per foot. There is no dedicated heel or toe-tip joint. From each hip the main chain is upper leg, lower leg, foot, talocrural, subtalar, transversetarsal and ball. The thigh and shin carry five and four twist children respectively. The ankle sits 7.39 cm above the nominal floor, while the ball pivot is 2.08 cm above it.

The zero-input body is an **A-pose**, with upper arms about 48° below horizontal. Coordinates use right-handed XYZ centimetres, with +Y up, +Z toward the model's face and +X toward its anatomical left. The long axis of the upper arm, forearm, thigh and shin is local +X on the left and local -X on the right. The moving pelvis is `root` at (0, 92.399, 0) cm, beneath `body_world`.

All seven FBXs agree with TorchScript on the joint names, named parent hierarchy and rest transforms. Their node enumeration differs from the TorchScript index order. Each FBX carries a conventional linearly skinned mesh and 117 blendshape channels. The LODs range from 73,639 to 595 control points. The CPU TorchScript model uses LOD1, a point-for-point match to the 18,439-point FBX. Unreal import remains untested.

The 204-value model vector mixes local Euler rotation controls, root translation and flexible size controls, followed by 68 skeletal scaling controls. Of those 68, 65 write joint offsets, two write wrist log2 scales and one writes knee rotation. The 45 identity coefficients move the mesh independently of the bones. All 90 identity perturbations left the skeleton state unchanged.

[Full evidence, license excerpts and parameter map](samples/MHR_RIG.md) · [Machine-readable joint list and rest transforms](samples/mhr_joints.json)
