# The Literature Review Handbook

The routines behind LitReviewKit, written so you can follow them with any capable AI assistant — or
by hand — without opening Claude Code. If you *are* using the Claude Code agents, this is still the
best single read for understanding what they do and how to prompt them.

The philosophy in one line: **a literature review is not a pile of summaries — it's a curated base
of faithful notes plus a memory of what you've already searched, organised so your future self can
write from it.**

---

## The shape of the system

Two roles, one shared discipline.

- **Discovery** — finding and screening papers across databases, and *remembering* every search so
  you never repeat one. (The `literature-reviewer` agent.)
- **The library** — turning kept papers into deep, structured notes; synthesising themes; curating
  collections. (The `zotero-librarian` agent.)

Three habits hold it together, and they are what make this more than "ask the AI to summarise a PDF":

1. **A profile and a domain file** so relevance is judged against *your* work, not in the abstract.
2. **A search log** so discovery is cumulative, not repetitive.
3. **A fixed note format** so notes are comparable, faithful, and writable-from later.

---

## Before anything: the two files you fill in

Open `shared/researcher_profile.md` and `shared/domain_knowledge.md` and make them yours.

- **Profile** = who you are, your core question, the methods you run, and a table of your active
  projects. This is the single highest-leverage thing in the kit: it's what turns a generic
  "this paper is about X" into "this is directly relevant to *your ProjectY* because…".
- **Domain knowledge** = your field's theories, standard methods, key datasets, journal tiers, and
  foundational citations. It's what lets the assistant trace a method to its origin paper and weigh
  a venue correctly.

Skip these and you get competent but generic notes. Fill them in and the notes start working for you.

---

## Routine 1 — A literature search

**Goal:** find what exists on a question, screen it, and record the search so it's never repeated.

1. **Read the search log first** (`memory/search_log.md`). Has this ground been covered? Refine
   rather than repeat.
2. **Write the query plan down** before running it: is this *broad* (map a field) or *targeted*
   (one method/paper)? Which databases? What date range? For a "has this been done / am I scooped?"
   search, weight recent preprints (bioRxiv / arXiv / PsyArXiv) heavily — that's where competitive
   risk lives.
3. **Run and screen.** Search, then screen by title and abstract. Keep the candidates; note why you
   dropped the rest if the kept set is small.
4. **Write a note for each kept paper** (Routine 3).
5. **Log the search — always.** Even a search that found nothing is information; record it so you
   don't run it again. Use the search-log entry format below.

**Tools.** With the kit: `python3 tools/zotero_tools.py search-semantic-scholar --query "..."` or
`search-openalex` (structured JSON, adds nothing to your library). With any assistant: ask it to
search Semantic Scholar / OpenAlex / PubMed and return title + authors + year + journal + DOI +
abstract for each hit.

**Search-log entry:**

```markdown
## YYYY-MM-DD | ProjectName | Database(s)
**Context:** why this search was run.
**Query/queries:** exact strings.
**Filters:** date range, language, peer-reviewed.
**Results:** N returned, N screened, N retained.
**Retained:** [dois / cite keys] → links to the notes.
**Notes:** what it revealed — gaps, surprises, dead ends. For a scooping check, state plainly
whether the gap is open and who the nearest prior work is.
```

---

## Routine 2 — Snowball search from a seed paper

When you have one key paper and want its neighbourhood:

1. **Backward:** go through its reference list for the foundational and directly-related work.
2. **Forward:** find papers that cite it (Semantic Scholar and OpenAlex both expose citing papers)
   — this surfaces newer work and where the idea travelled.
3. Screen both directions as in Routine 1, note the keepers, log it.

This is how you go from "I have one good paper" to "I understand the conversation it sits in."

---

## Routine 3 — Writing a paper note

The heart of the system. One note per paper, always the same shape, copied from
`templates/paper_note.md`. Save as `CITEKEY.md` where the cite key is `lastNameYEAR_firstword`
(e.g. `baldassano2017_discovering`).

The template sections: **frontmatter** (title, authors, year, journal, DOI, relevance, tags,
`source: full-text | abstract-only`) then **Core Question · Summary · Methods · Key Findings ·
Limitations · Relevance to [your project] · Connections to Other Papers · Key Quote**.

See `templates/EXAMPLE_paper_note_filled.md` for a real, sanitised note written to this template at
full quality — the clearest way to grasp the target before you write your own.

What makes a note good rather than a glorified abstract — the rules from `note_conventions.md`:

- **Read it, or flag that you didn't.** Wrote it from the abstract only? Set `source: abstract-only`
  and drop the Methods detail. Never pretend to a depth you don't have.
