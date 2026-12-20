"""Unpainted action study. Camera animation and contact lighting match the feature."""
import bpy
def sculpt(s,quality):
    assert s.frame_end==883
    def skin(name,c,rough=.645):
        m=bpy.data.materials.new('MAQUETTE / '+name)
        m.use_nodes=True
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value=(*c,1)
        b.inputs['Roughness'].default_value=rough
        return m
    alabaster=skin('calcium',(.683,.707,.735))
    mark=skin('reference mark',(.081,.096,.113))
    ink=skin('socket',(.25,.271,.282))
    second=skin('inner moulding',(.463,.49,.519))
    detail=skin('fine recess',(.315,.325,.341))
    seen=set()
    for sc in bpy.data.scenes:
        if sc==s:continue
        for o in sc.objects:
            if o.type not in ('MESH','CURVE','FONT','SURFACE') or o.data in seen:continue
            if all(c.name[:2] not in ('10','11','12','13','14','15','16','20','21','22','23','30','31','32','33','40','61','62','63','64','65','66','67') for c in o.users_collection):continue
            seen.add(o.data)
            for j,m in enumerate(o.data.materials):
                if not m or getattr(m,'is_grease_pencil',False):continue
                mat=alabaster
                if 'Dial / enamel index' in o.name:mat=mark
                elif 'Optical backing' in m.name or 'cavities' in m.name or 'sapphire' in m.name:mat=ink
                elif m.name.startswith('XV85 / '):
                    if m.name[7:9] in ('05','06','08','09','10','16','19','20','23','24'):mat=second
                    if m.name[7:9] in ('17','27'):mat=detail
                o.data.materials[j]=mat
    # No added decals. Retain the light signatures, flying embers and their reflections.
    for o in s.objects:
        if o.type=='LIGHT' and o.data.type=='AREA':
            d=o.data
            d.color=tuple(.61+.29*v for v in d.color)
    s.view_settings.exposure-=.21
    s.cycles.transparent_max_bounces=15
    print('CLAY parts',len(seen),flush=True)
    s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1
    s.cycles.transparent_max_bounces=15
    s.cycles.use_denoising=True
    if quality<11:s.cycles.denoiser='OPTIX'
    if quality<7:s.render.use_motion_blur=False;s.cycles.max_bounces=1

