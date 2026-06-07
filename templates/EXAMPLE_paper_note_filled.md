<!--
A real, filled-in paper note so you can see the template at full quality rather than blank.
(The kit's author used one of his own papers here, which is a fun way to see how it reads.)
Everything factual — Core Question, Summary, Methods, Key Findings, Limitations, Key Quote — is
drawn from the actual manuscript. Only the "Relevance to your work" section is illustrative: it's
written against two made-up downstream projects to show the pattern, since that section is
necessarily personal. Notice how specific it gets — naming projects, saying what the paper supports
vs. what it opens up, linking to sibling notes. That specificity is the whole point, and it only
happens because the researcher's profile told the agent what those projects are.

Delete this file once you've got the idea.
-->
---
title: "Multi-Scale Anti-Correlated Neural States Dominate Naturalistic Whole-Brain Activity"
authors: Gözükara, Oetringer, Ahmad, Geerligs
year: 2025
journal: eLife (under revision; bioRxiv preprint)
cite_key: gozukara2025_multiscale
relevance: high
tags: [naturalistic-fMRI, neural-states, anti-correlation, DMN, TPN, event-segmentation, GSBS, multi-scale]
source: full-text
---

## Core Question
Do anti-correlated neural states form a systematic, domain-general organisational principle of
naturalistic brain activity across both global (whole-brain) and local (regional) spatial scales —
and are their transitions driven by changes in the stimulus?

## Summary
Using three naturalistic fMRI datasets, the authors quantify anti-correlation in global and local
neural states during continuous viewing and listening, and test how the two scales relate to each
other and to stimulus changes. They show that naturalistic brain activity carries an
anti-correlational structure spanning both scales. Globally, ongoing dynamics are dominated by two
antagonistic states corresponding to Default Mode Network (DMN) and Task-Positive Network (TPN)
configurations, with a third transitional state mediating between them. Locally, anti-correlated
states track periods of relatively high versus low activity, driven by subsets of voxels
systematically anti-correlated with their region's dominant pattern. This antagonism is tied to the
stimulus: changes tend to trigger a switch to the TPN state globally and to high-activity states
locally, with a modality-specific signature (visual changes drive transitions in visual cortex,
auditory changes in auditory/language areas). Because the pattern replicates across audiovisual and
purely auditory datasets, the authors argue anti-correlated states are a domain-general principle —
a convergent solution to maintaining stable internal representations while staying responsive to
meaningful change.

## Methods
- **Datasets (3):** StudyForrest — 15 participants watching *Forrest Gump* (3T fMRI); CamCAN — 265
  adults (aged 18–50) viewing an 8-minute edit of Hitchcock's *Bang! You're Dead*; Narrattention —
  54 participants listening to three ~10-minute Dutch audio narratives (purely auditory replication).
- **Parcellation:** Schaefer 400-parcel atlas; ROI × time series from voxel-averaged BOLD.
- **State detection:** "meta" temporal correlation matrices over time; anti-correlated global states
  (DMN / TPN / transitional) and local high/low-activity states extracted from their structure.
- **Bimodality:** Hartigan dip-test applied to per-timepoint meta-correlation values to test for
  two-state structure.
- **Alignment:** whole-brain searchlight hyperalignment (PyMVPA) for StudyForrest, to resolve fine
  spatial detail; the coarser pattern is present without hyperalignment too.
- **Stimulus link:** state-occupancy changes time-locked to annotated event boundaries; significance
  by permutation with FDR correction.

## Key Findings
1. Naturalistic activity shows anti-correlated structure at both global and local scales, replicated
   across all three datasets (including the auditory-only Narrattention).
2. Global dynamics are dominated by two antagonistic DMN- and TPN-like states plus a third
   transitional state mediating between them.
3. Local anti-correlated states correspond to high- vs. low-activity periods, driven by voxel
   subsets anti-correlated with their area's dominant pattern.
4. Stimulus changes trigger a switch to the TPN state globally and to high-activity states locally;
   dorsal attention network (DAN) regions show the strongest alignment between local and global
   transitions.
5. Local transitions are modality-specific: visual changes drive visual-cortex transitions,
   auditory changes drive auditory/language-area transitions.
6. Cross-dataset consistency (audiovisual + auditory) indicates a domain-general organisational
   principle rather than a stimulus- or modality-specific artefact.

## Limitations
- The global event-boundary effect did not reach significance in CamCAN, likely due to the short
  (8-minute) stimulus — boundary effects depend on stimulus duration.
- The cross-scale overlap region was not identical across datasets (DAN for StudyForrest and
  Narrattention; ventral/VAN for CamCAN), so the precise "initiator" of cascading transitions may be
  stimulus-dependent.
- Hyperalignment sharpens the local picture in StudyForrest but is not available for all datasets,
  so fine spatial detail is unevenly resolved across the three.
- The functional interpretation (a convergent stability–flexibility solution) is a proposal
  consistent with the data, not something the correlational design establishes directly.

## Relevance to your work
*(Illustrative — written here against two example downstream projects to show the pattern.)*

For **StateTransitions** (a project modelling what triggers neural state changes), this paper is
foundational rather than supporting: it establishes that transitions are organised along an
anti-correlated DMN/TPN axis and that DAN regions sit at the cross-scale hinge — which gives that
project both a target structure to model and a concrete prediction (DAN should lead the cascade). For
**AffectiveBoundaries** (emotion-driven event boundaries in naturalistic film), it's more of a scaffold
plus an open door: the TPN-switch-at-boundaries result is the neutral baseline against which an
emotional-boundary effect would be compared, and the unresolved CamCAN null raises the question that
project could answer — does *emotional* salience drive the global switch even when a short or
low-salience stimulus does not? That contrast is a candidate contribution.

## Connections to Other Papers
→ baldassanoDiscovering2017.md — establishes discrete neural states in naturalistic fMRI (HMM); this
paper extends that picture with the anti-correlated, multi-scale structure of those states
→ geerligsPartially2022.md — nested neural state hierarchy across the cortex; the local-scale states
here sit within that hierarchy
→ foxAnticorrelated2005.md — original TPN/DMN anti-correlation in resting state; this paper shows the
antagonism is a dynamic, stimulus-locked feature of naturalistic activity, not just a static average
→ clewettEmotionalArousalLingers2025.md — behavioural boundary effects that an emotional extension of
this work could probe at the neural level

## Key Quote
"We propose that anti-correlated dynamics functionally represent a convergent solution to the
fundamental challenge of maintaining coherent internal representations while remaining responsive to
meaningful changes in the environment."
