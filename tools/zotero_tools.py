#!/usr/bin/env python3
"""
zotero_tools.py — Zotero library management tool for the zotero-librarian agent.

Usage:
    python zotero_tools.py <command> [options]

Authentication — two modes (auto-detected):

  LOCAL MODE (preferred when Zotero desktop is running):
    Set ZOTERO_LOCAL_URL=http://localhost:23119/api  (default if Zotero is on port 23119)
    The library ID is detected automatically from the running instance.
    No API key required.

  REMOTE MODE (Zotero web API):
    1. Environment variables: ZOTERO_API_KEY, ZOTERO_LIBRARY_ID, ZOTERO_LIBRARY_TYPE
    2. .env file in the agent directory (agents/zotero-librarian/.env)
    3. .env file in this directory (tools/.env)

Commands:
    status                          Check connection and print library info
    list-collections                List all collections (JSON)
    list-items      --collection KEY [--limit N]   Items in a collection
    get-item        --key KEY       Full metadata for one item
    get-pdf         --key KEY [--output PATH]  Download PDF attachment
    extract-text    --pdf PATH [--pages N]     Extract text from PDF
    search          --query STR [--limit N]    Search within Zotero library
    create-collection --name STR [--parent KEY]  Create a new collection
    add-to-collection --item KEY --collection KEY  Add item to collection
    add-by-doi      --doi STR [--collection KEY]   Add paper by DOI
    add-by-s2id     --s2id STR [--collection KEY]  Add paper by Semantic Scholar ID
    search-semantic-scholar --query STR [--limit N] [--year-min N] [--year-max N]
    search-openalex --query STR [--limit N] [--year-min N] [--year-max N]
"""

import argparse
import json
import os
import sys
import re
import shutil
import time
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path

# Contact email sent in the User-Agent for Crossref / OpenAlex (their "polite pool").
# Override by setting CONTACT_EMAIL in your environment or .env file.
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "your.email@example.com")


# ── Auth helpers ────────────────────────────────────────────────────────────

def load_env():
    """Load .env from agent dir or tools dir (best-effort, no hard dependency)."""
    search_paths = [
        Path(__file__).parent.parent / "agents" / "zotero-librarian" / ".env",
        Path(__file__).parent / ".env",
    ]
    for p in search_paths:
        if p.exists():
            for line in p.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    os.environ.setdefault(k.strip(), v.strip())


# ── Local Zotero client (http://localhost:23119/api) ─────────────────────────

class LocalZoteroClient:
    """Wraps the Zotero local API (running Zotero desktop on localhost:23119).

    Implements the same interface used by pyzotero so the command functions
    can call either client transparently.
    """

    def __init__(self, base_url: str):
        # Detect library id from the local instance
        url = base_url.rstrip("/") + "/users/0/items?limit=1"
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                data = json.loads(resp.read())
                self.library_id = str(data[0]["library"]["id"])
                self.library_type = data[0]["library"]["type"]  # "user" or "group"
        except Exception as e:
            die(f"Cannot connect to local Zotero at {base_url}: {e}\n"
                "Make sure Zotero is running with local API enabled.")
        self.base = base_url.rstrip("/") + f"/{self.library_type}s/{self.library_id}"

    def _get(self, path: str, params: dict = None):
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        try:
            with urllib.request.urlopen(url, timeout=15) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            die(f"Zotero local API error {e.code} for {url}: {e.read().decode()}")

    def _patch(self, path: str, payload: dict, version: int):
        url = self.base + path
        data = json.dumps(payload).encode()
        req = urllib.request.Request(url, data=data, method="PATCH")
        req.add_header("Content-Type", "application/json")
        req.add_header("If-Unmodified-Since-Version", str(version))
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read()) if resp.length else {}
        except urllib.error.HTTPError as e:
            die(f"Zotero PATCH error {e.code}: {e.read().decode()}")

    def _post(self, path: str, payload):
        url = self.base + path
        data = json.dumps(payload).encode()
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            die(f"Zotero POST error {e.code}: {e.read().decode()}")

    # ── pyzotero-compatible interface ────────────────────────────────────────

    def items(self, q=None, limit=25, **kwargs):
        params = {"limit": limit}
        if q:
            params["q"] = q
        return self._get("/items", params)

    def collections(self):
        return self._get("/collections", {"limit": 100})

    def collection_items(self, key, limit=100):
        return self._get(f"/collections/{key}/items", {"limit": limit})

    def item(self, key):
        return self._get(f"/items/{key}")

    def children(self, key):
        return self._get(f"/items/{key}/children", {"limit": 50})

    def dump(self, attachment_key: str, out_path: str):
        """Copy local PDF to out_path (handles file:// hrefs from the local API)."""
        item = self.item(attachment_key)
        # The local API exposes the file path via the enclosure link
        enclosure = item.get("links", {}).get("enclosure", {})
        href = enclosure.get("href", "")
        if href.startswith("file://"):
            src = urllib.request.url2pathname(urllib.parse.urlparse(href).path)
            shutil.copy2(src, out_path)
        else:
            # Fall back to downloading via URL
            url = item["data"].get("url", "")
            if not url:
                die(f"No local file or URL for attachment {attachment_key}")
            urllib.request.urlretrieve(url, out_path)

    def create_collections(self, collection_list):
        return self._post("/collections", collection_list)

    def update_item(self, item):
        key = item["key"]
        version = item.get("version", 0)
        return self._patch(f"/items/{key}", item["data"], version)

    def create_items(self, item_list):
        return self._post("/items", item_list)


