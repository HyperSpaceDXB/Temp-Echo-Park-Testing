"""Job 0003. Native FAB setup, no private assets."""
from pathlib import Path
from unittest.mock import patch
import os
import sys
cache = Path(__file__).resolve().parents[1] / '_cache'
os.environ.update(YOLO_CONFIG_DIR=str(cache/'fab_yolo'), YOLO_OFFLINE='True',
                  YOLO_AUTOINSTALL='False', MPLCONFIGDIR=str(cache/'fab_mpl'))
import gc
import torch
from fab import paths, decoder_model
from fab.models.meta_arch import sam3d_body
from fab.predictor import FABPredictor

ROOT = Path(__file__).resolve().parent
torch.set_num_threads(4)


class TeacherDimensions(torch.nn.Module):
    # FABDecoder replaces the teacher with its own StudentBackbone before inference.
    embed_dim = embed_dims = 1280
    patch_size = 16


def configure(variant):
    original = decoder_model.build_fab_decoder
    create = sam3d_body.create_backbone
    load = torch.jit.load
    load_state = decoder_model.FABDecoder.load_state_dict
    checkpoint_load = torch.load

    def read_checkpoint(file, *a, **kw):
        if isinstance(file, (str,Path)) and Path(file).name == 'model.pt':
            kw['mmap'] = True
        return checkpoint_load(file,*a,**kw)

    torch.load = read_checkpoint

    def build(*args, **kwargs):
        # Share the frozen rig between the body and unused hand decoder during loading.
        rig = load(str(paths.sam3d_dir() / 'assets/mhr_model.pt'), map_location='cpu')
        backbone = create if variant == 'fab-h' else lambda *a: TeacherDimensions()
        with patch.object(sam3d_body, 'create_backbone', backbone), patch.object(torch.jit, 'load', return_value=rig):
            if variant == 'fab-h':
                # H keeps the teacher. Avoid the stock temporary second copy on the GPU.
                from fab import load_sam_3d_body
                body, _ = load_sam_3d_body(device='cpu', mhr_path=str(paths.sam3d_dir() / 'assets/mhr_model.pt'),
                                          config_dir=str(paths.sam3d_dir()))
                teacher = body.backbone.to(dtype=torch.bfloat16)
                model = decoder_model.FABDecoder(body, args[1], args[2], False, kwargs['dec_layers'])
                return model.to(kwargs['device']), teacher
            return original(*args, **kwargs)

    def checked(self, state, **kw):
        mismatch = load_state(self, state, **kw)
        missing = [k for k in mismatch.missing_keys if '.mhr.' not in k]
        print('FAB checkpoint missing (excluding external rig)', len(missing), 'unexpected', len(mismatch.unexpected_keys))
        if missing or mismatch.unexpected_keys:
            print('first differences:', missing[:8], mismatch.unexpected_keys[:8])
        return mismatch

    decoder_model.build_fab_decoder = build
    decoder_model.FABDecoder.load_state_dict = checked


def load_model(variant, mode='graph', sample=False):
    configure(variant)
    from fab.precision import GraphBody, compile_body, fast_inference
    from fab.predictor import GraphEngine
    # Assemble on CPU. Avoid paging the unused training and hand modules into WDDM.
    fab = FABPredictor(variant, device='cpu', detector='', fast=False, smpl_fitter='', dense_outputs=True,
                       parts=sample, mask=sample, contact_feats=sample)
    head = fab.model.body.head_pose
    fab.rig_names = list(head.mhr.joint_names_list)
    fab.param_names = list(head.mhr.parameter_names_list)
    head.mhr = None
    fab.model.body.head_pose_hand = fab.model.body.decoder_hand = None
    fab.device, fab.gpu_crop, fab.det_gpu = 'cuda', True, True
    if fab.kin is not None:
        fab.kin.to('cuda')
    if mode == 'trt':
        ck = str(paths.model_file(variant))
        eng,why = fab._engine('auto',ck,True)
        if eng is None:
            raise RuntimeError(why)
        class ByCount(GraphEngine):
            # FAB's original batch selector, but avoid loading the full set on small clips.
            def __call__(self, img, *args):
                size = 5 if len(img) >= 5 else 2 if len(img) >= 2 else 1
                if size > 1 and size not in self.batched:
                    path = fab._engine_path(ck)
                    batch = path.with_name(f'{path.stem}-b{size}.engine')
                    if batch.is_file():
                        self.batched.update(fab._batch_engines([batch], 'auto', ck))
                        print('Loaded TensorRT batch',size)
                return super().__call__(img, *args)

        fab.body_graph = ByCount(eng)
        fab.backend = 'TensorRT'
        print('TensorRT batches:',[1,*fab.body_graph.batched])
    else:
        fast_inference(fab.model)
        for rig in (head.kp_mhr, head.full_mhr):
            rig.corr_w2_csr = rig.corr_w2_csr.to('cuda')
            rig.corr_w2 = None
        fab.model.to('cuda')
        if mode == 'compile':
            compile_body(fab.model)
        if mode in ('graph','compile'):
            fab.body_graph = GraphBody(fab.model)
    det = paths.engines_dir('cuda') / 'detector.engine'
    if not sample and det.exists():
        from fab.predictor import detector_engine_unusable
        why = detector_engine_unusable(det)
        if why:
            raise RuntimeError(why)
        fab._init_detector(str(det))
    else:
        fab._init_detector(str(paths.shared('detector.pt')))
    gc.collect()
    torch.cuda.empty_cache()
    print('Running',variant,mode,'torch allocated MiB',round(torch.cuda.memory_allocated()/2**20))
    return fab


if __name__ == '__main__':
    from fab import trt_build
    if 'export' in sys.argv:
        # SlicesSplit does a full graph search per node on the exported MHR graph.
        import onnxscript.rewriter as rw
        rw._DEFAULT_REWRITE_RULES = tuple(r for r in rw._DEFAULT_REWRITE_RULES if r.name != 'SlicesSplit')
    if 'export' in sys.argv or 'info' in sys.argv:
        configure(sys.argv[sys.argv.index('--model')+1])
    trt_build.main()
