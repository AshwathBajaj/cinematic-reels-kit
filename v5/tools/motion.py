"""Portable animation controls for the supplied assets in Blender."""
def retime_actor(actor, first=1, duration=240):
    """Retime a newly appended actor, including arm mesh keys. Call once."""
    seen=set()
    for part in [actor,*actor.children_recursive]:
        for owner in (part,getattr(part.data,'shape_keys',None)):
            anim=getattr(owner,'animation_data',None)
            action=anim.action if anim else None
            if not action or action in seen:continue
            seen.add(action)
            for layer in action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for point in fc.keyframe_points:
                                for xy in (point.co,point.handle_left,point.handle_right):
                                    xy.x=first+(xy.x-1)*(duration-1)/239
                            fc.update()
    return len(seen)
