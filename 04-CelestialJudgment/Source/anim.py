"""Keyframe helpers with named easing.
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy

def key(o,path,keys,index=0,interp='CUBIC',ease='AUTO'):
    """keys: (frame,value[,interp[,ease]]). Interp belongs to the segment leaving that key."""
    ad=o.animation_data or o.animation_data_create()
    if ad.action is None:ad.action=bpy.data.actions.new(o.name+' Action')
    fc=ad.action.fcurve_ensure_for_datablock(o,path,index=index)
    for k in keys:
        p=fc.keyframe_points.insert(k[0],k[1]);p.interpolation=k[2] if len(k)>2 else interp;p.easing=k[3] if len(k)>3 else ease
    fc.update();return fc
def key3(o,path,keys,**k):
    for i in range(3):key(o,path,[(q[0],q[1][i],*q[2:]) for q in keys],i,**k)
def xy(o,path,keys):
    for i in(0,1):key(o,path,keys,i)
def prop(o,**kw):
    """Custom properties read by shaders. A list becomes keys, a number stays constant."""
    for n,v in kw.items():
        if isinstance(v,(int,float)):o[n]=float(v)
        else:o[n]=float(v[0][1]);key(o,f'["{n}"]',v)
def span(o,a,b):
    """Viewport and render visibility always share the same keys."""
    for p in('hide_viewport','hide_render'):key(o,p,[(0,1.),(a,0.),(b,1.)] if a>0 else [(0,0.),(b,1.)],interp='CONSTANT')
def empty(name,c,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None);o.empty_display_size=.3;c.objects.link(o);o.parent=parent;o.location=loc;return o
def mat(o,m):o.data.materials.append(m);return o

IO=('SINE','EASE_IN_OUT');SO=('SINE','EASE_OUT');SI=('SINE','EASE_IN');XO=('EXPO','EASE_OUT');CO=('CUBIC','EASE_OUT');CI=('CUBIC','EASE_IN');CIO=('CUBIC','EASE_IN_OUT');BO=('BACK','EASE_OUT');LN=('LINEAR',)
def one(v):return (v,v,v)
