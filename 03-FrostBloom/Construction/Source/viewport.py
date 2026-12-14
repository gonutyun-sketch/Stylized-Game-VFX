"""Real Blender window only. Factory theme + Solid + native overlays. No UI compositing."""
def configure(space):
    space.shading.type='SOLID'
    space.shading.light='STUDIO'
    space.shading.color_type='SINGLE'
    space.shading.single_color=(.8,.8,.8)
    space.shading.background_type='THEME'
    space.shading.show_cavity=False
    space.shading.show_object_outline=True
    space.shading.show_specular_highlight=True
    space.show_gizmo=False
    ov=space.overlay
    ov.show_overlays=True;ov.show_floor=True
    ov.show_axis_x=True;ov.show_axis_y=True;ov.show_axis_z=False
    ov.show_ortho_grid=True;ov.show_cursor=False;ov.show_text=False
    ov.show_extras=False;ov.show_relationship_lines=False
    ov.show_wireframes=True;ov.wireframe_threshold=1.;ov.wireframe_opacity=1.
    space.region_3d.view_perspective='CAMERA'
