"""Blender headroom check: finds frames where a head is cropped or has no headroom.

Run it in the same Blender session as the scene script, because One Shoe animates
through a frame-change handler that story.py registers:

    blender -b -P examples/one-shoe/story.py -P tools/check_framing.py -- --step 6

Options (after the double dash):
    --step N     check every Nth frame (default 6)
    --name Face  objects whose name starts with this are treated as heads (default Face)
    --top 0.04   minimum headroom as a fraction of frame height (default 0.04)
    --side 0.02  minimum side margin as a fraction of frame width (default 0.02)

Reports samples where a head is partly outside the frame or touches the top edge.
Heads that are hidden for render, or fully outside the shot, are ignored.
Use --step 1 to scan all frames.
"""
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def opts():
    o = {"step": 6, "name": "Face", "top": 0.04, "side": 0.02}
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        for i, k in enumerate(a):
            if k in ("--step",):
                o["step"] = int(a[i + 1])
            elif k == "--name":
                o["name"] = a[i + 1]
            elif k == "--top":
                o["top"] = float(a[i + 1])
            elif k == "--side":
                o["side"] = float(a[i + 1])
    return o


def hidden(obj):
    while obj is not None:
        if obj.hide_render:
            return True
        obj = obj.parent
    return False


def head_box(scene, cam, head):
    xs, ys, ok = [], [], True
    parts = [head] + list(head.children_recursive)
    for part in parts:
        if part.type not in {"MESH", "CURVE", "SURFACE"} or hidden(part):
            continue
        for corner in part.bound_box:
            co = world_to_camera_view(scene, cam, part.matrix_world @ Vector(corner))
            if co.z <= 0:
                ok = False
            xs.append(co.x)
            ys.append(co.y)
    if not xs or not ok:
        return None
    return min(xs), max(xs), min(ys), max(ys)


def visible_fraction(x0, x1, y0, y1):
    area = max((x1 - x0) * (y1 - y0), 1e-9)
    ix = max(0.0, min(x1, 1.0) - max(x0, 0.0))
    iy = max(0.0, min(y1, 1.0) - max(y0, 0.0))
    return ix * iy / area


def main():
    o = opts()
    scene = bpy.context.scene
    cam = scene.camera
    if cam is None:
        print("No camera in the scene.")
        return
    heads = [ob for ob in scene.objects if ob.name.startswith(o["name"])]
    markers = sorted(scene.timeline_markers, key=lambda m: m.frame)
    fps = scene.render.fps / scene.render.fps_base
    problems = 0
    for f in sorted(set(range(scene.frame_start, scene.frame_end + 1, o["step"])) | {scene.frame_end} | {m.frame for m in markers if scene.frame_start<=m.frame<=scene.frame_end}):
        scene.frame_set(f)
        shot = ""
        for m in markers:
            if m.frame <= f:
                shot = m.name
        for head in heads:
            if hidden(head):
                continue
            box = head_box(scene, cam, head)
            if box is None:
                continue
            x0, x1, y0, y1 = box
            vis = visible_fraction(x0, x1, y0, y1)
            if vis < 0.05:
                continue
            issue = None
            if vis < 0.98:
                issue = f"head cut by the frame edge ({vis:.0%} visible)"
            elif y1 > 1 - o["top"]:
                issue = f"little headroom ({1 - y1:.1%} of frame height)"
            elif x0 < o["side"] or x1 > 1 - o["side"]:
                issue = "head touches a side edge"
            if issue:
                problems += 1
                if problems <= 80:
                    print(f"t={(f - 1) / fps:6.1f}s  {shot:8s} {head.name}: {issue}")
    print(f"\nFraming check done: {problems} flagged samples "
          f"(every {o['step']} frames). Fix the camera target or lens, then re-run.")


main()
