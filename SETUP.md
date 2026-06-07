# Setup

Fifteen minutes, most of it filling in two files. You need [Claude Code](https://claude.com/claude-code)
installed and (for the librarian) Zotero.

---

## 1. Put the kit somewhere sensible

Drop the `LitReviewKit/` folder wherever you keep projects, e.g. `~/Projects/LitReviewKit/`. Nothing
is hardcoded to a path, so any location works.

## 2. Install the tool dependency (one line)

The Zotero CLI is pure Python standard library except for PDF text extraction:

```bash
pip install pdfplumber
```

Skip this only if you never need full-text extraction from PDFs (searching, collections, metadata,
and adding-by-DOI all work without it).

## 3. Point Zotero at the tool

**Local mode (recommended — no API key).** Run the Zotero 7 desktop app. Enable its local API:
Settings → Advanced → "Allow other applications on this computer to communicate with Zotero"
(on by default in Zotero 7). Then check the connection:

```bash
cd LitReviewKit
python3 tools/zotero_tools.py status
```

You should see your library info. In local mode `get-pdf` reads PDFs straight from Zotero storage —
no downloads.

**Remote mode (fallback).** If you'd rather use the web API, copy the example env file and fill it in:

```bash
cp agents/zotero-librarian/.env.example agents/zotero-librarian/.env
```

Get an API key at <https://www.zotero.org/settings/keys/new> and your numeric library ID from the
same page. Optionally add `CONTACT_EMAIL=you@example.com` to the `.env` (sent to Crossref/OpenAlex
for more reliable lookups).

## 4. Customise the shared layer — this is the important step

The agents are generic until you tell them who you are. Edit:

- **`shared/researcher_profile.md`** — your identity, your core question, your methods, and a table
  of your active projects. This is what lets the agents write a meaningful "Relevance to your work"
  for every paper. (A neuroscience example is included; delete it once you've written yours.)
- **`shared/domain_knowledge.md`** — your field's core theories, standard methods, key datasets,
  journal tiers, and foundational citations. Keep the section structure; swap the content.

`shared/note_conventions.md` you can usually leave as-is — set your spelling preference (British vs
American) in the profile and the agents follow it.

## 5. Run an agent

```bash
cd agents/zotero-librarian   # or agents/literature-reviewer
claude
```

The whole instruction hierarchy loads automatically. Try: *"Check the Zotero connection, then note
the papers in my collection called X."* See `HANDBOOK.md` for the full set of routines and example
prompts.

---

## Troubleshooting

- **`status` can't connect (local):** is the Zotero desktop app actually running, and the local API
  enabled? Restart Zotero after toggling the setting.
- **`pdfplumber not installed`:** run `pip install pdfplumber` (step 2).
- **Search returns nothing / rate-limited:** Semantic Scholar throttles unauthenticated requests;
  wait and retry, or set `CONTACT_EMAIL` for the OpenAlex polite pool.
- **Agent doesn't seem to know your field:** you haven't filled in the shared layer (step 4). The
  agent reads those files at session start.
