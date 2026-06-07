# LitReviewKit — Literature Review Agent System

A two-agent Claude Code system for running literature reviews end to end: searching databases,
screening, writing structured per-paper notes, synthesising themes, and curating a Zotero library.

> **First time here?** Read `README.md` for the overview, `SETUP.md` to get running, and
> `HANDBOOK.md` for the routines written out in plain prose (no Claude Code needed to follow them).
> Before first use, fill in `shared/researcher_profile.md` and `shared/domain_knowledge.md` — that
> customisation is what makes the notes useful to *you*.

---

## The two agents

| Agent | Directory | Use it for |
|---|---|---|
| **literature-reviewer** | `agents/literature-reviewer/` | Discovery: searching Semantic Scholar / OpenAlex / PubMed, snowball searching, screening, tracking what's been searched. |
| **zotero-librarian** | `agents/zotero-librarian/` | The library: Zotero collections, PDF extraction, deep per-paper notes, theme notes, building collections. |

They share the same note formats and search-log format, so notes move freely between them. Use the
literature-reviewer to *find and screen*, the zotero-librarian to *file and deeply note*. Either can
be used alone.

## Shared layer (customise before first use)

| File | What it is |
|---|---|
| `shared/researcher_profile.md` | Who you are and what you're working on. **Fill this in.** |
| `shared/domain_knowledge.md` | Your field's theories, methods, datasets, venues. **Customise.** |
| `shared/note_conventions.md` | How notes are written (fidelity, hedging, quoting). Usually fine as-is. |

Each agent's `CLAUDE.md` `@import`s all three, so they load automatically when you open Claude Code
in an agent directory.

## How to run it

Open Claude Code in the agent directory you need; the full instruction hierarchy loads
automatically (`~/.claude/CLAUDE.md` → this file → the agent's `CLAUDE.md` → the three shared files):

```bash
cd LitReviewKit/agents/zotero-librarian
claude
```

## Memory model

Each agent keeps its own memory under `agents/<agent>/memory/`: a `search_log.md`, a `note_index.md`
(plus `collection_registry.md` for the librarian), and dated session files under `sessions/`. The
agents read these at the start of a session and update them at the end. Paper notes live in
`memory/notes/` (literature-reviewer) or `notes/papers/` and `notes/themes/` (zotero-librarian).

## Tool

`tools/zotero_tools.py` — a self-contained Python CLI for Zotero (local or web API) plus Semantic
Scholar / OpenAlex search. Pure standard library except PDF extraction (`pip install pdfplumber`).
Run `python3 tools/zotero_tools.py status` to check the connection.
