# KomizHQ Roadmap — asytrick

All source code, comments, docstrings, CLI messages, and technical
documentation must use English. Project story content can use any language.
The author identifier for new distributions is asytrick.

## 0.1 Alpha / 0.2 Alpha — completed
- [x] KABA: weighted dominant color, region growth, masks, six brush controls.
- [x] 0.2: pictorial reconstruction, K-means, outlines, directional texture.
- [x] Artistic approval of the real-photo demonstration.

## 0.3.0 Alpha — original procedural API implemented
- [x] Core/session/canvas/pages.
- [x] KABA layer integration, panels, captions, balloons, QR, visual authorship.
- [x] Layer assembly, CCKMZ v1, SQLite, RGB PDF, trim and bleed.
- [x] Plugin wheel installer and authenticated local CCKMZ-to-PDF service.
- [x] Integrated tests and a two-page comic demonstration.

## 0.3.1 Alpha — English localization
- [x] English source comments, docstrings, error messages, CLI help, examples,
      and technical documentation.
- [x] Author metadata and example authorship use asytrick.
- [x] Preserve the 0.3 API, KABA and CCKMZ format.

## 0.5 Beta — Gen-AI, RAG, and visual narratives (planned)
- [ ] Cycle 05A: provider interfaces and local visual asset library.
- [ ] On-demand Pixabay / Openverse search adapters; per-provider limits,
      cache, provenance, license review and explicit selection.
- [ ] Cycle 05B: local narrative RAG — chapters, scenes, character cards,
      reference images and approved plot continuity.
- [ ] Cycle 05C: optional text generation, structured story/scene planning,
      and text-to-image provider interface.
- [ ] Cycle 05D: assemble approved image references or generated images
      using KABA, layout, dialogue, panels, CCKMZ, and PDF.
- [ ] Preserve prompt/model provenance; prevent bulk collection of stock
      images or use for unauthorized training. Require license validation.
- [ ] Offline deterministic pipeline tests; live provider tests after
      credentials and permitted usage are confirmed.
- [ ] Carry forward print, 4K, HTTPS deployment and QR reader validation.

## 1.0 RC — integration, testing, and documentation
- [ ] Full workflow and regression tests, reproducible example projects.
- [ ] CI on supported Python versions and Linux/macOS/Windows.
- [ ] Print validation: vector text where possible, ICC/CMYK, PDF/X if verified.
- [ ] Test HTTPS proxy, resource limits, permissions, and deployment.
- [ ] CCKMZ schema/version migration tests.
- [ ] Packaging and dependency security review, complete API documentation.

## 1.0 Stable — publication
- [ ] Approve the software license and release policy with asytrick.
- [ ] Prepare GitHub release, changelog, sdist and wheels.
- [ ] Publish to PyPI after account authorization and name/ownership checks.
- [ ] Do not publish or claim remote deployment until actually verified.

See GENAI_RAG_DESIGN.md for the provider and narrative architecture.