- **Summary = what the authors claim**, not what you wish they'd found. Your reading goes in the
  *Relevance* section, clearly separated from the *Summary*.
- **Relevance is the payoff.** Name your project. Say what the paper supports, challenges, or opens
  up for *you*. This section is why the profile file exists.
- **Calibrate the verbs.** *Suggests / is consistent with* for supportive-but-not-proof; *cannot
  rule out* for limitations; reserve *demonstrates / establishes* for strong, replicated findings.
  Avoid *proves*.
- **Flag small samples** (N < 20), **flag preprints**, **distinguish reviews from primary research**.
- **Pull one or two verbatim quotes** worth keeping exactly, with section/page.
- **Connections:** link to other notes — `→ otherCiteKey.md — how they relate`. These links are what
  later become a theme note.

---

## Routine 4 — Writing a theme note

Once several papers on a topic are noted, synthesise them. Copy `templates/theme_note.md`, save as
`themes/THEME_SLUG.md`.

A theme note is **not** a literature-review section — it's the working synthesis you draft *from*.
Its sections: **What these papers share · Points of consensus · Points of tension or debate · How
the methods differ · What they leave open · Synthesis paragraph · Papers (brief)**.

- The most valuable section is **What they leave open** — the gaps are where your next paper or
  experiment lives. Spend effort here.
- In **tension/debate**, name which papers sit on which side. Don't smooth disagreement into a bland
  consensus.
- The **Synthesis paragraph** should read like prose you could lift into a manuscript: precise,
  hedged where warranted, opinionated where the evidence supports it.

---

## Routine 5 — Curating a Zotero collection

Two entry points.

**Build from your existing library.** Search the library for a topic, select the relevant items
(flag any low-confidence picks for yourself to confirm), create a collection, add them, and write a
collection overview (`templates/collection_overview.md`) grouping the papers into thematic clusters
with relevance ratings and a reading-priority list.

**Build from a search.** Run Routine 1, but **review the candidate list before adding anything to
Zotero** — this screening step is mandatory, never bulk-add unseen. Then add the confirmed papers
(by DOI or Semantic Scholar ID), create the collection, and note every item.

**Noting a whole collection** (with the kit's tool): list the items, and for each not yet noted,
pull metadata, fetch the PDF and extract its text if present (else note from the abstract and flag
it), write the paper note. When all are noted, write the collection overview and one or more theme
notes. Track progress in `collection_registry.md` so you can resume without re-noting.

Relevant CLI commands:

```bash
python3 tools/zotero_tools.py status
python3 tools/zotero_tools.py list-collections
python3 tools/zotero_tools.py list-items --collection KEY
python3 tools/zotero_tools.py get-item --key ITEMKEY
python3 tools/zotero_tools.py get-pdf --key ITEMKEY        # → /tmp/zotero_pdf_ITEMKEY.pdf
python3 tools/zotero_tools.py extract-text --pdf /tmp/zotero_pdf_ITEMKEY.pdf
python3 tools/zotero_tools.py add-by-doi --doi 10.xxxx/xxxxx --collection KEY
```

---

## The memory discipline (don't skip this)

The system compounds in value only if you keep its memory. Each agent/folder maintains:

- **`search_log.md`** — every search, appended newest-first. Read before searching, write after.
- **`note_index.md`** — one row per note, so coverage is visible at a glance.
- **`collection_registry.md`** (library only) — which collections are noted and how far.
- **`sessions/YYYY-MM-DD_*.md`** — a short record per work session: what you did, what you decided,
  what you deferred.

At the **start** of a session, read the log and the latest session file. At the **end**, update the
log and index and write a session file. This is the difference between a tool you use once and a
literature base that gets more useful every month.

---

## Example prompts (if you're using the Claude Code agents)

- *"Read the search log, then run a Semantic Scholar + OpenAlex search for [topic], 2020–present.
  Screen the results, show me the candidates, and tell me whether this looks scooped."*
- *"Note every paper in my Zotero collection 'X' that isn't already noted. Fetch PDFs where
  available; flag abstract-only ones. Then write a collection overview with thematic clusters."*
- *"Snowball from [paper]: pull its key references and the papers citing it, screen them against my
  projects, and note the keepers."*
- *"Write a theme note synthesising the notes tagged [tag] — focus on what they leave open."*
- *"Build a Zotero collection for [topic] from papers already in my library, and give me a
  reading-priority list for getting up to speed before a meeting."*

Using a different assistant? The same prompts work — just paste in `shared/researcher_profile.md`
and `shared/domain_knowledge.md` first, and the relevant template, so it has your context and the
note format.
