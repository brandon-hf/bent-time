"""Render the 56-second clip: a short hum, then 0:07.5 to 1:00 of the track."""
import argparse
import os
import shutil
import subprocess as sp
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HUM, START, END, FPS = 3.75, 7.5, 60, 60
FRAMES = round((END - START) * FPS)
BT709 = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
X264 = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-maxrate', '24M', '-bufsize', '48M',
        '-g', '120', *BT709, '-video_track_timescale', '15360']
FFMPEG = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y']


def run(*args):
    sp.run([str(a) for a in args], check=True, cwd=HERE)


def pipe(source, sink):
    with sp.Popen([str(a) for a in source], stdout=sp.PIPE, cwd=HERE) as p:
        sp.run([str(a) for a in sink], stdin=p.stdout, check=True, cwd=HERE)
        if p.wait():
            raise RuntimeError('Render interrupted')


args = argparse.ArgumentParser(description=__doc__)
args.add_argument('track', type=Path, help='full song, with the matching .mid beside it')
args.add_argument('output', type=Path)
args.add_argument('--memo', type=Path, help='hummed recording. Leave it out to skip the intro')
args.add_argument('--memo-start', type=float, default=29.95, help='where the phrase starts, in seconds')
args.add_argument('--size', type=int, default=1080, help='width and height, a multiple of 8')
args = args.parse_args()
track, output = args.track.resolve(), args.output.resolve()
memo = args.memo.resolve() if args.memo else None

shutil.copyfile(track.with_suffix('.mid'), HERE / 'score.mid')
run(*FFMPEG, '-i', track, '-ac', 1, '-ar', 24000, '-f', 'f32le', 'mono.f32')
run(sys.executable, 'score.py')
run(sys.executable, 'type.py')
run('cmd.exe', '/d', '/c', HERE / 'build.cmd')
pipe([HERE / 'bent.exe', args.size, 2, 0, FRAMES, 1, 'clip.bin', 'nv12'],
     [*FFMPEG, '-f', 'rawvideo', '-pixel_format', 'nv12', '-video_size', f'{args.size}x{args.size}',
      '-framerate', FPS, *BT709, '-i', 'pipe:0', '-vf', 'format=yuv420p,setsar=1', *X264, 'main.mp4'])

fade = f'afade=t=in:d=0.001,afade=t=out:st={END - START - .015}:d=0.015'
song = f'atrim={START}:{END},asetpts=PTS-STARTPTS,volume=-1dB,{fade},aformat=sample_rates=48000:channel_layouts=stereo'
finish = ['-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', output]
if memo:
    # Clean up the hum, move it up an octave and level it.
    run(*FFMPEG, '-ss', args.memo_start, '-t', HUM, '-i', memo, '-af',
        'highpass=f=90,afftdn=nr=10,aresample=48000,rubberband=pitch=2:formant=shifted:pitchq=quality,'
        f'apad,atrim=0:{HUM},acompressor=threshold=-24dB:ratio=3:attack=5:release=80:makeup=2,'
        'volume=11dB,alimiter=limit=0.7:level=false,afade=t=in:d=0.03,afade=t=out:st=3.70:d=0.05,'
        'aformat=sample_rates=48000:channel_layouts=stereo', '-c:a', 'pcm_s24le', 'hum.wav')
    shutil.copyfile(Path(os.environ['WINDIR']) / 'Fonts' / 'seguisb.ttf', HERE / 'font.ttf')
    pipe([sys.executable, 'hum_intro.py', 'hum.wav'],
         [*FFMPEG, '-f', 'rawvideo', '-pixel_format', 'rgb24', '-video_size', '1080x1080', '-framerate', FPS,
          '-i', 'pipe:0', '-vf',
          "drawtext=fontfile=font.ttf:text='me humming':fontsize=58:fontcolor=white:x=(w-tw)/2:y=745,"
          f'scale={args.size}:{args.size}:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1',
          *X264, 'intro.mp4'])
    (HERE / 'parts.txt').write_text(f"file 'intro.mp4'\nduration {HUM}\nfile 'main.mp4'\nduration {END - START}\n")
    run(*FFMPEG, '-f', 'concat', '-safe', 0, '-i', 'parts.txt', '-i', 'hum.wav', '-i', track, '-filter_complex',
        f'[1:a]atrim=0:{HUM},asetpts=PTS-STARTPTS[h];[2:a]{song}[m];[h][m]concat=n=2:v=0:a=1[a]',
        '-map', '0:v', '-map', '[a]', *finish)
else:
    run(*FFMPEG, '-i', 'main.mp4', '-i', track, '-filter_complex', f'[1:a]{song}[a]',
        '-map', '0:v', '-map', '[a]', *finish)
print('Finished', output.name)
