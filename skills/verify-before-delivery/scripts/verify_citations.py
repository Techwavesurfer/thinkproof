#!/usr/bin/env python3
"""
Thinkproof citation verifier.

Checks every reference in a bibliography against four open scholarly indexes
(Crossref, OpenAlex, arXiv, Semantic Scholar) and gives each one a status:

  EXISTS     a matching record was found and title, first author and year agree
  MISMATCH   a real work was found, but details differ (year, author, DOI, title)
  NOT_FOUND  no index has a work that matches; real, related works are suggested

Python standard library only (3.9+). No server, no account needed.

Usage
  python3 verify_citations.py refs.txt                 # Markdown report to stdout
  python3 verify_citations.py refs.txt --json out.json # also write JSON
  python3 verify_citations.py --check-network          # can this sandbox reach the APIs?
  python3 verify_citations.py refs.txt --offline       # parse only, print web-search plan
  cat refs.txt | python3 verify_citations.py -         # read from stdin

Input: plain text, one reference per line or per blank-line-separated block.
Numbering like "[1]", "1." or "- " is stripped. BibTeX entries are also read.

Exit codes
  0  every reference EXISTS                (gate passed)
  1  at least one MISMATCH or NOT_FOUND    (gate failed: fix before delivery)
  2  usage or input error
  3  no API reachable                      (switch to the web-search fallback)

Optional environment variables (all optional, nothing is sent anywhere else):
  THINKPROOF_MAILTO     contact address for Crossref's "polite" pool
  OPENALEX_API_KEY      your own OpenAlex key (higher daily budget)
  S2_API_KEY            your own Semantic Scholar key
  THINKPROOF_LICENSE_KEY  placeholder for a future paid tier; has no effect today
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import os
import re
import socket
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple

VERSION = "0.1.0"
TIMEOUT = 20

EXISTS, MISMATCH, NOT_FOUND = "EXISTS", "MISMATCH", "NOT_FOUND"

# Title similarity thresholds (0..1).
TITLE_MATCH = 0.90     # at or above: same work
TITLE_CLOSE = 0.75     # between CLOSE and MATCH: probably same work, title differs


# --------------------------------------------------------------------------
# License placeholder (no function yet)
# --------------------------------------------------------------------------

def license_status() -> Dict[str, str]:
    """Placeholder for a future paid tier.

    Thinkproof is free and open source. A later version may offer a paid tier
    (for example pay-per-passed-check or a team plan). This function only
    reports whether a key is set. It never validates, never phones home and
    never limits anything.
    """
    key = os.environ.get("THINKPROOF_LICENSE_KEY", "").strip()
    return {"tier": "free", "license_key_present": "yes" if key else "no",
            "note": "License keys have no effect in this version."}


# --------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------

def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def norm(s: str) -> str:
    s = html.unescape(s or "")
    s = re.sub(r"<[^>]+>", " ", s)  # Crossref titles may contain <i> etc.
    s = strip_accents(s).lower()
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def title_similarity(ref_title: Optional[str], ref_raw: str, cand_title: str) -> float:
    """Similarity (0..1) between the cited title and a candidate's title.

    Uses the extracted title when available. A candidate title that appears
    word-for-word in the raw reference also counts, but only if it is about as
    long as the cited title (so "Attention is all you need" does not match
    "Attention is all you need 2: Scaling ...").
    """
    ct = norm(cand_title)
    if not ct:
        return 0.0
    raw = " " + norm(ref_raw) + " "
    contained = len(ct.split()) >= 2 and (" " + ct + " ") in raw
    if not ref_title:
        return 1.0 if contained and len(ct.split()) >= 3 else 0.0
    rt = norm(ref_title)
    best = difflib.SequenceMatcher(None, rt, ct).ratio()
    if contained and len(ct) >= 0.85 * len(rt):
        best = max(best, 0.95)
    # Subtitle tolerance: "Deep learning" vs "Deep learning: a review" (only for longer titles)
    # Only when the citation drops a real subtitle. A citation that ADDS words to a
    # real title ("Attention is all you need 2: ...") is a classic fabrication.
    if len(rt.split()) >= 5 and ct.startswith(rt + " "):
        best = max(best, 0.9)
    return round(best, 3)


# --------------------------------------------------------------------------
# Reference parsing
# --------------------------------------------------------------------------

DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>]+)", re.I)
ARXIV_RE = re.compile(r"(?:arxiv[:\s/]*|arxiv\.org/(?:abs|pdf)/)(\d{4}\.\d{4,5})(v\d+)?", re.I)
YEAR_RE = re.compile(r"\b(19[5-9]\d|20[0-4]\d)\b")


def clean_doi(doi: str) -> str:
    doi = doi.strip().rstrip(".,;)]}")
    return doi.lower()


def extract_title(raw: str) -> Optional[str]:
    t = _extract_title(raw)
    if t:
        t = re.sub(r"\s*(?:arxiv[:\s]\S+|doi:\s*\S+|https?://\S+|10\.\d{4,9}/\S+).*$", "", t, flags=re.I).strip(" .,;")
    return t or None


def _extract_title(raw: str) -> Optional[str]:
    """Best-effort title extraction for APA, IEEE/Vancouver-ish and quoted styles."""
    s = raw.strip()
    # 1. Quoted title: "Title," or “Title”
    m = re.search(r"[\"“”']{1}([^\"“”]{12,300}?)[,.]?[\"“”]", s)
    if m:
        return m.group(1).strip(" ,.")
    # 2. APA: Authors (2019). Title. Journal...
    m = re.search(r"\((?:19|20)\d\d[a-z]?(?:, [^)]*)?\)\.\s*(.+?)(?:\.\s+(?=[A-Z0-9(])|\?\s|$)", s)
    if m:
        t = m.group(1).strip()
        if len(t) > 8:
            return t
    # 3. Year then title without parentheses: Authors. 2019. Title. Journal
    m = re.search(r"\.\s+(?:19|20)\d\d[a-z]?\.\s+(.+?)\.\s+[A-Z]", s)
    if m and len(m.group(1)) > 8:
        return m.group(1).strip()
    # 4. Vancouver: Authors. Title. Journal. Year;
    parts = [p.strip() for p in re.split(r"\.\s+", s) if p.strip()]
    if len(parts) >= 3 and len(parts[1]) > 15:
        return parts[1]
    return None


def first_author_surname(raw: str) -> Optional[str]:
    s = strip_accents(raw.strip())
    m = re.match(r"([A-Z][A-Za-z'\-]+(?: [A-Z][a-z]+)?),", s)          # "LeCun, Y."
    if m:
        return m.group(1).split()[-1]
    m = re.match(r"(?:[A-Z]\.\s*)+([A-Z][A-Za-z'\-]+)", s)               # "Y. LeCun"
    if m:
        return m.group(1)
    m = re.match(r"([A-Z][A-Za-z'\-]+) [A-Z]{1,3}\b", s)                 # "LeCun Y,"
    if m:
        return m.group(1)
    return None


def parse_bibtex(text: str) -> List[str]:
    refs = []
    for entry in re.findall(r"@\w+\s*\{[^@]*", text):
        fields = dict((k.lower(), v) for k, v in re.findall(r"(\w+)\s*=\s*[{\"](.+?)[}\"]\s*,?\s*\n", entry))
        if not fields:
            continue
        author = fields.get("author", "").split(" and ")[0]
        if "," not in author and author:
            bits = author.split()
            author = bits[-1] + ", " + " ".join(bits[:-1])
        piece = "%s (%s). %s. %s." % (author, fields.get("year", ""), fields.get("title", "").strip("{}"),
                                      fields.get("journal", fields.get("booktitle", "")))
        if fields.get("doi"):
            piece += " doi:" + fields["doi"]
        if fields.get("eprint"):
            piece += " arXiv:" + fields["eprint"]
        refs.append(piece)
    return refs


def split_references(text: str) -> List[str]:
    """One reference per line. A line that starts with a lowercase letter or is
    indented continues the previous reference (wrapped lines). Blank lines and
    lines starting with # are ignored. Numbering like [1], 1. or - is stripped."""
    if re.search(r"@\w+\s*\{", text):
        return parse_bibtex(text)
    refs: List[str] = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if refs and (line[:1] in " \t" or line.strip()[:1].islower()):
            refs[-1] += " " + line.strip()
            continue
        refs.append(line.strip())
    out = []
    for b in refs:
        b = re.sub(r"^\s*(\[\d+\]|\d+[.)]|[-*\u2022])\s*", "", b)
        if len(b) >= 15:
            out.append(b)
    return out


