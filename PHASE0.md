# Ingestion Pipeline Phase 0 Plan

Date: 2026-08-17

## Goal

Stand up the offline corpus and artefact plumbing required to supply a real model artefact to `evidence-intelligence-module/models/ai_ml.py` without changing the module's request-path code.

## Constraints from the Evidence Intelligence Module

- This repo must stay off the request path.
- Its only authoritative write into the module is a loadable model artefact plus provenance.
- The module already contains feature assembly and model-loading expectations; this repo should conform to that contract rather than redefine it.
- The training-label source decision is still unresolved and remains the main gate on production usefulness.

## Phase 0 scope

1. Repository scaffold
   - offline job layout, configuration, local run flow, fixture data area
2. Corpus contract
   - declared input scene metadata
   - declared feature schema in the exact order expected by the module
   - label record schema with provenance fields
3. Feature-store pipeline
   - bulk acquisition manifest shape
   - tiling/scene bookkeeping
   - deterministic feature-row generation
   - train/validation split manifests
4. Artefact publishing
   - model artefact packaging compatible with EIM loading
   - metadata sidecar with feature version, label source, training window, and metrics
   - checksum/versioning rules
5. Tests
   - feature-order compatibility tests against EIM expectations
   - artefact loading test using the module's current loader path
   - provenance completeness tests

## Explicit non-goals in Phase 0

- settling the policy question on historical CCE labels
- full regional backfill
- vendor procurement or budget automation
- experimenting with new model families inside EIM

## Deliverables

- corpus manifest format
- feature schema definition
- artefact packaging contract
- compatibility tests proving the module can load the published artefact
- a small non-production reference dataset for repeatable local runs

## Risks and open dependencies

1. The production label-source decision is still open as of 2026-08-17.
2. Without that decision, Phase 0 should optimize for compatibility and reproducibility, not headline model quality.
3. If the feature contract is inferred loosely instead of pinned against the module, this repo will drift and publish unusable artefacts.

## Sources

- `../platform-phase0-assessment.md` - workspace-wide Phase 0 readiness assessment and sequencing
- `../evidence-intelligence-module/documents/constitution.md` - boundary that this repo stays off the request path and publishes artefacts with provenance
- `../evidence-intelligence-module/src/evidence_intelligence/models/ai_ml.py` - current artefact loading expectations and model entrypoint compatibility target
- `../evidence-intelligence-module/src/evidence_intelligence/training_data.py` - existing training-data helpers and label transformation expectations
- `../evidence-intelligence-module/src/evidence_intelligence/pipeline.py` - where the request-path pipeline loads and invokes the AI/ML component without repo-specific exceptions
- `../evidence-intelligence-module/src/tests/unit/test_ai_ml.py` - current behavioral expectations around the AI/ML path
- `../evidence-intelligence-module/src/tests/unit/test_pipeline_ai_ml_loading.py` - explicit compatibility checks for model loading in the module

## Exit criteria

- A published artefact can be loaded by the evidence module without code changes.
- Feature order and feature names are pinned by tests.
- Every training row and label row carries provenance sufficient to explain where it came from.
- The pipeline can be rerun on the same fixture corpus and produce the same artefact metadata and checksums.
