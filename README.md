# Ingestion Pipeline (IGP)

*Program 2 of four in the Evidence Collection Platform.*

The Ingestion Pipeline builds and maintains the offline corpus that Component
2 — the AI/ML damage model at `models/ai_ml.py` in the
[Evidence Intelligence Module](../evidence-intelligence-module/) — requires in
order to be trained at all. It acquires satellite and weather scenes in bulk
over a defined region and season set, derives feature vectors in the model's
own fixed feature order, assembles labels where a permitted label source
exists, and publishes a model artefact the module loads through its existing
configuration.

Component 2 is one of five model families the evidence module runs, and it is
the only one that needs a *corpus* rather than a formula. Semi-physical, CSM,
DSI and causation all compute from a single request's own observations. The
AI/ML model needs many fields, many events, many seasons, and labels — and the
module has no supplier for any of that, by design.

It runs offline, off the request path, with its own object store, feature
store and release train.

## Responsibilities

| In scope | Out of scope |
|---|---|
| Bulk scene acquisition and tiling | Per-request ingestion (`ingestion/imagery.py`, `ingestion/weather.py`) |
| The offline feature store and its provenance | The model implementation itself (`models/ai_ml.py`) |
| Label assembly against a permitted source | Any evidence package |
| Train/eval splitting and accuracy reporting | Any threshold, weight, or coefficient used as science |
| Publishing a loadable model artefact | Any write path into the module other than that artefact |

Removability is structural: with this program absent, Component 2 returns to
the untrained placeholder path it ships with today. That is a disclosed state
of the module, not a failure of it.

## Position in the platform

```mermaid
flowchart LR
    IGP["<b>P2 Ingestion Pipeline</b><br/>bulk acquisition · tiling<br/>feature store · labels"]
    RQP["P1 Request Pipeline"] -.->|"warm-cache hint"| IGP
    IGP ==>|"model artefact"| EIM[("evidence-intelligence-module<br/>unmodified")]

    style IGP stroke-width:3px
    style EIM stroke-dasharray: 5 5
```

Full detail: [`../platform/02-ingestion-pipeline.md`](https://github.com/evidence-intelligence-module/platform/blob/master/02-ingestion-pipeline.md).

## Status

Phase 0 design only. The training-data source and label question — including
whether historical CCE outcomes may be used — gates everything else and is
still open; see the platform README's "Open decisions" table. No
implementation yet.

Concrete Phase 0 implementation plan: [`PHASE0.md`](./PHASE0.md)