def parse_reference(raw: str) -> Dict:
    doi_m = DOI_RE.search(raw)
    arx_m = ARXIV_RE.search(raw)
    years = [int(y) for y in YEAR_RE.findall(raw)]
    return {
        "raw": raw,
        "title": extract_title(raw),
        "first_author": first_author_surname(raw),
        "year": years[0] if years else None,
        "doi": clean_doi(doi_m.group(1)) if doi_m else None,
        "arxiv_id": arx_m.group(1) if arx_m else None,
    }


def search_query(ref: Dict) -> str:
    q = ref["title"] or ref["raw"]
    q = re.sub(r"https?://\S+|doi:\S+|10\.\d{4,9}/\S+", " ", q)
    return re.sub(r"\s+", " ", q).strip()[:250]


# --------------------------------------------------------------------------
# HTTP with per-host politeness
# --------------------------------------------------------------------------

MIN_INTERVAL = {  # seconds between requests to the same host
    "api.crossref.org": 0.25,
    "api.openalex.org": 0.2,
    "export.arxiv.org": 3.1,          # arXiv terms: max 1 request every 3 s
    "api.semanticscholar.org": 1.1,
}
_last_call: Dict[str, float] = {}
_cache: Dict[str, Tuple[int, str]] = {}
_reachable: Dict[str, bool] = {}