class RemoteZoteroClient:
    """Wraps the Zotero web API (api.zotero.org) using urllib — no pyzotero needed."""

    BASE = "https://api.zotero.org"

    def __init__(self, api_key: str, library_id: str, library_type: str = "user"):
        self.api_key = api_key
        self.library_id = library_id
        self.library_type = library_type
        self.base = f"{self.BASE}/{library_type}s/{library_id}"

    def _headers(self, extra=None):
        h = {
            "Zotero-API-Key": self.api_key,
            "Zotero-API-Version": "3",
            "Content-Type": "application/json",
        }
        if extra:
            h.update(extra)
        return h

    def _get(self, path: str, params: dict = None):
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers=self._headers())
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            die(f"Zotero web API GET error {e.code}: {e.read().decode()}")

    def _patch(self, path: str, payload: dict, version: int):
        url = self.base + path
        data = json.dumps(payload).encode()
        req = urllib.request.Request(url, data=data, method="PATCH",
                                     headers=self._headers({"If-Unmodified-Since-Version": str(version)}))
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read()) if resp.length else {}
        except urllib.error.HTTPError as e:
            die(f"Zotero web API PATCH error {e.code}: {e.read().decode()}")

    def _post(self, path: str, payload):
        url = self.base + path
        data = json.dumps(payload).encode()
        req = urllib.request.Request(url, data=data, method="POST", headers=self._headers())
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            die(f"Zotero web API POST error {e.code}: {e.read().decode()}")

    def items(self, q=None, limit=25, **kwargs):
        params = {"limit": limit}
        if q:
            params["q"] = q
        return self._get("/items", params)

    def collections(self):
        return self._get("/collections", {"limit": 100})

    def collection_items(self, key, limit=100):
        return self._get(f"/collections/{key}/items", {"limit": limit})

    def item(self, key):
        return self._get(f"/items/{key}")

    def children(self, key):
        return self._get(f"/items/{key}/children", {"limit": 50})

    def dump(self, attachment_key: str, out_path: str):
        """Download PDF attachment from Zotero web API."""
        url = f"{self.base}/items/{attachment_key}/file"
        req = urllib.request.Request(url, headers=self._headers())
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                with open(out_path, "wb") as f:
                    f.write(resp.read())
        except urllib.error.HTTPError as e:
            die(f"Zotero file download error {e.code}: {e.read().decode()}")

    def create_collections(self, collection_list):
        return self._post("/collections", collection_list)

    def update_item(self, item):
        key = item["key"]
        version = item.get("version", 0)
        return self._patch(f"/items/{key}", item["data"], version)

    def create_items(self, item_list):
        return self._post("/items", item_list)


