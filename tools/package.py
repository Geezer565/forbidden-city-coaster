"""Create a self-contained, offline edition from the tracked web assets."""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
import argparse
import json

root = Path(__file__).resolve().parents[1]
web = root / 'web'


def check():
    route = (web / 'scripts/route.js').read_text('utf-8').split('=', 1)[1]
    data = json.loads(route.strip().rstrip(';'))
    assert len(data['marks']) == 39 and data['launch'] == 26
    assert abs(data['duration'] - 7660 / 30) < 0.0001
    assert len(list((web / 'panorama').glob('*.webp'))) == 36
    for file in ['ride.html', 'live.css', 'scripts/engine.js', 'scripts/motion.js', 'scripts/live.js',
                 'scripts/sound.js', 'scripts/shaders.js', 'world/sound.m4a', 'world/score.m4a',
                 'world/track.js', 'world/materials.js', 'world/light.js', 'world/path.js',
                 'world/palace.js', 'world/halls.js', 'world/gardens.js', 'index.html', 'ride.css', 'assets/title.ttf', 'assets/MaShanZheng-OFL.txt',
                 'assets/palace.jpg', 'scripts/ride.js', 'scripts/orbit.js', 'media/ride.mp4']:
        assert (web / file).stat().st_size > 0, file
    with (web / 'media/ride.mp4').open('rb') as stream:
        header = stream.read(512)
        assert b'ftyp' in header and b'moov' in header
    print(len(data['marks']), 'chapters, 6 panoramic rooms')


def build(output):
    check()
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, 'w') as bundle:
        for item in sorted(web.rglob('*')):
            if not item.is_file() or item.is_symlink() or item.name.startswith('.'):
                continue
            ext = item.suffix.lower()
            if ext not in {'.m4a', '.mp4', '.jpg', '.webp', '.css', '.html', '.svg', '.js', '.ttf', '.txt'}:
                continue
            compression = ZIP_STORED if ext in {'.jpg', '.webp', '.mp4', '.m4a'} else ZIP_DEFLATED
            bundle.write(item, item.relative_to(web).as_posix(), compression)
        bundle.write(root / 'LICENSE', 'LICENSE', ZIP_DEFLATED)
        bundle.writestr('SOURCES.md', (root / 'SOURCES.md').read_text('utf-8').replace(
            '(scenery/', '(https://github.com/Geezer565/forbidden-city-coaster/blob/main/scenery/'
        ).replace('(web/assets/', '(assets/'), ZIP_DEFLATED)
        bundle.writestr('START.txt', '全部解压后用新版浏览器打开 ride.html 实时试乘，打开 index.html 看影片或全景。保留所有子目录。\n'
                         'Extract all files and open ride.html for the live 3D ride, or index.html for the film. Source and license information:\n'
                         'https://github.com/Geezer565/forbidden-city-coaster\n'
                         '© Geezer565 · GNU GPL v3.0 only (code), CC BY 4.0 (original creative work).\n'
                         'Map data © OpenStreetMap contributors · ODbL. See SOURCES.md for third-party credits.\n')
    with ZipFile(output) as bundle:
        assert bundle.testzip() is None
        assert {'index.html', 'ride.html', 'world/sound.m4a', 'world/score.m4a'} <= set(bundle.namelist())
        print(len(bundle.namelist()), 'entries,', output.stat().st_size, 'bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=root / 'build/forbidden-city-offline.zip')
    args = parser.parse_args()
    build(args.output)
