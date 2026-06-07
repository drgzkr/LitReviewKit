# Domain Knowledge

> **Customise this.** This file gives the agents the field-level background they need to read
> papers correctly: the core theories, the standard methods, the key datasets, the journal
> landscape, and the foundational citations they must not get wrong. Without it, an agent will
> still summarise a paper, but it won't know that (say) "HMM event segmentation" traces to
> Baldassano 2017, or which journals are top-tier in your subfield.
>
> Below is a **worked neuroscience example**. If your field is close to this, trim it. If not,
> replace each section with your own. The *section structure* is the reusable part — keep that,
> swap the content.
>
> A good domain file is mostly facts an expert would consider obvious but a generalist would get
> wrong. That is exactly the gap the agents need filled.

---

## Core theories / frameworks

State the central theoretical commitments of your subfield in a few lines each, with the
canonical citation. Example:

- **Event Segmentation Theory** (Zacks et al. 2007, *Psychological Review*): the brain parses
  continuous experience into discrete events; boundaries are points of abrupt change in the
  situation model. At boundaries neural patterns shift; within events they are stable.

## Standard methods

A short glossary of the methods that appear constantly, so the agent recognises and names them
correctly. Example:

- **GSBS (Greedy State Boundary Search):** data-driven detection of neural state boundaries in
  fMRI timeseries (Geerligs et al. 2021, `statesegmentation` package).
- **HMM:** latent state-space model of BOLD; foundational naturalistic use is Baldassano 2017.
- **ISC (inter-subject correlation):** shared response across participants viewing the same
  stimulus; the standard reliability metric in naturalistic fMRI.

## Key datasets / corpora / model systems

What everyone uses, with one line on each. Example:

| Dataset | What it is | Note |
|---|---|---|
| StudyForrest | 15 subjects, movie-watching fMRI + eye-tracking | Fully open; field standard |
| CamCAN | ~650 subjects, naturalistic + resting state | Large-sample ageing cohort |

## Statistical / analytical conventions

The defaults your subfield expects (so the agent flags deviations). Example: permutation testing
preferred for small n; FDR (Benjamini-Hochberg) for multiple comparisons; report effect sizes.

## Journal landscape

Which venues are top-tier, which are method-focused, where preprints live. The agent uses this to
judge a paper's weight and to flag preprints. Example:

| Journal | Tier | Notes |
|---|---|---|
| Nature Neuroscience / Neuron | Top | Reviews + primary research |
| eLife, Imaging Neuroscience | High | Open access; methods-friendly |
| bioRxiv | Preprint | Flag as not-yet-peer-reviewed |

## Foundational citations (do not get these wrong)

A short canonical list. The agent leans on these when tracing a method or claim to its origin.
Example:

- Zacks et al. (2007) — Event Segmentation Theory
- Baldassano et al. (2017) — HMM event segmentation in naturalistic fMRI
- Hasson et al. (2015) — neural timescales / temporal receptive windows
- Geerligs et al. (2021) — GSBS method paper