def _detect_local_zotero():
    """Return base URL if local Zotero is reachable, else None."""
    candidates = [
        os.environ.get("ZOTERO_LOCAL_URL", ""),
        "http://localhost:23119/api",
    ]
    for url in candidates:
        if not url:
            continue
        try:
            urllib.request.urlopen(url.rstrip("/") + "/users/0/items?limit=1", timeout=2)
            return url
        except Exception:
            pass
    return None


def get_zotero_client():
    load_env()

    api_key = os.environ.get("ZOTERO_API_KEY")
    library_id = os.environ.get("ZOTERO_LIBRARY_ID", "")
    library_type = os.environ.get("ZOTERO_LIBRARY_TYPE", "user")

    # Prefer web API when a key is explicitly provided (supports full CRUD)
    if api_key:
        # Auto-detect library_id from local Zotero if not set
        if not library_id:
            local_url = _detect_local_zotero()
            if local_url:
                try:
                    url = local_url.rstrip("/") + "/users/0/items?limit=1"
                    with urllib.request.urlopen(url, timeout=5) as resp:
                        data = json.loads(resp.read())
                        library_id = str(data[0]["library"]["id"])
                        library_type = data[0]["library"]["type"]
                except Exception:
                    pass
        if not library_id:
            die("ZOTERO_API_KEY is set but ZOTERO_LIBRARY_ID could not be detected. "
                "Set ZOTERO_LIBRARY_ID in your .env file.")
        return RemoteZoteroClient(api_key, library_id, library_type)

    # Fall back to local API (read operations work; writes may fail)
    local_url = _detect_local_zotero()
    if local_url:
        return LocalZoteroClient(local_url)

    die(
        "No Zotero connection available.\n"
        "Either start Zotero desktop, or set ZOTERO_API_KEY (and optionally "
        "ZOTERO_LIBRARY_ID) in agents/zotero-librarian/.env"
    )


# ── Output helpers ───────────────────────────────────────────────────────────

def out(data):
    if isinstance(data, (dict, list)):
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(data)


