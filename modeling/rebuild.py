"""Re-key the first-person animation and optionally regenerate the physical rails.

Usage from the project root with Blender 5.3:
    blender -b --factory-startup --python-exit-code 1 -P modeling/rebuild.py -- input.blend output.blend --rails
"""
import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camera
import geometry
import pathway
import standalone as project


def rotation(x, y, z):
    rows = np.stack((x, y, z), axis=2)
    quats = np.array([Matrix(m.tolist()).to_quaternion() for m in rows])
    # Quaternions q and -q denote the same orientation. Keep signs continuous.
    flips = (quats[:-1] * quats[1:]).sum(axis=1) < 0
    quats[1:] *= np.cumprod(np.where(flips, -1, 1))[:, None]
    return quats


def key(owner, **channels):
    owner.animation_data_clear()
    action = bpy.data.actions.new(owner.name + " · 御轨")
    slot = action.slots.new(id_type=owner.id_type, name=owner.name)
    strip = action.layers.new("行程").strips.new(type="KEYFRAME")
    bag = strip.channelbag(slot, ensure=True)
    mode = bpy.types.Keyframe.bl_rna.properties["interpolation"].enum_items["LINEAR"].value
    for path, data in channels.items():
        for axis, values in enumerate(data.T):
            curve = bag.fcurves.new(data_path=path, index=axis)
            points = curve.keyframe_points
            points.add(len(values))
            coords = np.column_stack((np.arange(1, len(values) + 1), values))
            points.foreach_set("co", coords.astype("f").ravel())
            points.foreach_set("interpolation", np.full(len(values), mode, "i4"))
            curve.update()
    animation = owner.animation_data_create()
    animation.action = action
    animation.action_slot = slot


def shot(t):
    k, fade = camera.slate(t)
    return camera.shot(t, k + int(fade > 0.5))


def animation(scene):
    times = np.arange(scene.frame_end + 1) / pathway.fps
    route_time = np.array([camera.clock(t) for t in times])
    distance = pathway.at(route_time)
    track = camera.orient(distance)
    eye = tuple(np.asarray(group) for group in zip(*(shot(t) for t in times)))
    return track, eye


def animate(scene, track, eye):
    position, right, forward, up = track
    location, axis, gaze, vertical, lens = eye
    car = scene.objects[project.CAR]
    cam = scene.camera
    car.rotation_mode = cam.rotation_mode = "QUATERNION"
    key(car, location=position, rotation_quaternion=rotation(right, forward, up))
    key(cam, location=location, rotation_quaternion=rotation(axis, vertical, -gaze))
    key(cam.data, lens=lens[:, None])


def rebuild_rails(scene):
    datasets = [*geometry.rails(), geometry.cart()]
    for label, group in zip((project.TRACK, "02 斜撑与枕木", project.CAR), datasets):
        obj = scene.objects[label]
        mesh = obj.data
        xyz, faces, material, smooth = group
        if len(mesh.materials) < material.max() + 1:
            raise ValueError("Unexpected material order on " + label)
        mesh.clear_geometry()
        mesh.vertices.add(len(xyz))
        mesh.vertices.foreach_set("co", np.ascontiguousarray(xyz, "f").ravel())
        mesh.loops.add(faces.size)
        mesh.loops.foreach_set("vertex_index", np.ascontiguousarray(faces, "i4").ravel())
        mesh.polygons.add(len(faces))
        mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, 3, dtype="i4"))
        mesh.polygons.foreach_set("material_index", material)
        mesh.polygons.foreach_set("use_smooth", smooth)
        mesh.update(calc_edges=True)
        print(label, len(xyz), "vertices,", len(faces), "triangles")
    path = scene.objects["06 闭环中心线 · 参考"].data
    path.splines.clear()
    line = path.splines.new("POLY")
    line.points.add(pathway.N - 1)
    points = np.column_stack((pathway.pos, np.ones(pathway.N)))
    line.points.foreach_set("co", points.astype("f").ravel())
    line.points.foreach_set("tilt", pathway.bank.astype("f"))
    line.use_cyclic_u = True


def compare(scene, track, eye):
    # Compare every key at once, including the extra wraparound sample.
    position, right, forward, up = track
    location, axis, gaze, vertical, lens = eye
    cam = scene.camera
    checks = [
        (scene.objects[project.CAR], dict(location=position, rotation_quaternion=rotation(right, forward, up))),
        (cam, dict(location=location, rotation_quaternion=rotation(axis, vertical, -gaze))),
        (cam.data, dict(lens=lens[:, None])),
    ]
    for owner, channels in checks:
        anim = owner.animation_data
        bag = anim.action.layers[0].strips[0].channelbag(anim.action_slot)
        for path, data in channels.items():
            for axis, values in enumerate(data.T):
                curve = bag.fcurves.find(path, index=axis)
                points = np.empty((len(values), 2), "f")
                curve.keyframe_points.foreach_get("co", points.ravel())
                np.testing.assert_array_equal(points[:, 0], np.arange(1, len(values) + 1))
                np.testing.assert_allclose(points[:, 1], values, atol=0.00025, rtol=0)
    print("Verified all position, orientation and lens keys for car and camera.")


def main():
    params = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", nargs="?", type=Path, help="omit for key comparison only")
    parser.add_argument("--rails", action="store_true", help="also replace rails, ties, centerline and car")
    args = parser.parse_args(params)
    if args.rails and not args.output:
        parser.error("--rails requires an output file")
    scene = project.load(args.source)
    project.verify(scene)
    track, eye = animation(scene)
    if args.output:
        if args.rails:
            rebuild_rails(scene)
        animate(scene, track, eye)
        project.scrub(scene)
        project.save(args.output)
        scene = project.load(args.output)
        project.verify(scene)
    compare(scene, track, eye)


if __name__ == "__main__":
    main()

