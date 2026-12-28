# KomizHQ - Orchestration Engine for Gen-AI Comic Creation 🎨🤖

Draw and customize comics with Python, extensible brush-mask plugins, editable project stages, and print-oriented PDF export.

![KomizHQ Logo](https://github.com/ssmool/komizhq/raw/main/assets/komiz_hq_lapp.gif.gif)

**KomizHQ** is a Python-based orchestration toolkit for automated comic creation and visual storytelling, designed for engineers building Gen-AI and Retrieval-Augmented Generation (RAG) pipelines.

It combines photo cartoonization, comic-style layouts, dynamic text and dialogue, and modular visual composition in editable `.cckmz` story packages. A built-in experimental server supports authenticated remote rendering.

**Current development release: 0.3.1 Alpha.** The KABA drawing engine and editorial pipeline are operational; Gen-AI, RAG, and stock-image search are planned for 0.5 Beta. All code, comments, and technical documentation are written in English.

---

## 🚀 Features

### Available in 0.3.1 Alpha

- 📷 Cartoonize photos with the KABA (KomizHQ Adaptive Brush Algorithm) 0.2 engine.
- 🎨 Adaptive color regions, palette abstraction, outlines, directional brush textures, and adjustable brush controls.
- 🖌️ Draw and assemble comic panels, pages, and editable layers.
- ✍️ Compose stylized captions, speech balloons, and visual author credits.
- 📦 Save and reopen editable CCKMZ project packages.
- 🌐 Render CCKMZ to PDF using an authenticated experimental server.
- 🧩 Extend the drawing engine with built-in masks and trusted Python wheel plugins.
- 🧾 Export RGB PDFs with declared print dimensions, trim and bleed; generate QR codes.
- 💾 Store and retrieve projects in local SQLite.

### Planned for 0.5 Beta

- 🧠 Gen-AI text-to-image and text-to-comic orchestration.
- 🔎 On-demand visual-reference search through Openverse, Pixabay, and local assets.
- 📚 Narrative RAG for authorized story documents, scenes, and character continuity.
- 🏷️ Image provenance, license review, and asset attribution.

---

## 🧰 Main Commands

```python
# Original procedural API (imported from komizhq)
set_start(type, source)                    # Initialize a comic project
set_canvas(pos_x, pos_y, rgb)               # Set canvas dimensions and background
cartoonize_image(input_path, output_path)  # Render a photo with the KABA drawing engine
add_plugin(item, type)                     # Activate a built-in or installed extension
assembly_stage_lib()                      # Assemble pages and layer metadata
add_caption(caption, pos_x, pos_y, font_ttf, font_size)  # Add a styled caption
save_to_pdf(output_path)                   # Export assembled pages to PDF
add_qrcode(url)                            # Insert a QR code
install_plugin(url, trusted=True, sha256=expected_sha256)  # Install a reviewed remote wheel
add_sign(author, email)                    # Insert a visual author credit
set_www_conn(addr, port, conn_type, pwd)    # Configure an authenticated render client
set_db(db_name)                            # Configure local SQLite project storage
```

The command list is an API reference, not a standalone executable script. Review the installation and runnable example below. Additional commands for pages, panels, speech balloons, layers, project packages and database operations are documented in [docs/API.md](docs/API.md).

---

## 📦 Installation

Python 3.10+ (validated on Python 3.12). Extract the ZIP.

```bash
cd komizhq-v0.3.1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade .
python -c "import komizhq; print(komizhq.__version__)"
komizhq-brush masks
```

An existing 0.3 environment can be reused. Activate it, enter this directory,
and run the upgrade command. Dependencies: NumPy, SciPy, Pillow, ReportLab.
The distribution wheels are in `dist/`. KomizHQ has not been published to PyPI.

The bundled wheel can also be installed directly:

```bash
python -m pip install dist/komizhq-0.3.1-py3-none-any.whl
```

The intended distribution name is `komizhq`; the future `pip install komizhq` command depends on name availability and an authorized PyPI release.

## 🖼️ Quick Start — a complete workflow

```python
import komizhq as khq

khq.set_start("comic", "photo.webp")
khq.set_canvas(1748, 2480, "#F7F0DF", dpi=300)
khq.add_plugin("comic", "brush_mask")
khq.cartoonize_image("photo.webp", "drawing.png", pos_x=90, pos_y=350,
                     width=1568, height=1800, fit="cover",
                     brush_precision=42, abstraction=95,
                     palette_size=36, contour_strength=90)
khq.add_panel(90, 350, 1568, 1800, stroke_width=10)
khq.add_caption("THE DOOR", 100, 80, font_size=100)
khq.add_dialogue("The next chord starts here.", 120, 380,
                 800, 250, font_size=40)
khq.add_qrcode("https://github.com/ssmool/komizhq", 1488, 2228, size=172)
khq.add_sign("asytrick", pos_x=100, pos_y=2260, font_size=35)
khq.assembly_stage_lib("pages")
print(khq.preflight())
khq.save_package("project.cckmz")
khq.save_to_pdf("project.pdf", bleed_mm=3)
khq.set_db("projects.sqlite3")
project_id = khq.save_project_db()
```

Coordinates are pixels, with the origin at the upper left. The first two
arguments of set_canvas(pos_x,pos_y,rgb) are dimensions, not position. DPI
declares the physical page size. add_page appends a page; select_page uses
zero-based indexing. set_canvas never silently deletes existing layers.

cartoonize_image remains available as a standalone operation. If the active
session has a canvas, it adds the drawing as a layer by default. Set
add_to_canvas=False to opt out. input_path can be omitted when set_start
loaded a photo; output_path can be omitted when a canvas exists. draw_image
and adaptive_brush remain stateless operations. KABA 0.2 processing is unchanged.
See docs/ALGORITHM.md and docs/KABA_0.2_README.md for drawing parameters.

## Editable project and storage

```python
p = khq.open_package("project.cckmz", activate=True)
khq.select_page(0)
layer = p.page.layers[0]
khq.move_layer(layer.id, 80, 350)
khq.set_layer_opacity(layer.id, 90)
khq.save_package("revised_project.cckmz")
```

Layers retain position, image, opacity, visibility, and properties.
edit_caption recreates captions; custom fonts must be supplied again
(the package retains rendered PNGs and metadata, not font files).
A signature is a visual authorship credit, not a cryptographic signature.
CCKMZ contains a JSON manifest and hashed PNG assets; it does not store
connections/passwords or execute plugins. Do not place secrets in arbitrary
project metadata.

set_db implements local SQLite. save_project_db stores CCKMZ and SHA-256;
load_project_db reopens projects by ID. Remote PostgreSQL is not implemented.

## Extensions

The six native KABA masks remain available. External example:

```bash
python -m pip install --upgrade ./examples/plugin_crosshatch
```

```python
khq.add_plugin("crosshatch", "brush_mask")
```

Installing a local wheel (review any third-party code first):

```python
khq.install_plugin("plugin-0.1-py3-none-any.whl", trusted=True)
```

HTTPS installation requires trusted=True and a previously known SHA-256.
Redirects are blocked; network dependencies are not installed automatically.
Call add_plugin after installation; plugins are not activated implicitly.
Python code is not sandboxed; use a virtual environment and trusted plugins.
No remote plugin was downloaded during validation.

## Experimental server

Server terminal:

```bash
# Enter a strong token of 16+ visible ASCII characters without displaying it.
read -rs -p "KOMIZHQ_TOKEN: " KOMIZHQ_TOKEN; echo
export KOMIZHQ_TOKEN
komizhq-serve --port 8080
```

Client script in a separate process (with token already configured):

```python
import os
import komizhq as khq

khq.open_package("project.cckmz", activate=True)
conn = khq.set_www_conn("127.0.0.1", 8080, "http", os.environ["KOMIZHQ_TOKEN"])
print(conn.ping())
khq.render_remote("remote.pdf")
```

The API authenticates GET /health and POST /v1/render (CCKMZ -> PDF).
The server listens only on loopback and does not execute client scripts or
plugins. Plain HTTP is restricted to loopback. For external access, configure
a bounded, authenticated HTTPS reverse proxy and use conn_type="https".
This is an experimental renderer, not a multi-tenant platform. External
HTTPS has not been validated. Do not reuse credentials from other services.

## 🧪 Examples and Tests

```bash
python examples/create_comic.py photo.webp output
python examples/generate_fixture.py output/masks
python -m pip install ".[test]"
python -m unittest discover -s tests -v
```

The comic example produces rehearsal.pdf, rehearsal.cckmz, rendered PNG
pages, and a local SQLite database. The fixture example produces a synthetic
reference, renders, comparison.png, and results.json.

See [API reference](docs/API.md), [roadmap](docs/ROADMAP.md), [Gen-AI and RAG design](docs/GENAI_RAG_DESIGN.md) and [test results](docs/TESTS.txt).

## Limitations

- PDF pages are rasterized in RGB, without editable vector text, CMYK/ICC,
  PDF/X conformance, or imposition. Bleed (up to 10 mm) extends edge pixels,
  rather than creating extra artwork. Confirm printer requirements.
- Preflight reports declared DPI, approximate effective resolution of enlarged
  images, elements outside the canvas, and small QR modules. It is not a
  professional preflight tool.
- QR uses the ReportLab encoder and a four-module quiet zone. A physical
  scanner test is pending.
- CCKMZ is an experimental format. Generative text-to-image and narrative RAG,
  including photo search providers, are planned for 0.5 Beta.
- Limits: 32 MP per page/image, 64 pages, 128 layers per page, 64 MB compressed
  CCKMZ, 96 MP total assets, and 64 MP for simultaneous PNG assembly or
  remote rendering. PDF export processes pages sequentially.

## Localization release

0.3.1 translates the source comments, documentation, messages, CLI help,
example text, and tests to English. The author identifier is asytrick.
Public commands, CCKMZ format, KABA algorithm, and plugin entry-point
contract remain compatible with 0.3.0. User-supplied project text is not
translated or modified automatically.


---

## 🗺️ Roadmap

| Version | Scope | Status |
| --- | --- | --- |
| 0.1 / 0.2 Alpha | KABA adaptive brush and pictorial reconstruction | Implemented |
| 0.3.0 Alpha | Comic composition, original API, plugins, CCKMZ, PDF, SQLite, and server | Implemented |
| 0.3.1 Alpha | English localization, author metadata, technical documentation | Implemented |
| 0.5 Beta | Gen-AI, RAG and visual narratives; Openverse/Pixabay adapters | Planned |
| 1.0 RC | Integration, regression testing, documentation and print validation | Planned |
| 1.0 Stable | GitHub releases and PyPI publication | Planned |

Photo searches will retrieve references on demand, subject to provider terms and each asset's license. Stock image retrieval is not permission for bulk downloading or AI training. The Gen-AI/RAG module and live search adapters are not part of 0.3.1.

---

## 👨‍💻 Developed by

**#asytrick**

📫 Contact: [eusmool@gmail.com](mailto:eusmool@gmail.com)

🔗 Project Page: [github.com/ssmool/komizhq](https://github.com/ssmool/komizhq)

---

## 📘 Documentation

- [API reference](docs/API.md)
- [KABA algorithm](docs/ALGORITHM.md)
- [KABA 0.2 drawing controls](docs/KABA_0.2_README.md)
- [KABA validation](docs/VALIDATION_KABA.md)
- [Plugin development and installation](docs/PLUGINS.md)
- [Gen-AI and RAG design](docs/GENAI_RAG_DESIGN.md)
- [Development roadmap](docs/ROADMAP.md)
- [Automated test results](docs/TESTS.txt)

The full user manual is under development. KomizHQ is currently a script-based Python engine; an editor GUI is not included.

## 📦 CineOS Barsotti @buskplay — RAG Parts

**KomizHQ is part of the CineOS Barsotti @buskplay Unix-like project**, supporting decentralized, AI-assisted creative office suites and editors through generative creativity.

## Distribution

The project is currently in Alpha. A software license and official publication policy are pending approval. No license is granted by this README. The GitHub and PyPI release stages remain planned.
