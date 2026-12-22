"""Export or verify a self-contained Forbidden City coaster scene in Blender 5.3."""

import argparse
import sys
from pathlib import Path

import bpy

CAR = "05 云纹车 · 双座"
CAMERA = "07 第一排 · 连续试乘"
TRACK = "01 双轨与中梁 · 闭环"
NOTES = """御轨飞行 · 紫禁城
按小键盘 0 切到前排相机，空格播放。时间线上的 39 个标记可以帮助定位。
第 651 帧左右入座，第 781 帧发车。画面按转场中点切镜。
车辆、摄影机、焦距都有独立关键帧。隐藏的中心线用于查看轨道位置。
大场景预览建议使用实体着色。正式影片另做灯光、叠化、题字、调色和混音。
这里保留可编辑的三维空间与运镜，打开时无需影片文件或音频。
模型和路线为创意演绎。建筑与陈设含推定，不能用于实际工程。
平面 © OpenStreetMap contributors · ODbL · https://www.openstreetmap.org/copyright
天空 Poly Haven · Kloofendal 48d Partly Cloudy · CC0
"""


def arguments():
    cli = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?", help="omit to verify without editing")
    return parser.parse_args(cli)


def load(source):
    bpy.ops.wm.open_mainfile(filepath=str(source.resolve()), load_ui=False, use_scripts=False)
    scene = next(sc for sc in bpy.data.scenes if sc.camera and sc.camera.name == CAMERA)
    if bpy.context.window:
        bpy.context.window.scene = scene
    return scene


def scrub(scene):
    data = bpy.data
    for other in list(data.scenes):
        if other != scene:
            data.scenes.remove(other)
    if scene.sequence_editor:
        scene.sequence_editor_clear()
    for library in (data.sounds, data.movieclips, data.texts):
        for item in list(library):
            library.remove(item)
    data.texts.new("00 御轨飞行 · 使用说明").write(NOTES)
    scene["说明"] = "按小键盘 0 切换相机。前排入座约第 651 帧，发车第 781 帧。"
    scene["精饰"] = "木石、朱漆、织物、金属和琉璃采用程序纹理。题字为风格拟写。"
    scene.render.filepath = "//frames/frame_"
    for image in data.images:
        if image.source != "FILE" or not image.packed_file:
            raise RuntimeError("Unexpected image: " + image.name)
        # Shorter assignments leave the tail of the previous path in fixed buffers.
        image.filepath_raw = '//textures/' + '_' * 400
        image.filepath_raw = '//textures/' + image.name
        for packed in image.packed_files:
            packed.filepath = '//textures/' + '_' * 400
            packed.filepath = image.filepath_raw
    for screen in data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b'//' + b'_' * 400
                    space.params.directory = b'//'
                elif space.type == "VIEW_3D":
                    space.camera = scene.camera
                    space.clip_end = 6600
                    if screen == bpy.context.screen:
                        space.region_3d.view_perspective = "CAMERA"
                        space.shading.type = "SOLID"
                        space.shading.color_type = "MATERIAL"
                        space.overlay.show_overlays = False
    scene.frame_set(1)


def verify(scene):
    data = bpy.data
    paths = bpy.utils.blend_paths(packed=False)
    if paths or data.libraries or data.sounds or data.movieclips or data.fonts:
        raise RuntimeError(f"Unexpected dependencies: {paths}")
    if len(data.scenes) != 1 or scene.sequence_editor:
        raise RuntimeError("Unexpected video editing tracks")
    if set(data.images.keys()) != {"sky.hdr", "atlas.png"}:
        raise RuntimeError("Missing sky or atlas")
    for image in data.images:
        if not image.packed_file or not image.filepath.replace(chr(92), "/").startswith("//textures/"):
            raise RuntimeError(image.name)
        if any(not p.filepath.replace(chr(92), "/").startswith("//textures/") for p in image.packed_files):
            raise RuntimeError("Packed path: " + image.name)
        if not all(image.size):
            raise RuntimeError("Decode failed for " + image.name)
    if scene.frame_end != 7660 or len(scene.timeline_markers) != 39:
        raise RuntimeError("Unexpected timeline")
    if any(obj not in scene.objects for obj in (TRACK, CAMERA, CAR, "候车 · 朱漆宫灯与木月台")):
        raise RuntimeError("Missing coaster objects")
    if len(data.meshes) < 3800 or len(data.lights) < 75:
        raise RuntimeError("Incomplete scene")
    print("Verified", len(data.objects), "objects,", len(data.meshes), "meshes,",
          len(data.lights), "lights,", len(data.images), "packed images,", len(paths),
          "external dependencies,", scene.frame_end, "frames.")


def save(path):
    if path.exists() or path.suffix.lower() != ".blend":
        raise ValueError("Choose a new .blend file")
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()), compress=True,
                               relative_remap=False, check_existing=False)


if __name__ == "__main__":
    args = arguments()
    scene = load(args.source)
    if args.output:
        scrub(scene)
        verify(scene)
        save(args.output)
        scene = load(args.output)
    verify(scene)


