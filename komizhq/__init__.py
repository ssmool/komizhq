"""KomizHQ 0.3.1: Python scripts for drawing and editorial production."""
from .brush import adaptive_brush, adaptive_brush_image, BrushConfig, BrushResult, MaskRegistry
from .core import (Project,set_start,set_canvas,add_page,select_page,current_project,use_project,reset_project)
from .drawing import draw_image,cartoonize_image
from .layers import (add_image,add_panel,add_caption,add_dialogue,add_qrcode,add_sign,
                     move_layer,reorder_layer,remove_layer,set_layer_visibility,set_layer_opacity,edit_caption)
from .pipeline import assembly_stage_lib,AssemblyResult
from .export import save_to_pdf,preflight
from .package import save_package,open_package
from .plugins import add_plugin,remove_plugin,install_plugin
from .database import set_db,save_project_db,load_project_db,ProjectStore

# Import lazily so "python -m komizhq.server" does not pre-import its main module.
def set_www_conn(addr,port,conn_type,pwd):
    from .server import set_www_conn as f
    return f(addr,port,conn_type,pwd)
def render_remote(output_path,*,project=None):
    from .server import render_remote as f
    return f(output_path,project=project)

__version__="0.3.1"
__all__=["adaptive_brush","adaptive_brush_image","BrushConfig","BrushResult","MaskRegistry",
    "Project","set_start","set_canvas","add_page","select_page","current_project","use_project",
    "reset_project","draw_image","cartoonize_image","add_image","add_panel","add_caption",
    "add_dialogue","add_qrcode","add_sign","move_layer","reorder_layer","remove_layer",
    "set_layer_visibility","set_layer_opacity","edit_caption","assembly_stage_lib","AssemblyResult",
    "save_to_pdf","preflight","save_package","open_package","add_plugin","remove_plugin",
    "install_plugin","set_db","save_project_db","load_project_db","ProjectStore","set_www_conn","render_remote"]