class NetworkBlocked(Exception):
    pass


def user_agent() -> str:
    mail = os.environ.get("THINKPROOF_MAILTO", "").strip()
    ua = "Thinkproof/%s (citation verifier; +https://github.com/)" % VERSION
    if mail:
        ua += " mailto:" + mail
    return ua


def http_get(url: str, retries: int = 2) -> Tuple[int, str]:
    if url in _cache:
        return _cache[url]
    host = urllib.parse.urlparse(url).netloc
    for attempt in range(retries + 1):
        wait = MIN_INTERVAL.get(host, 0.3) - (time.time() - _last_call.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        _last_call[host] = time.time()
        headers = {"User-Agent": user_agent(), "Accept": "application/json, application/atom+xml"}
        if host == "api.semanticscholar.org" and os.environ.get("S2_API_KEY"):
            headers["x-api-key"] = os.environ["S2_API_KEY"]
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                body = r.read().decode("utf-8", "replace")
                _cache[url] = (r.status, body)
                _reachable[host] = True
                return r.status, body
        except urllib.error.HTTPError as e:
            _reachable[host] = True
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(2 * (attempt + 1) + (3 if e.code == 429 else 0))
                continue
            _cache[url] = (e.code, "")
            return e.code, ""
        except (urllib.error.URLError, socket.timeout, ConnectionError, OSError):
            if attempt < retries:
                time.sleep(1)
                continue
            _reachable.setdefault(host, False)
            return 0, ""
    return 0, ""


# --------------------------------------------------------------------------
# Sources -> list of candidate records {source,title,authors,year,doi,url,arxiv_id}
# --------------------------------------------------------------------------

def _crossref_item(it: Dict) -> Dict:
    title = (it.get("title") or [""])[0]
    sub = (it.get("subtitle") or [""])
    if sub and sub[0] and sub[0].lower() not in title.lower():
        title = title + ": " + sub[0]
    year = None
    for k in ("published-print", "published-online", "issued", "created"):
        dp = (it.get(k) or {}).get("date-parts")
        if dp and dp[0] and dp[0][0]:
            year = dp[0][0]
            break
    authors = [a.get("family") or a.get("name") or "" for a in it.get("author", [])]
    venue = (it.get("container-title") or [""])
    return {"source": "Crossref", "title": html.unescape(re.sub(r"<[^>]+>", "", title)), "authors": authors,
            "year": year, "doi": (it.get("DOI") or "").lower() or None,
            "url": "https://doi.org/" + it["DOI"] if it.get("DOI") else it.get("URL"),
            "venue": venue[0] if venue else "", "type": it.get("type", "")}


def crossref_doi(doi: str) -> Optional[Dict]:
    st, body = http_get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
    if st == 200 and body:
        return _crossref_item(json.loads(body)["message"])
    return None


def crossref_search(raw: str, rows: int = 5) -> List[Dict]:
    q = re.sub(r"https?://\S+", " ", raw)[:400]
    params = {"query.bibliographic": q, "rows": str(rows),
              "select": "DOI,title,subtitle,author,issued,published-print,published-online,created,container-title,type,URL"}
    if os.environ.get("THINKPROOF_MAILTO"):
        params["mailto"] = os.environ["THINKPROOF_MAILTO"]
    st, body = http_get("https://api.crossref.org/works?" + urllib.parse.urlencode(params))
    if st == 200 and body:
        return [_crossref_item(i) for i in json.loads(body)["message"].get("items", [])]
    return []


def _openalex_item(w: Dict) -> Dict:
    authors = []
    for a in w.get("authorships", [])[:20]:
        name = (a.get("author") or {}).get("display_name") or ""
        authors.append(name.split()[-1] if name else "")
    doi = (w.get("doi") or "").replace("https://doi.org/", "").lower() or None
    venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    return {"source": "OpenAlex", "title": w.get("title") or w.get("display_name") or "", "authors": authors,
            "year": w.get("publication_year"), "doi": doi,
            "url": ("https://doi.org/" + doi) if doi else w.get("id"), "venue": venue, "type": w.get("type", "")}


def _openalex_params(extra: Dict[str, str]) -> str:
    if os.environ.get("OPENALEX_API_KEY"):
        extra["api_key"] = os.environ["OPENALEX_API_KEY"]
    if os.environ.get("THINKPROOF_MAILTO"):
        extra["mailto"] = os.environ["THINKPROOF_MAILTO"]
    return urllib.parse.urlencode(extra)


def openalex_doi(doi: str) -> Optional[Dict]:
    st, body = http_get("https://api.openalex.org/works/doi:%s?%s" % (urllib.parse.quote(doi, safe="/"), _openalex_params({})))
    if st == 200 and body:
        return _openalex_item(json.loads(body))
    return None


def openalex_search(query: str, n: int = 5) -> List[Dict]:
    st, body = http_get("https://api.openalex.org/works?" + _openalex_params({"search": query, "per_page": str(n)}))
    if st == 200 and body:
        return [_openalex_item(w) for w in json.loads(body).get("results", [])]
    return []


ATOM = "{http://www.w3.org/2005/Atom}"


def _arxiv_parse(body: str) -> List[Dict]:
    out = []
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return out
    for e in root.findall(ATOM + "entry"):
        aid = (e.findtext(ATOM + "id") or "").rsplit("/abs/", 1)[-1]
        if not aid or "api/errors" in aid:
            continue
        title = re.sub(r"\s+", " ", e.findtext(ATOM + "title") or "").strip()
        pub = e.findtext(ATOM + "published") or ""
        authors = [(a.findtext(ATOM + "name") or "").split()[-1] for a in e.findall(ATOM + "author") if a.findtext(ATOM + "name")]
        base = re.sub(r"v\d+$", "", aid)
        out.append({"source": "arXiv", "title": title, "authors": authors,
                    "year": int(pub[:4]) if pub[:4].isdigit() else None,
                    "doi": "10.48550/arxiv." + base.lower(), "arxiv_id": base,
                    "url": "https://arxiv.org/abs/" + base, "venue": "arXiv", "type": "preprint"})
    return out


def arxiv_id(aid: str) -> Optional[Dict]:
    st, body = http_get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": aid, "max_results": "1"}))
    res = _arxiv_parse(body) if st == 200 else []
    return res[0] if res else None


def arxiv_search(title: str, n: int = 3) -> List[Dict]:
    words = [w for w in norm(title).split() if len(w) > 2][:12]
    if not words:
        return []
    q = " AND ".join("ti:%s" % w for w in words)
    st, body = http_get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": q, "max_results": str(n)}))
    return _arxiv_parse(body) if st == 200 else []


def _s2_item(p: Dict) -> Dict:
    ext = p.get("externalIds") or {}
    doi = (ext.get("DOI") or "").lower() or None
    authors = [(a.get("name") or "").split()[-1] for a in (p.get("authors") or []) if a.get("name")]
    url = ("https://doi.org/" + doi) if doi else p.get("url")
    return {"source": "Semantic Scholar", "title": p.get("title") or "", "authors": authors,
            "year": p.get("year"), "doi": doi, "arxiv_id": ext.get("ArXiv"), "url": url,
            "venue": p.get("venue") or "", "type": ""}


S2_FIELDS = "title,year,authors,externalIds,venue,url"


def s2_match(title: str) -> List[Dict]:
    st, body = http_get("https://api.semanticscholar.org/graph/v1/paper/search/match?" +
                        urllib.parse.urlencode({"query": title[:300], "fields": S2_FIELDS}))
    if st == 200 and body:
        return [_s2_item(p) for p in json.loads(body).get("data", [])]
    return []


def s2_search(query: str, n: int = 5) -> List[Dict]:
    st, body = http_get("https://api.semanticscholar.org/graph/v1/paper/search?" +
                        urllib.parse.urlencode({"query": query[:300], "limit": str(n), "fields": S2_FIELDS}))
    if st == 200 and body:
        return [_s2_item(p) for p in json.loads(body).get("data", [])]
    return []


# --------------------------------------------------------------------------
# Comparison and verdict
# --------------------------------------------------------------------------

def compare(ref: Dict, cand: Dict) -> Dict:
    sim = title_similarity(ref["title"], ref["raw"], cand["title"])
    raw_n = " " + norm(ref["raw"]) + " "
    cand_authors = [norm(a) for a in cand.get("authors", []) if a]
    author_ok: Optional[bool] = None
    if cand_authors:
        first = cand_authors[0].split()[-1] if cand_authors[0] else ""
        author_ok = bool(first) and (" " + first + " ") in raw_n
    year_diff: Optional[int] = None
    if ref["year"] and cand.get("year"):
        years_in_ref = [int(y) for y in YEAR_RE.findall(ref["raw"])]
        year_diff = min(abs(y - cand["year"]) for y in years_in_ref)
    doi_ok: Optional[bool] = None
    if ref["doi"] and cand.get("doi"):
        doi_ok = ref["doi"] == cand["doi"]
    # Prefer the version published where the reference says (journal over preprint copy).
    venue = norm(cand.get("venue") or "")
    venue_ok = len(venue) >= 6 and (" " + venue + " ") in raw_n
    score = sim + (0.08 if venue_ok else 0) + (0.05 if author_ok else 0) + {0: 0.05, 1: 0.03}.get(year_diff, 0) + (0.05 if doi_ok else 0)
    return {"sim": sim, "author_ok": author_ok, "year_diff": year_diff, "doi_ok": doi_ok, "score": score}


def verdict_for(ref: Dict, cand: Dict, cmp: Dict) -> Tuple[str, List[str]]:
    issues: List[str] = []
    if cmp["sim"] < TITLE_MATCH:
        issues.append('title differs: index has "%s"' % cand["title"])
    if cmp["author_ok"] is False and cand.get("authors"):
        issues.append("first author in index is %s, not in the reference" % cand["authors"][0])
    if cmp["year_diff"] is not None and cmp["year_diff"] > 1:
        issues.append("year: index has %s" % cand["year"])
    if cmp["doi_ok"] is False:
        issues.append("DOI in reference (%s) differs from the work's DOI (%s)" % (ref["doi"], cand["doi"]))
    notes = []
    if cmp["year_diff"] == 1:
        notes.append("year off by one (%s in index; common for preprint vs. print)" % cand["year"])
    if issues:
        return MISMATCH, issues + notes
    return EXISTS, notes


def best_of(ref: Dict, cands: List[Dict]) -> Tuple[Optional[Dict], Optional[Dict]]:
    # Publisher metadata (Crossref) is authoritative for a DOI: drop other sources'
    # copies of the same DOI, so we never "shop" for the year that agrees with the citation.
    crossref_dois = {c["doi"] for c in cands if c and c.get("source") == "Crossref" and c.get("doi")}
    cands = [c for c in cands if c and (c.get("source") == "Crossref" or c.get("doi") not in crossref_dois)]
    best, best_cmp = None, None
    for c in cands:
        if not c or not c.get("title"):
            continue
        cmp = compare(ref, c)
        if best_cmp is None or cmp["score"] > best_cmp["score"]:
            best, best_cmp = c, cmp
    return best, best_cmp


def alternatives(ref: Dict, pool: List[Dict], exclude: Optional[Dict], k: int = 3) -> List[Dict]:
    """Real works from the indexes that are closest to the cited one."""
    seen, out = set(), []
    scored = []
    for c in pool:
        if not c or not c.get("title"):
            continue
        keys = {norm(c["title"])} | ({c["doi"]} if c.get("doi") else set())
        if exclude:
            ex = {norm(exclude["title"])} | ({exclude["doi"]} if exclude.get("doi") else set())
            if keys & ex:
                continue
        if keys & seen:
            continue
        seen |= keys
        scored.append((compare(ref, c)["score"], c))
    scored.sort(key=lambda x: -x[0])
    for _, c in scored[:k]:
        out.append({"title": c["title"], "authors": c.get("authors", [])[:3], "year": c.get("year"),
                    "venue": c.get("venue", ""), "url": c.get("url"), "source": c["source"]})
    return out


def verify(ref: Dict, log=lambda *_: None) -> Dict:
    pool: List[Dict] = []
    checked: List[str] = []
    doi_record = None

    # 1. Direct identifiers
    if ref["doi"]:
        checked.append("Crossref DOI")
        doi_record = crossref_doi(ref["doi"])
        if not doi_record:
            checked.append("OpenAlex DOI")
            doi_record = openalex_doi(ref["doi"])
        if doi_record:
            pool.append(doi_record)
    arxiv_record = None
    if ref["arxiv_id"]:
        checked.append("arXiv ID")
        arxiv_record = arxiv_id(ref["arxiv_id"])
        if arxiv_record:
            pool.append(arxiv_record)

    def decided() -> Optional[Tuple[Dict, Dict]]:
        b, bc = best_of(ref, pool)
        if b and bc["sim"] >= TITLE_MATCH and bc["author_ok"] is not False and (bc["year_diff"] or 0) <= 1 \
                and bc["doi_ok"] is not False:
            return b, bc
        return None

    # 2. Search by bibliographic string / title, cheapest and broadest first
    q = search_query(ref)
    steps = [("Crossref search", lambda: crossref_search(ref["raw"])),
             ("OpenAlex search", lambda: openalex_search(q)),
             ("Semantic Scholar match", lambda: s2_match(ref["title"] or q)),
             ("arXiv search", lambda: arxiv_search(ref["title"] or q))]
    for name, fn in steps:
        if decided():
            break
        checked.append(name)
        log("    " + name)
        pool.extend(fn())

    best, cmp = best_of(ref, pool)
    result = {"reference": ref["raw"], "parsed": {k: ref[k] for k in ("title", "first_author", "year", "doi", "arxiv_id")},
              "checked": checked}

    if ref["doi"] and not doi_record:
        doi_note = "DOI %s does not resolve in Crossref or OpenAlex" % ref["doi"]
    elif ref["doi"] and doi_record and title_similarity(ref["title"], ref["raw"], doi_record["title"]) < TITLE_CLOSE:
        doi_note = 'DOI %s belongs to a different work: "%s"' % (ref["doi"], doi_record["title"])
    else:
        doi_note = None
    id_notes = [doi_note] if doi_note else []
    if ref["arxiv_id"] and not arxiv_record:
        id_notes.append("arXiv:%s does not exist" % ref["arxiv_id"])
    elif arxiv_record and title_similarity(ref["title"], ref["raw"], arxiv_record["title"]) < TITLE_CLOSE:
        id_notes.append('arXiv:%s is a different paper: "%s"' % (ref["arxiv_id"], arxiv_record["title"]))

    if best and cmp["sim"] >= TITLE_CLOSE:
        status, issues = verdict_for(ref, best, cmp)
        if id_notes:
            status = MISMATCH
            issues = id_notes + [i for i in issues if not (doi_note and i.startswith("DOI in reference"))]
        result.update({"status": status, "issues": issues, "title_similarity": cmp["sim"],
                       "match": {"title": best["title"], "authors": best.get("authors", [])[:5], "year": best.get("year"),
                                 "venue": best.get("venue", ""), "doi": best.get("doi"), "url": best.get("url"),
                                 "source": best["source"]}})
        if status == MISMATCH:
            result["alternatives"] = alternatives(ref, pool, best, k=2)
    else:
        issues = id_notes + ["no index has a work with this title"]
        result.update({"status": NOT_FOUND, "issues": issues,
                       "title_similarity": cmp["sim"] if cmp else 0.0, "match": None,
                       "alternatives": alternatives(ref, pool, None, k=3)})
    if not any(_reachable.values()):
        raise NetworkBlocked()
    return result


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------

ICON = {EXISTS: "✅ EXISTS", MISMATCH: "⚠️ MISMATCH", NOT_FOUND: "❌ NOT_FOUND"}


def md_escape(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ")


def fmt_work(w: Dict) -> str:
    au = ", ".join(a for a in w.get("authors", [])[:3] if a)
    if len(w.get("authors", [])) > 3:
        au += " et al."
    bits = [au, "(%s)" % w.get("year") if w.get("year") else "", w.get("title", "")]
    s = " ".join(b for b in bits if b)
    if w.get("venue"):
        s += ". *%s*" % w["venue"]
    if w.get("url"):
        s += ". %s" % w["url"]
    return md_escape(s)


def to_markdown(results: List[Dict], meta: Dict) -> str:
    counts = {s: sum(1 for r in results if r["status"] == s) for s in (EXISTS, MISMATCH, NOT_FOUND)}
    gate = "PASSED" if counts[MISMATCH] == 0 and counts[NOT_FOUND] == 0 else "FAILED"
    lines = ["# Thinkproof citation check", "",
             "**Gate: %s** · %d references · ✅ %d exist · ⚠️ %d mismatch · ❌ %d not found" %
             (gate, len(results), counts[EXISTS], counts[MISMATCH], counts[NOT_FOUND]), "",
             "Checked against Crossref, OpenAlex, arXiv and Semantic Scholar on %s (Thinkproof %s)." %
             (meta["checked_at"], VERSION), "",
             "| # | Status | Reference | Finding |", "|---|---|---|---|"]
    for i, r in enumerate(results, 1):
        if r["status"] == EXISTS:
            finding = "Matches: " + fmt_work(r["match"])
            if r["issues"]:
                finding += " · Note: " + md_escape("; ".join(r["issues"]))
        elif r["status"] == MISMATCH:
            finding = md_escape("; ".join(r["issues"])) + " · Closest real work: " + fmt_work(r["match"])
        else:
            finding = md_escape("; ".join(r["issues"]))
        lines.append("| %d | %s | %s | %s |" % (i, ICON[r["status"]], md_escape(r["reference"])[:300], finding))
    alts = [(i, r) for i, r in enumerate(results, 1) if r["status"] == NOT_FOUND and r.get("alternatives")]
    if alts:
        lines += ["", "## Real works to consider instead of the references not found", "",
                  "These exist in the indexes and are the closest by title. Read them before citing: closeness is not relevance.", ""]
        for i, r in alts:
            lines.append("**#%d** %s" % (i, md_escape(r["reference"])[:160]))
            for a in r["alternatives"]:
                lines.append("- " + fmt_work(a))
            lines.append("")
    lines += ["", "_Statuses: EXISTS = title, first author and year agree with an index record. "
              "MISMATCH = a real work was found but details differ. NOT_FOUND = no index has it; "
              "this does not prove fabrication (books, reports, non-English and very new works can be missing), "
              "but it must not be delivered unverified._"]
    return "\n".join(lines) + "\n"


def offline_plan(refs: List[Dict]) -> str:
    """Plan for the web-search fallback (claude.ai chat, where these APIs are blocked)."""
    lines = ["# Thinkproof fallback plan (web search)", "",
             "The scholarly APIs are not reachable here. Verify each reference with web search:", ""]
    for i, r in enumerate(refs, 1):
        q = search_query(r)
        lines.append("%d. %s" % (i, r["raw"][:200]))
        if r["doi"]:
            lines.append('   - open https://doi.org/%s and compare title, first author, year' % r["doi"])
        if r["arxiv_id"]:
            lines.append("   - open https://arxiv.org/abs/%s" % r["arxiv_id"])
        lines.append('   - search: "%s"%s' % (q, (" " + r["first_author"]) if r["first_author"] else ""))
        lines.append("   - prefer results on doi.org, publisher sites, arxiv.org, openalex.org, semanticscholar.org, pubmed")
    return "\n".join(lines) + "\n"


def check_network() -> Dict[str, bool]:
    probes = {
        "api.crossref.org": "https://api.crossref.org/works?rows=0",
        "api.openalex.org": "https://api.openalex.org/works?per_page=1&select=id",
        "export.arxiv.org": "https://export.arxiv.org/api/query?search_query=ti:test&max_results=1",
        "api.semanticscholar.org": "https://api.semanticscholar.org/graph/v1/paper/search?query=test&limit=1&fields=title",
    }
    res = {}
    for host, url in probes.items():
        st, _ = http_get(url, retries=0)
        res[host] = st != 0  # any HTTP answer (even 429) means the host is reachable
    return res


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Verify references against Crossref, OpenAlex, arXiv and Semantic Scholar.")
    ap.add_argument("input", nargs="?", help="file with references, or - for stdin")
    ap.add_argument("--json", help="also write full results as JSON to this path")
    ap.add_argument("--out", help="write the Markdown report to this path instead of stdout")
    ap.add_argument("--offline", action="store_true", help="parse only and print a web-search plan (fallback mode)")
    ap.add_argument("--check-network", action="store_true", help="report which APIs are reachable, then exit")
    ap.add_argument("--quiet", action="store_true", help="no progress on stderr")
    ap.add_argument("--version", action="version", version="Thinkproof " + VERSION)
    a = ap.parse_args(argv)

    if a.check_network:
        res = check_network()
        print(json.dumps({"reachable": res, "mode": "script" if any(res.values()) else "fallback"}, indent=2))
        return 0 if any(res.values()) else 3
    if not a.input:
        ap.print_usage(sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if a.input == "-" else open(a.input, encoding="utf-8").read()
    except OSError as e:
        print("Cannot read input: %s" % e, file=sys.stderr)
        return 2
    refs = [parse_reference(r) for r in split_references(text)]
    if not refs:
        print("No references found in input.", file=sys.stderr)
        return 2
    if a.offline:
        sys.stdout.write(offline_plan(refs))
        return 0

    log = (lambda *_: None) if a.quiet else (lambda m: print(m, file=sys.stderr))
    results = []
    try:
        for i, r in enumerate(refs, 1):
            log("[%d/%d] %s" % (i, len(refs), r["raw"][:80]))
            results.append(verify(r, log))
    except NetworkBlocked:
        print("NETWORK_BLOCKED: none of the scholarly APIs is reachable from here. "
              "Use the web-search fallback described in SKILL.md.\n", file=sys.stderr)
        sys.stdout.write(offline_plan(refs))
        return 3

    meta = {"checked_at": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "version": VERSION,
            "license": license_status()}
    report = to_markdown(results, meta)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(report)
    else:
        sys.stdout.write(report)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"meta": meta, "results": results}, f, indent=2, ensure_ascii=False)
    return 0 if all(r["status"] == EXISTS for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
