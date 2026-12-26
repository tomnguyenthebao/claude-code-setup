# Render chosen frames of the active action from front and side orthographic cameras
# (Workbench, small size) and stitch them into one PNG: top row front, bottom row side,
# columns in frame order.
#
# Run through Blender MCP execute_blender_code:
#   exec(open(r"<skill>/scripts/contact_sheet.py").read())
#   print(contact_sheet([0, 4, 6, 8, 13, 18, 24], r"<scratchpad>/Light1_sheet.png"))
#
# Assumes the rig faces -Y (Blender front view) and stands on Z = 0.
import bpy
import os
import tempfile

import numpy as np
from mathutils import Vector


def _camera(name, location, rotation, ortho_scale):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        bpy.context.scene.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho_scale
    cam.location = location
    cam.rotation_euler = rotation
    return cam


def _bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def contact_sheet(frames, out, armature=None, size=256, margin=1.6):
    scene = bpy.context.scene
    arm = bpy.data.objects[armature] if armature else next(o for o in scene.objects if o.type == "ARMATURE")
    meshes = [o for o in arm.children_recursive if o.type == "MESH"] or [arm]

    saved = (scene.camera, scene.frame_current, scene.render.engine, scene.render.resolution_x,
             scene.render.resolution_y, scene.render.resolution_percentage, scene.render.filepath)
    try:
        scene.render.engine = "BLENDER_WORKBENCH"
    except TypeError:
        pass  # keep the current engine if Workbench's id differs in this build
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.frame_set(frames[0])
    lo, hi = _bounds(meshes)
    centre = (lo + hi) / 2
    ortho = max(hi.z - lo.z, hi.x - lo.x, hi.y - lo.y) * margin
    dist = ortho * 4
    cams = [
        _camera("CS_Front", centre + Vector((0, -dist, 0)), (1.5708, 0, 0), ortho),
        _camera("CS_Side", centre + Vector((dist, 0, 0)), (1.5708, 0, 1.5708), ortho),
    ]

    tmp = tempfile.mkdtemp()
    sheet = np.zeros((size * len(cams), size * len(frames), 4), dtype=np.float32)
    try:
        for row, cam in enumerate(cams):
            scene.camera = cam
            for col, f in enumerate(frames):
                scene.frame_set(f)
                path = os.path.join(tmp, f"{row}_{col}.png")
                scene.render.filepath = path
                bpy.ops.render.render(write_still=True)
                img = bpy.data.images.load(path)
                px = np.empty(size * size * 4, dtype=np.float32)
                img.pixels.foreach_get(px)
                bpy.data.images.remove(img)
                # Image rows start at the bottom, so the first camera goes in the top band.
                y = (len(cams) - 1 - row) * size
                sheet[y:y + size, col * size:(col + 1) * size] = px.reshape(size, size, 4)
        out_img = bpy.data.images.new("CS_Sheet", sheet.shape[1], sheet.shape[0], alpha=True)
        out_img.pixels.foreach_set(sheet.ravel())
        out_img.filepath_raw = out
        out_img.file_format = "PNG"
        out_img.save()
        bpy.data.images.remove(out_img)
    finally:
        (scene.camera, frame, scene.render.engine, scene.render.resolution_x,
         scene.render.resolution_y, scene.render.resolution_percentage, scene.render.filepath) = saved
        scene.frame_set(frame)
    return f"{out}: top=front bottom=side, frames {frames}"
