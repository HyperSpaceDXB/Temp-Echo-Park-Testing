"""Build the four labelled comparison grids with the project's portable ffmpeg."""
import json
import subprocess

from measure import BASE, FINAL, CLIPS

BIN = BASE/'_tools/ffmpeg/bin'
FFMPEG = BIN/'ffmpeg.exe'
FFPROBE = BIN/'ffprobe.exe'
CARDS = [
    ('fab','fab-s','FAB-S  /  TRT'), ('fab','fab-l','FAB-L  /  TRT'),
    ('instanthmr','medium','InstantHMR  /  medium'),
    ('instanthmr','medium-commercial','InstantHMR  /  medium-commercial'),
    ('maxine','legacy34','Maxine  /  legacy34'), ('maxine','bpe-contact','Maxine  /  BPE  +119f'),
    ('multihmr2','mhmr2-512','Multi-HMR 2  /  512'), ('gemx','gemx-body','GEM-X  /  body'),
    ('rtmw3d','rtmw3d-x','RTMW3D-X'), ('rtmw3d','rtmw-x-2d','RTMW-X  /  2D'),
    ('sam3dbody','sam3dbody','SAM 3D Body  /  saved'),
]
STILLS = dict(c1_solo=280, c2_duo=110, c3_group=98, c4_hard=229)
FONT = "fontfile='C\\:/Windows/Fonts/segoeuib.ttf'"


def title(text,x,y,size=21,color='white'):
    return f"drawtext={FONT}:text='{text}':fontsize={size}:fontcolor={color}:x={x}:y={y}"


def build(clip):
    args = [FFMPEG,'-hide_banner','-loglevel','error','-y','-filter_complex_threads','4']
    chains = []
    fps = '24000/1001' if CLIPS[clip]==288 else '30'
    ticks = '1001/24000' if CLIPS[clip]==288 else '1/30'
    for i,(name,v,label) in enumerate(CARDS):
        root = BASE/name/'out' if name=='sam3dbody' else FINAL/name
        directory = root/v/clip
        metrics = json.loads((directory/'metrics.json').read_text())
        assert metrics['frames']==CLIPS[clip]
        args.extend(['-threads','2','-i',directory/'overlay.mp4'])
        speed = metrics['fps_end_to_end']
        rate = f'{speed:.2f} fps' if speed<1 else f'{speed:.1f} fps'
        tint = '0x69E6D5' if i<9 else '0xFFC66C'
        chains.append(f'[{i}:v]settb=expr={ticks},setpts=N,scale=640:360:flags=lanczos,setsar=1,'
                      'pad=640:400:0:40:color=0x101D2D,'+title(label,15,9)+','+
                      title(rate,'w-tw-16',9,21,tint)+f'[v{i}]')
    # A common frame counter lets a viewer return to the same JSONL record.
    panel = [f'color=c=0x101D2D:s=640x400:r={fps}',f'settb=expr={ticks}','setpts=N','setsar=1',
             title('ECHO PARK     /     09',40,34,22,'0x69E6D5'),
             title(clip.replace('_','  /  ').upper(),40,88,46),
             title(r'Frame  %{n}',40,155,32,'0xFFC66C'),
             title('Playback at source speed',40,235,24),
             title('Labels show warmed processing rates',40,278,22,'0xBAD1E7'),
             title('Poses aligned to their input frames',40,317,22,'0xBAD1E7')]
    chains.append(','.join(panel)+'[v11]')
    chains.append(''.join(f'[v{i}]' for i in range(12))+
                  'xstack=inputs=12:grid=4x3:shortest=1,format=yuv420p[grid]')
    path = FINAL/f'grid_{clip}.mp4'
    args.extend(['-filter_complex',';'.join(chains),'-map','[grid]','-an','-r',fps,
                 '-frames:v',str(CLIPS[clip]),'-c:v','libx264','-threads','6','-crf','17',
                 '-preset','veryfast','-movflags','+faststart',path])
    subprocess.run(args,check=True)
    image = BASE/'results/stills'/f'grid_{clip}.jpg'
    subprocess.run([FFMPEG,'-v','error','-y','-i',path,'-vf',f"select=eq(n\\,{STILLS[clip]})",
                    '-frames:v','1','-q:v','2',image],check=True)
    info = json.loads(subprocess.check_output([FFPROBE,'-v','error','-count_frames',
            '-show_entries','stream=width,height,avg_frame_rate,nb_read_frames','-of','json',path]))
    stream = info['streams'][0]
    assert int(stream['nb_read_frames']) == CLIPS[clip] and image.stat().st_size>0
    assert (stream['width'],stream['height'])==(2560,1200)
    print(clip,stream,image.name,flush=True)


if __name__=='__main__':
    for clip in CLIPS:
        build(clip)
