# LitReviewKit

A small, self-contained system for running literature reviews with an AI assistant — from searching
databases all the way to a curated, well-noted reference library. It is built as two
[Claude Code](https://claude.com/claude-code) agents, but the routines work with any capable
assistant, or by hand (see `HANDBOOK.md`).

It started life as a working setup inside a computational-neuroscience PhD, and has been distilled
and de-personalised so you can drop it into your own research and make it yours.

---

## What it does

- **Searches** Semantic Scholar, OpenAlex, and PubMed, with snowball (citation-tracing) searching.
- **Screens** results and keeps a cumulative **search log** so you never run the same search twice.
- **Writes structured per-paper notes** — a consistent template (core question, summary, methods,
  findings, limitations, relevance to *your* projects, connections, key quote) you can write a
  manuscript from months later.
- **Synthesises themes** across a set of papers — consensus, tensions, and the open questions where
  your next contribution lives.
- **Curates Zotero** — builds and populates collections, extracts text from PDFs, and keeps an
  index of everything noted.

## What's inside

```
LitReviewKit/
├── README.md            ← you are here
├── SETUP.md             ← 15-minute setup
├── HANDBOOK.md          ← the routines in plain prose (use with any tool, or by hand)
├── CLAUDE.md            ← kit-level instructions (auto-loaded by Claude Code)
├── shared/              ← CUSTOMISE THESE before first use
│   ├── researcher_profile.md   ← who you are + your projects
│   ├── domain_knowledge.md     ← your field's theories/methods/venues
│   └── note_conventions.md     ← how notes are written (fidelity, hedging)
├── agents/
│   ├── literature-reviewer/    ← discovery: searching + screening
│   │   ├── CLAUDE.md
│   │   └── memory/             ← search log, note index, notes, sessions
│   └── zotero-librarian/       ← the library: collections + deep notes
│       ├── CLAUDE.md
│       ├── .env.example
│       ├── memory/             ← search log, registries, sessions
│       └── notes/              ← papers/ and themes/
├── templates/           ← copy-paste note / theme / overview templates
│   ├── paper_note.md
│   ├── EXAMPLE_paper_note_filled.md   ← a real, sanitised note at full quality
│   ├── theme_note.md
│   └── collection_overview.md
└── tools/
    └── zotero_tools.py  ← self-contained Zotero + search CLI (pure stdlib + pdfplumber)
```

## Two ways to use it

1. **As Claude Code agents (richest).** Open Claude Code in an agent directory; it loads the agent's
   role, your profile, and your domain knowledge automatically, and can drive the Zotero tool
   itself. See `SETUP.md`.
2. **As a handbook (tool-agnostic).** Follow the routines and copy the templates in `HANDBOOK.md`
   with any assistant, or manually. No setup beyond reading.

## Get started

1. Read `SETUP.md` (≈15 min) — install one dependency, connect Zotero, fill in the two shared files.
2. Skim `HANDBOOK.md` for the routines and example prompts.
3. Open an agent and try noting a collection or running a search.

## The one thing that matters most

**Fill in `shared/researcher_profile.md` and `shared/domain_knowledge.md`.** The agents are generic
until you do. Those two files are what let every note end with a sharp, specific "why this matters
to *your* work" instead of a vague one. Everything else is plumbing.

---

*Distilled from a personal research setup. The neuroscience left in the example files is just that —
an example. Swap it for your own field and the system is yours.*