def die(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


# ── Collection helpers ───────────────────────────────────────────────────────

def format_collection(c):
    return {
        "key": c["key"],
        "name": c["data"]["name"],
        "parent": c["data"].get("parentCollection", None),
        "num_items": c["meta"].get("numItems", 0),
    }


def format_item(item):
    d = item.get("data", {})
    creators = d.get("creators", [])
    author_strs = []
    for cr in creators:
        if cr.get("creatorType") in ("author", "editor"):
            name = cr.get("lastName", cr.get("name", ""))
            if name:
                author_strs.append(name)
    if len(author_strs) > 3:
        author_str = ", ".join(author_strs[:3]) + " et al."
    else:
        author_str = ", ".join(author_strs)

    return {
        "key": item["key"],
        "item_type": d.get("itemType", ""),
        "title": d.get("title", ""),
        "authors": author_str,
        "year": d.get("date", "")[:4] if d.get("date") else "",
        "journal": d.get("publicationTitle", d.get("bookTitle", "")),
        "doi": d.get("DOI", ""),
        "abstract": d.get("abstractNote", ""),
        "tags": [t["tag"] for t in d.get("tags", [])],
        "collections": d.get("collections", []),
        "cite_key": d.get("extra", ""),  # Zotero stores Better BibTeX key in 'extra'
        "url": d.get("url", ""),
        "zotero_version": item.get("version", ""),
    }


# ── Commands ─────────────────────────────────────────────────────────────────

def cmd_status(args):
    zot = get_zotero_client()
    info = zot.items(limit=1)
    colls = zot.collections()
    lib_id = getattr(zot, "library_id", os.environ.get("ZOTERO_LIBRARY_ID", "unknown"))
    lib_type = getattr(zot, "library_type", os.environ.get("ZOTERO_LIBRARY_TYPE", "user"))
    out({
        "status": "connected",
        "library_id": lib_id,
        "library_type": lib_type,
        "total_collections": len(colls),
        "connection": "ok",
    })


def cmd_list_collections(args):
    zot = get_zotero_client()
    colls = zot.collections()
    out([format_collection(c) for c in colls])


def cmd_list_items(args):
    if not args.collection:
        die("--collection KEY is required")
    zot = get_zotero_client()
    limit = args.limit or 100
    items = zot.collection_items(args.collection, limit=limit)
    result = []
    for item in items:
        if item["data"].get("itemType") in ("attachment", "note"):
            continue
        formatted = format_item(item)
        # Check if PDF attachment exists
        children = zot.children(item["key"])
        formatted["has_pdf"] = any(
            c["data"].get("contentType") == "application/pdf"
            for c in children
        )
        formatted["attachment_keys"] = [
            c["key"] for c in children
            if c["data"].get("contentType") == "application/pdf"
        ]
        result.append(formatted)
    out(result)


def cmd_get_item(args):
    if not args.key:
        die("--key ITEM_KEY is required")
    zot = get_zotero_client()
    item = zot.item(args.key)
    formatted = format_item(item)
    # Get children to check for PDFs and notes
    children = zot.children(args.key)
    formatted["has_pdf"] = any(
        c["data"].get("contentType") == "application/pdf" for c in children
    )
    formatted["attachment_keys"] = [
        c["key"] for c in children
        if c["data"].get("contentType") == "application/pdf"
    ]
    formatted["has_notes"] = any(
        c["data"].get("itemType") == "note" for c in children
    )
    formatted["note_keys"] = [
        c["key"] for c in children
        if c["data"].get("itemType") == "note"
    ]
    out(formatted)


def cmd_get_pdf(args):
    if not args.key:
        die("--key ITEM_KEY is required")
    zot = get_zotero_client()

    # args.key might be a parent item key or a direct attachment key
    item = zot.item(args.key)
    item_type = item["data"].get("itemType")

    if item_type == "attachment":
        attachment_key = args.key
    else:
        children = zot.children(args.key)
        pdf_children = [
            c for c in children
            if c["data"].get("contentType") == "application/pdf"
        ]
        if not pdf_children:
            die(f"No PDF attachment found for item {args.key}")
        attachment_key = pdf_children[0]["key"]

    out_path = args.output or f"/tmp/zotero_pdf_{attachment_key}.pdf"
    zot.dump(attachment_key, out_path)
    out({"status": "downloaded", "attachment_key": attachment_key, "path": out_path})


def cmd_extract_text(args):
    if not args.pdf:
        die("--pdf PATH is required")
    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        die(f"File not found: {pdf_path}")

    try:
        import pdfplumber
    except ImportError:
        die("pdfplumber not installed. Run: pip install pdfplumber")

    max_pages = args.pages or 999
    text_parts = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            if i >= max_pages:
                break
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"--- Page {i+1} ---\n{page_text}")

    full_text = "\n\n".join(text_parts)
    # Output as JSON for clean handling in scripts, or raw if --raw flag
    if getattr(args, "raw", False):
        print(full_text)
    else:
        out({"pdf": str(pdf_path), "pages_extracted": len(text_parts), "text": full_text})


def cmd_search(args):
    if not args.query:
        die("--query STR is required")
    zot = get_zotero_client()
    limit = args.limit or 25
    items = zot.items(q=args.query, limit=limit)
    result = [format_item(i) for i in items if i["data"].get("itemType") not in ("attachment", "note")]
    out(result)


def cmd_create_collection(args):
    if not args.name:
        die("--name STR is required")
    zot = get_zotero_client()
    coll_data = {"name": args.name}
    if args.parent:
        coll_data["parentCollection"] = args.parent
    result = zot.create_collections([coll_data])
    created = result.get("successful", {})
    if created:
        key = list(created.values())[0]["key"]
        out({"status": "created", "key": key, "name": args.name})
    else:
        failed = result.get("failed", {})
        die(f"Collection creation failed: {json.dumps(failed)}")


