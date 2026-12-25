#!/usr/bin/env python3
"""Headless Blender procedural scene renderer driven by a JSON parameter file.

Usage inside Blender:
    blender -b --python blender_scene.py -- params.json

Usage without Blender (syntax check / CI dry-run):
    python3 blender_scene.py --dry-run params.json

The dry-run validates the parameters and prints the scene plan as JSON,
so the automation contract is testable on machines without Blender.
"""
import json, math, os, sys

DEFAULTS = {
    "output_dir": "blender_out",
    "resolution": [1080, 1920],
    "frames": 60,
    "fps": 30,
    "engine": "BLENDER_EEVEE_NEXT",
    "objects": [
        {"type": "cube", "name": "hero", "location": [0, 0, 1],
         "scale": [1, 1, 1], "color": [0.1, 0.35, 0.9, 1],
         "spin_degrees": 360},
    ],
    "camera": {"location": [6, -6, 4], "look_at": [0, 0, 1], "orbit_degrees": 45},
    "sun_energy": 4.0,
    "world_color": [0.05, 0.07, 0.12, 1],
}

def load_params(path):
    params = dict(DEFAULTS)
    if path:
        with open(path) as f:
            params.update(json.load(f))
    assert len(params["resolution"]) == 2
    assert params["frames"] > 0 and params["fps"] > 0
    for obj in params["objects"]:
        assert obj["type"] in ("cube", "sphere", "cone", "cylinder"), obj
    return params

def plan(params):
    return {"mode": "dry-run", "resolution": params["resolution"],
            "frames": params["frames"], "fps": params["fps"],
            "engine": params["engine"],
            "objects": [o["name"] for o in params["objects"]],
            "output_dir": params["output_dir"],
            "duration_s": round(params["frames"] / params["fps"], 3)}

def build_and_render(params):
    import bpy  # only available inside Blender
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = params["engine"]
    scene.render.resolution_x, scene.render.resolution_y = params["resolution"]
    scene.render.fps = params["fps"]
    scene.frame_start, scene.frame_end = 1, params["frames"]
    scene.render.image_settings.file_format = "PNG"
    os.makedirs(params["output_dir"], exist_ok=True)
    scene.render.filepath = os.path.join(params["output_dir"], "frame_")
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = params["world_color"]
    scene.world = world

    add = {"cube": bpy.ops.mesh.primitive_cube_add,
           "sphere": bpy.ops.mesh.primitive_uv_sphere_add,
           "cone": bpy.ops.mesh.primitive_cone_add,
           "cylinder": bpy.ops.mesh.primitive_cylinder_add}
    for spec in params["objects"]:
        add[spec["type"]](location=spec.get("location", [0, 0, 0]))
        obj = bpy.context.active_object
        obj.name = spec["name"]
        obj.scale = spec.get("scale", [1, 1, 1])
        mat = bpy.data.materials.new(spec["name"] + "_mat")
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = \
            spec.get("color", [0.8, 0.8, 0.8, 1])
        obj.data.materials.append(mat)
        spin = math.radians(spec.get("spin_degrees", 0))
        if spin:
            obj.rotation_euler.z = 0
            obj.keyframe_insert("rotation_euler", frame=1)
            obj.rotation_euler.z = spin
            obj.keyframe_insert("rotation_euler", frame=params["frames"])

    bpy.ops.object.light_add(type="SUN", location=(5, -5, 10))
    bpy.context.active_object.data.energy = params["sun_energy"]

    cam_data = bpy.data.cameras.new("Camera")
    cam = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    target = bpy.data.objects.new("CamTarget", None)
    target.location = params["camera"]["look_at"]
    scene.collection.objects.link(target)
    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis, track.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    start = params["camera"]["location"]
    orbit = math.radians(params["camera"].get("orbit_degrees", 0))
    radius = math.hypot(start[0], start[1])
    angle0 = math.atan2(start[1], start[0])
    for frame in (1, params["frames"]):
        t = (frame - 1) / max(params["frames"] - 1, 1)
        angle = angle0 + orbit * t
        cam.location = (radius * math.cos(angle), radius * math.sin(angle), start[2])
        cam.keyframe_insert("location", frame=frame)

    bpy.ops.render.render(animation=True)
    return {"mode": "render", "frames": params["frames"],
            "output_dir": params["output_dir"]}

def main(argv):
    args = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    dry_run = "--dry-run" in args
    args = [a for a in args if a != "--dry-run"]
    params = load_params(args[0] if args else None)
    try:
        import bpy  # noqa: F401
        has_blender = True
    except ImportError:
        has_blender = False
    result = plan(params) if (dry_run or not has_blender) else build_and_render(params)
    if not has_blender and not dry_run:
        result["note"] = "bpy not available, printed dry-run plan instead"
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
