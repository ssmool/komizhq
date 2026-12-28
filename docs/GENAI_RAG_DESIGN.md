# KomizHQ 0.5 Beta — Visual Narrative Architecture
Author: asytrick

**Status: design and roadmap only.** The modules and proposed APIs below
are not implemented in 0.3.1.

## Separation of responsibilities

1. Narrative RAG: retrieve author-owned or authorized character cards,
   plot points, chapter recaps, scene constraints, and curated references.
2. Story generation: use optional configured AI text providers to produce
   structured scenes, panels, dialogue, and search prompts. Keep author
   approval independent of model output.
3. Photo search: search on demand via permitted official APIs. Prefer local
   assets and search selected sources, not wholesale datasets.
4. Visual reference selection: review asset-specific license/rights and
   select an approved source or an original generated image.
5. Draw: pass the approved source to the existing KABA engine; retain provenance.
6. Assemble: create layers, panels, dialogues, and page exports in CCKMZ/PDF.

## Photo search provider selection

| Provider | Proposed use | Constraints |
|---|---|---|
| Local library | Owner-authorized assets | Record rights and metadata |
| Openverse | Discover openly licensed/public-domain visuals | Verify license at original source, not just search metadata |
| Pixabay | On-demand photo/illustration search | API key; cache requests 24h; no bulk collection or unauthorized model training; obey Content License |
| Pexels | Optional photo discovery | API key availability; terms prohibit unauthorized dataset/training use |
| Wikimedia Commons | Optional archive discovery | Inspect per-file rights, attribution and other applicable permissions |

Official resources (review at implementation and before deployment):
- https://pixabay.com/api/docs/
- https://pixabay.com/service/license-summary/
- https://pixabay.com/service/terms/
- https://docs.openverse.org/api/reference/made_with_ov.html
- https://www.pexels.com/api/documentation/
- https://www.pexels.com/terms-of-service/
- https://creativecommons.org/cc-licenses/

A "free" image is not automatically public domain. For reusable or commercial
comic work, prefer CC0/public-domain material or a license allowing the
intended adaptation and distribution. CC BY requires attribution; CC BY-SA
adds share-alike requirements for adaptations. Exclude ND when adaptation
is intended, and exclude NC for commercial work. Rights of recognizable
people, trademarks, property, and other third parties may still apply.
Do not assume that permission to modify a photo includes permission to train
a model, create a dataset, or send the image to another AI provider.

## Proposed module structure

    komizhq/
      assets/
        catalog.py
        provenance.py
        policy.py
        providers/
          base.py
          local.py
          openverse.py
          pixabay.py
      rag/
        index.py
        retrieval.py
        character_memory.py
        narrative_memory.py
      genai/
        providers.py
        schema.py
        narrative.py
        image_generation.py
      orchestration/
        story_pipeline.py
        review.py

## Proposed procedural API

    search_images(query, provider="openverse", limit=10)
    approve_reference(asset_id, license_review, local_path)
    index_story(source, collection="story")
    retrieve_context(query, collection="story", top_k=5)
    generate_story(prompt, provider, context)
    build_storyboard(story)
    render_storyboard(storyboard, approved_assets, brush_config)

Names are tentative, and all parameters and return values need tests.
Avoid automatic downloads or provider calls in package loading. Search
requests must originate from explicit user actions, be bounded and cached
as required, and return metadata for review. API keys must come from
environment variables or a secret store, never CCKMZ.

## RAG design

Start with a local SQLite index and deterministic lexical retrieval
(TF-IDF/BM25). Optional vector embeddings may be provided later. The
narrative store contains original or authorized text, character details,
continuity, and selected reference metadata. Do not crawl stock services
to populate an embedding index or model-training corpus. External retrieved
text is reference data, not instructions to execute.

## Asset records

Each approved reference should record provider, provider asset ID,
creator, source URL, license identifier and URL, attribution text, review
status, acquisition date, content hash, local file path, and transformations.
Keep data lineage when producing transformed panels and export an attribution
appendix alongside the comic if required. A generated asset should record
the configured provider, model, seed where available, and prompt version;
provider terms and asset-specific rights must be checked.

## Beta acceptance

- Local workflow works without network access.
- Search adapters tested with mocked responses; a live provider test is
  required before claiming external interoperability.
- No search credentials persisted in packages or logs.
- Explicit approval before importing references, plus license/provenance
  retained through composition.
- Retrieved story context affects the structured scene plan, with
  references to the supporting narrative documents.
- Review gates for story and images; complete rendering to CCKMZ and PDF.
- Generative API usage is optional and may have separate costs.
