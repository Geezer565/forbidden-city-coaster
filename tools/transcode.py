"""Encode a 720p H.264/AAC browser copy of the complete master."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path


def encode(src, dest, ffmpeg):
    dest.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as work:
        base = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(src),
                '-map', '0:v:0', '-map_metadata', '-1', '-map_chapters', '-1',
                '-vf', 'scale=1280:720:flags=lanczos,format=yuv420p',
                '-c:v', 'libx264', '-preset', 'medium', '-threads', '6',
                '-b:v', '2490k', '-maxrate', '5200k', '-bufsize', '9000k',
                '-colorspace', 'bt709', '-color_trc', 'bt709',
                '-color_primaries', 'bt709', '-g', '45',
                '-passlogfile', str(Path(work) / 'rate')]
        print('Analysing the master', flush=True)
        subprocess.run(base + ['-pass', '1', '-an', '-f', 'null', '-'], check=True)
        print('Encoding the ride', flush=True)
        target = Path(work) / 'web.mp4'
        subprocess.run(base + ['-pass', '2', '-map', '0:a:0', '-c:a', 'aac', '-b:a', '144k',
                               '-metadata', 'title=御轨飞行 · 紫禁城',
                               '-metadata', 'comment=Geezer565 · Map data © OpenStreetMap contributors · ODbL · openstreetmap.org/copyright',
                               '-movflags', '+faststart', str(target)], check=True)
        if target.stat().st_size >= 99 * 1024**2:
            raise ValueError('Reduce the bitrate before checking this copy into Git.')
        target.replace(dest)
        print('OK', dest, dest.stat().st_size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master', type=Path)
    parser.add_argument('--ffmpeg', default=shutil.which('ffmpeg') or 'ffmpeg')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1] / 'web/media/ride.mp4')
    args = parser.parse_args()
    encode(args.master, args.output, args.ffmpeg)