def cmd_add_to_collection(args):
    if not args.item or not args.collection:
        die("--item KEY and --collection KEY are required")
    zot = get_zotero_client()
    item = zot.item(args.item)
    item["data"]["collections"] = list(
        set(item["data"].get("collections", []) + [args.collection])
    )
    zot.update_item(item)
    out({"status": "added", "item": args.item, "collection": args.collection})


def _crossref_lookup(doi):
    """Fetch metadata from Crossref for a DOI. Returns a dict or None."""
    import urllib.request, urllib.error
    doi_clean = doi.strip().lstrip("https://doi.org/").lstrip("doi:")
    url = f"https://api.crossref.org/works/{urllib.request.quote(doi_clean, safe='/')}"
    req = urllib.request.Request(url, headers={"User-Agent": "ZoteroLibrarian/1.0 (" + CONTACT_EMAIL + ")"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
            return data.get("message", {})
    except urllib.error.HTTPError as e:
        return None
    except Exception as e:
        return None


def _crossref_to_zotero(cr):
    """Convert a Crossref work record to a Zotero journalArticle item dict."""
    authors = []
    for a in cr.get("author", []):
        authors.append({
            "creatorType": "author",
            "firstName": a.get("given", ""),
            "lastName": a.get("family", ""),
        })

    # Date
    date_parts = cr.get("published", cr.get("published-print", cr.get("published-online", {})))
    dp = date_parts.get("date-parts", [[None]])[0]
    year = str(dp[0]) if dp and dp[0] else ""
    month = f"-{dp[1]:02d}" if len(dp) > 1 and dp[1] else ""
    date_str = f"{year}{month}"

    doi = cr.get("DOI", "")
    title_list = cr.get("title", [""])
    title = title_list[0] if title_list else ""
    journal_list = cr.get("container-title", [""])
    journal = journal_list[0] if journal_list else ""
    abstract = cr.get("abstract", "")
    # Strip HTML tags from abstract (Crossref sometimes includes them)
    abstract = re.sub(r"<[^>]+>", "", abstract)
    volume = cr.get("volume", "")
    issue = cr.get("issue", "")
    pages = cr.get("page", "")
    url = cr.get("URL", f"https://doi.org/{doi}" if doi else "")

    return {
        "itemType": "journalArticle",
        "title": title,
        "creators": authors,
        "abstractNote": abstract.strip(),
        "publicationTitle": journal,
        "volume": volume,
        "issue": issue,
        "pages": pages,
        "date": date_str,
        "DOI": doi,
        "url": url,
        "accessDate": "",
        "tags": [],
        "collections": [],
        "relations": {},
    }


def cmd_add_by_doi(args):
    if not args.doi:
        die("--doi STR is required")
    zot = get_zotero_client()

    # Check if DOI already in library
    existing = zot.items(q=args.doi, limit=5)
    for e in existing:
        if e["data"].get("DOI", "").lower() == args.doi.lower().strip():
            key = e["key"]
            msg = {"status": "already_in_library", "key": key, "title": e["data"].get("title", "")}
            if args.collection:
                e["data"]["collections"] = list(set(e["data"].get("collections", []) + [args.collection]))
                zot.update_item(e)
                msg["added_to_collection"] = args.collection
            out(msg)
            return

    cr = _crossref_lookup(args.doi)
    if not cr:
        die(f"Could not retrieve metadata for DOI: {args.doi}. Check the DOI or add manually.")

    item_data = _crossref_to_zotero(cr)
    if args.collection:
        item_data["collections"] = [args.collection]

    result = zot.create_items([item_data])
    created = result.get("successful", {})
    if created:
        key = list(created.values())[0]["key"]
        out({"status": "added", "key": key, "title": item_data["title"], "doi": args.doi})
    else:
        failed = result.get("failed", {})
        die(f"Failed to add item: {json.dumps(failed)}")


def cmd_add_by_s2id(args):
    if not args.s2id:
        die("--s2id STR is required")

    import urllib.request
    url = f"https://api.semanticscholar.org/graph/v1/paper/{args.s2id}?fields=title,authors,year,externalIds,abstract,venue,journal"
    req = urllib.request.Request(url, headers={"User-Agent": "ZoteroLibrarian/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            paper = json.loads(resp.read())
    except Exception as e:
        die(f"Semantic Scholar lookup failed: {e}")

    doi = paper.get("externalIds", {}).get("DOI", "")
    if doi:
        # Prefer DOI-based addition for better metadata
        class FakeDOIArgs:
            pass
        doi_args = FakeDOIArgs()
        doi_args.doi = doi
        doi_args.collection = args.collection
        cmd_add_by_doi(doi_args)
        return

    # No DOI — build Zotero item from S2 metadata
    zot = get_zotero_client()
    authors = [
        {"creatorType": "author", "firstName": "", "lastName": a["name"]}
        for a in paper.get("authors", [])
    ]
    journal_info = paper.get("journal", {}) or {}
    journal = journal_info.get("name", paper.get("venue", ""))
    item_data = {
        "itemType": "journalArticle",
        "title": paper.get("title", ""),
        "creators": authors,
        "abstractNote": paper.get("abstract", ""),
        "publicationTitle": journal,
        "date": str(paper.get("year", "")),
        "DOI": "",
        "url": f"https://www.semanticscholar.org/paper/{args.s2id}",
        "tags": [],
        "collections": [args.collection] if args.collection else [],
        "relations": {},
    }
    result = zot.create_items([item_data])
    created = result.get("successful", {})
    if created:
        key = list(created.values())[0]["key"]
        out({"status": "added", "key": key, "title": item_data["title"], "s2id": args.s2id})
    else:
        die(f"Failed to add item: {json.dumps(result.get('failed', {}))}")


def cmd_search_semantic_scholar(args):
    if not args.query:
        die("--query STR is required")

    import urllib.request, urllib.parse
    limit = args.limit or 20
    fields = "title,authors,year,externalIds,abstract,venue,journal,citationCount,isOpenAccess,openAccessPdf"
    params = urllib.parse.urlencode({"query": args.query, "limit": limit, "fields": fields})
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?{params}"

    req = urllib.request.Request(url, headers={"User-Agent": "ZoteroLibrarian/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
    except Exception as e:
        die(f"Semantic Scholar search failed: {e}")

    results = []
    for p in data.get("data", []):
        authors = [a["name"] for a in p.get("authors", [])]
        if len(authors) > 3:
            author_str = ", ".join(authors[:3]) + " et al."
        else:
            author_str = ", ".join(authors)
        doi = p.get("externalIds", {}).get("DOI", "")
        pdf_url = (p.get("openAccessPdf") or {}).get("url", "")
        year = p.get("year")
        # Filter by year if requested
        if args.year_min and year and year < args.year_min:
            continue
        if args.year_max and year and year > args.year_max:
            continue
        results.append({
            "s2id": p["paperId"],
            "title": p.get("title", ""),
            "authors": author_str,
            "year": year,
            "venue": p.get("venue", ""),
            "doi": doi,
            "abstract": (p.get("abstract") or "")[:500] + ("..." if len(p.get("abstract") or "") > 500 else ""),
            "citations": p.get("citationCount", 0),
            "open_access": p.get("isOpenAccess", False),
            "pdf_url": pdf_url,
        })

    out({"query": args.query, "total_returned": len(results), "results": results})


def cmd_search_openalex(args):
    if not args.query:
        die("--query STR is required")

    import urllib.request, urllib.parse
    limit = args.limit or 20
    params = {"search": args.query, "per-page": limit,
              "select": "id,title,authorships,publication_year,primary_location,doi,abstract_inverted_index,cited_by_count,open_access"}
    if args.year_min:
        params["filter"] = f"publication_year:>{args.year_min - 1}"

    url = f"https://api.openalex.org/works?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "ZoteroLibrarian/1.0 (mailto:" + CONTACT_EMAIL + ")"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
    except Exception as e:
        die(f"OpenAlex search failed: {e}")

    def reconstruct_abstract(inv_index):
        """Reconstruct abstract from OpenAlex inverted index."""
        if not inv_index:
            return ""
        positions = {}
        for word, pos_list in inv_index.items():
            for pos in pos_list:
                positions[pos] = word
        return " ".join(positions[i] for i in sorted(positions))

    results = []
    for w in data.get("results", []):
        authors = [a["author"]["display_name"] for a in w.get("authorships", [])
                   if a.get("author")]
        if len(authors) > 3:
            author_str = ", ".join(authors[:3]) + " et al."
        else:
            author_str = ", ".join(authors)
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        year = w.get("publication_year")
        if args.year_max and year and year > args.year_max:
            continue
        venue = (w.get("primary_location") or {}).get("source", {})
        venue_name = (venue or {}).get("display_name", "") if venue else ""
        abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
        results.append({
            "openalex_id": w["id"],
            "title": w.get("title", ""),
            "authors": author_str,
            "year": year,
            "venue": venue_name,
            "doi": doi,
            "abstract": abstract[:500] + ("..." if len(abstract) > 500 else ""),
            "citations": w.get("cited_by_count", 0),
            "open_access": (w.get("open_access") or {}).get("is_oa", False),
        })

    out({"query": args.query, "total_returned": len(results), "results": results})


# ── Argument parser ──────────────────────────────────────────────────────────

def build_parser():
    p = argparse.ArgumentParser(
        description="Zotero library management tool for the zotero-librarian agent"
    )
    sub = p.add_subparsers(dest="command")

    sub.add_parser("status")
    sub.add_parser("list-collections")

    li = sub.add_parser("list-items")
    li.add_argument("--collection", metavar="KEY")
    li.add_argument("--limit", type=int)

    gi = sub.add_parser("get-item")
    gi.add_argument("--key", metavar="KEY")

    gp = sub.add_parser("get-pdf")
    gp.add_argument("--key", metavar="KEY")
    gp.add_argument("--output", metavar="PATH")

    et = sub.add_parser("extract-text")
    et.add_argument("--pdf", metavar="PATH")
    et.add_argument("--pages", type=int)
    et.add_argument("--raw", action="store_true")

    sr = sub.add_parser("search")
    sr.add_argument("--query", metavar="STR")
    sr.add_argument("--limit", type=int)

    cc = sub.add_parser("create-collection")
    cc.add_argument("--name", metavar="STR")
    cc.add_argument("--parent", metavar="KEY")

    atc = sub.add_parser("add-to-collection")
    atc.add_argument("--item", metavar="KEY")
    atc.add_argument("--collection", metavar="KEY")

    abd = sub.add_parser("add-by-doi")
    abd.add_argument("--doi", metavar="STR")
    abd.add_argument("--collection", metavar="KEY")

    abs2 = sub.add_parser("add-by-s2id")
    abs2.add_argument("--s2id", metavar="STR")
    abs2.add_argument("--collection", metavar="KEY")

    ss = sub.add_parser("search-semantic-scholar")
    ss.add_argument("--query", metavar="STR")
    ss.add_argument("--limit", type=int)
    ss.add_argument("--year-min", type=int, dest="year_min")
    ss.add_argument("--year-max", type=int, dest="year_max")

    oa = sub.add_parser("search-openalex")
    oa.add_argument("--query", metavar="STR")
    oa.add_argument("--limit", type=int)
    oa.add_argument("--year-min", type=int, dest="year_min")
    oa.add_argument("--year-max", type=int, dest="year_max")

    return p


COMMANDS = {
    "status": cmd_status,
    "list-collections": cmd_list_collections,
    "list-items": cmd_list_items,
    "get-item": cmd_get_item,
    "get-pdf": cmd_get_pdf,
    "extract-text": cmd_extract_text,
    "search": cmd_search,
    "create-collection": cmd_create_collection,
    "add-to-collection": cmd_add_to_collection,
    "add-by-doi": cmd_add_by_doi,
    "add-by-s2id": cmd_add_by_s2id,
    "search-semantic-scholar": cmd_search_semantic_scholar,
    "search-openalex": cmd_search_openalex,
}


if __name__ == "__main__":
    parser = build_parser()
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)
    fn = COMMANDS.get(args.command)
    if not fn:
        die(f"Unknown command: {args.command}")
    fn(args)
