# KomizHQ 0.3.1 — Procedural API

| Original command | Implementation |
|---|---|
| set_start(type, source) | Start a session with an image, JSON, dict, .cckmz, or no source |
| set_canvas(pos_x, pos_y, rgb) | Create a page; optional dpi; dimensions in pixels |
| cartoonize_image(input_path, output_path) | KABA 0.2, standalone or layer; options preserved |
| add_plugin(item, type) | Built-in mask, installed entry point, or trusted callable |
| assembly_stage_lib() | Renders and layer manifest; optional output_dir |
| add_caption(caption,pos_x,pos_y,font_ttf,font_size) | TrueType caption, word wrapping, Unicode |
| save_to_pdf(output_path) | Per-page RGB PDF, physical dimensions, trim/bleed |
| add_qrcode(url) | HTTP(S) QR code with quiet zone; optional position/size |
| install_plugin(url) | Local or HTTPS wheel; explicit trust and remote SHA-256 |
| add_sign(author,email) | Visual authorship credit and metadata |
| set_www_conn(addr,port,conn_type,pwd) | Authenticated client; ping/render over loopback HTTP or HTTPS |
| set_db(db_name) | Local SQLite with CCKMZ project and SHA-256 |

## Additional commands

- add_page, select_page, current_project, use_project, reset_project.
- add_image: contain/cover/stretch, x/y, dimensions, opacity.
- add_panel: frame; add_dialogue: speech balloon with tail.
- move_layer, reorder_layer, set_layer_visibility, set_layer_opacity,
  remove_layer, edit_caption.
- save_package, open_package, save_project_db, load_project_db.
- preflight, render_remote, remove_plugin.
- Preserved low-level KABA API: adaptive_brush, adaptive_brush_image,
  draw_image, BrushConfig, MaskRegistry.

CMYK, PDF/X, and digital signatures are not implemented.
set_www_conn configures the client only, not server provisioning.
