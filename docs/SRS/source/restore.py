"""Keeps the team's Version 2.0 draft text (draft_v20.txt) word for word in Version 2.1.

The draft is the base. Everything in srs_data / srs_extra that the draft does not already say is added
around it. Only these edits are made to draft text:
  * the typo fixes listed in TYPOS;
  * figure, table and requirement numbers are renumbered to the Version 2.1 scheme;
  * em dashes are removed (none remain).
Requirement identifiers from both the draft (REQ-1 to REQ-80) and the expanded data (REQ-AUTH-04 etc.)
are mapped to the final identifiers, and R() rewrites any text that cites them.
"""
import difflib
import os
import re
from collections import OrderedDict

import srs_data
import srs_extra

HERE = os.path.dirname(os.path.abspath(__file__))
LINES = open(os.path.join(HERE, "draft_v20.txt"), encoding="utf-8").read().splitlines()

TYPOS = [
    ("helps students in forming Final Year Project (FYP) and find compatible partners",
     "helps students in forming Final Year Project (FYP) groups and finding compatible partners"),
    ("join FYP project that faculty members offer", "join FYP projects that faculty members offer"),
    ("as it is build and deployed", "as it is built and deployed"),
    ("course. Reach web application,", "course: the React web application,"),
    ("is a original, independent", "is an original, independent"),
    ("To reach our it opens Gmail/Outlook message window", "For Reach out it opens a Gmail message window"),
    ("and user writes and sends message in Gmail/Outlook", "and the user writes and sends the message in Gmail"),
    ("administrators and Gmail/Outlook.", "administrators and Gmail."),
    ("pre-addressed Gmail/Outlook compose window", "pre-addressed Gmail compose window"),
    ("System operator creates theirs accounts, they are not created though registration.",
     "The system operator creates their accounts; they are not created through registration."),
    ("their profile appear in", "their profile appears in"),
    ("all GIKI student and faculty member has mail address", "all GIKI students and faculty members have an email address"),
    ("Landing page animation are replaced", "The landing page animation is replaced"),
    ("Passwords sill be", "Passwords will be"),
    ("so the are calculated", "so they are calculated"),
    ("and require the password before deleting", "and requires the password before deleting"),
    ("validation messages names the field", "validation messages name the field"),
    ("destructive actions asks for confirmation", "destructive actions ask for confirmation"),
    ("and motion respect the", "and motion respects the"),
    ("one student’s skills matches", "one student’s skills match"),
    ("The professor_approvals is record of professor,", "The `professor_approvals` record of a professor,"),
    ("Four of them repeats", "Four of them repeated"),
    ("None of them are included", "None of them is included"),
]
FIGS = {1: "B.15", 2: "B.21", 3: "B.2", 4: "B.23", 5: "B.22", 6: "B.4", 7: "B.13", 8: "B.5", 9: "B.11",
        10: "B.6", 11: "B.14", 12: "B.12", 13: "B.3", 14: "B.20"}
MONO = ["project_members", "student_domains", "professor_domains", "project_domains", "professor_approvals",
        "/api/*", "/api", "npm run dev",
        "api/index.py", "DATABASE_URL", "Authorization: Bearer <token>",
        "https://mail.google.com/mail/?view=cm&fs=1&to=<email>&su=<subject>", "mail.google.com/mail/?view=cm",
        "data:image/jpeg;base64,…"]


def fix(t):
    for a, b in TYPOS:
        t = t.replace(a, b)
    t = re.sub(r"Figures (\d+) and (\d+)", lambda m: f"Figures {FIGS[int(m[1])]} and {FIGS[int(m[2])]}", t)
    t = re.sub(r"Figure (\d+)\b(?!\.\d)", lambda m: f"Figure {FIGS[int(m[1])]}", t)
    t = t.replace("Table 1", "Table 3.1").replace("Appendix B works through", "Appendix B.2 works through")
    t = t.replace("hand calculation of Appendix B ", "hand calculation of Appendix B.2 ")
    assert "—" not in t
    return t


def mono(t):
    """Put the draft's code names in monospace, as in the draft's Word formatting."""
    for m in sorted(MONO, key=len, reverse=True):
        t = re.sub(r"(?<![`\w/])" + re.escape(m) + r"(?![`\w])", f"`{m}`", t)
    return t


# ------------------------------------------------------------------ draft parsing
def _blocks(start_index):
    out, i = [], start_index
    while i < len(LINES):
        line = LINES[i]
        if line.startswith("<Heading"):
            break
        if line.startswith("[TABLE"):
            rows = [[c.strip() for c in line.split("] ", 1)[1].split(" | ")]]
            i += 1
            while i < len(LINES) and LINES[i].startswith("   ROW: "):
                rows.append([c.strip() for c in LINES[i][8:].split(" | ")])
                i += 1
            out.append(("table", rows))
            continue
        m = re.match(r"<([^>]+)> (.*)", line)
        if m and m[1] in ("Normal", "List Bullet") and not line.startswith("[IMAGE"):
            out.append(("bullet" if m[1] == "List Bullet" else "p", m[2]))
        i += 1
    return out


def under(heading):
    for i, line in enumerate(LINES):
        if line.startswith("<Heading") and line.split("> ", 1)[1] == heading:
            return _blocks(i + 1)
    raise KeyError(heading)


def texts(heading, kind=None):
    return [fix(t) for k, t in under(heading) if kind in (None, k) and k != "table"]


DRAFT_REQ = OrderedDict()
for _l in LINES:
    _m = re.match(r"<Normal> REQ-(\d+):\t(.*)", _l)
    if _m:
        DRAFT_REQ[int(_m[1])] = _m[2]
RTM_ROWS = {}
for _l in LINES:
    _m = re.match(r"\s+ROW: REQ-(\d+) \| (F\d+)[^|]*\| ([^|]*) \| ([^|]*) \| (.*)", _l)
    if _m:
        RTM_ROWS[int(_m[1])] = dict(feature=_m[2], objective=_m[3].strip().replace("—", "None"),
                                    method=_m[4].strip(), verifier=_m[5].strip())
REVISIONS = [tuple(r) for k, r in _blocks(75) if k == "table" for r in r[1:]]
assert len(REVISIONS) == 11

# ------------------------------------------------------------------ requirement merge
# Draft requirement -> data requirement it corresponds to, where text matching alone is not reliable.
OVERRIDE = {20: ("AUTH", 9), 61: ("RCH", 2), 79: ("DEP", 5)}
# Data requirements already said by a draft requirement: folded into it (their design links are kept).
FOLD = {("RCH", 3): 61, ("FAC", 6): 22, ("MAT", 6): 30, ("DIR", 3): 41, ("DIR", 4): 41, ("DIR", 5): 41,
        ("PRJ", 5): 48, ("PRJ", 6): 48, ("PRJ", 9): 50, ("MEM", 4): 54, ("MEM", 6): 55, ("DEP", 6): 79}
FEATURE_OBJ = {"F1": "O1", "F2": "O2", "F3": "O3, O5", "F4": "O5", "F5": "O4", "F6": "O3", "F7": "O3",
               "F8": "O3", "F9": "O3", "F10": "O2", "F11": "O2", "F12": "None", "F13": "None"}

MINE = OrderedDict()  # (prefix, n) -> (text, des, srcs, method)
for f in srs_data.FEATURES:
    for n, r in enumerate(f["reqs"], 1):
        MINE[(f["prefix"], n)] = r

taken = {v for v in OVERRIDE.values()} | set(FOLD)
MATCH = dict(OVERRIDE)
for f in srs_data.FEATURES:
    drafts = [d for d, r in RTM_ROWS.items() if r["feature"] == f["code"] and d not in MATCH]
    cands = [(f["prefix"], n) for n in range(1, len(f["reqs"]) + 1) if (f["prefix"], n) not in taken]
    pairs = sorted(((difflib.SequenceMatcher(None, DRAFT_REQ[d].lower(), MINE[k][0].lower()).ratio(), d, k)
                    for d in drafts for k in cands), reverse=True)
    for ratio, d, k in pairs:
        if d in MATCH or k in taken or ratio < 0.35:
            continue
        MATCH[d] = k
        taken.add(k)
assert len(MATCH) == 80, sorted(set(DRAFT_REQ) - set(MATCH))

FEATURES, NEW_OF_DRAFT, NEW_OF_MINE, REQ_META, ORDER = [], {}, {}, {}, []
for f in srs_data.FEATURES:
    reqs = []
    for d in [d for d, r in RTM_ROWS.items() if r["feature"] == f["code"]]:
        k = MATCH[d]
        des, srcs = list(MINE[k][1]), list(MINE[k][2])
        for fk, fd in FOLD.items():
            if fd == d:
                des += [x for x in MINE[fk][1] if x not in des]
                srcs += [x for x in MINE[fk][2] if x not in srcs]
        reqs.append(dict(text=fix(DRAFT_REQ[d]), draft=d, mine=[k] + [fk for fk, fd in FOLD.items() if fd == d],
                         des=des, srcs=srcs, method=RTM_ROWS[d]["method"], obj=RTM_ROWS[d]["objective"],
                         verifier=RTM_ROWS[d]["verifier"]))
    for n in range(1, len(f["reqs"]) + 1):
        k = (f["prefix"], n)
        if k in taken:
            continue
        t, des, srcs, method = MINE[k]
        verifier = "Team Lead (Abdul Rafay)" if f["prefix"] == "DEP" else "QA Engineer (Asad Akmal)"
        reqs.append(dict(text=t, draft=None, mine=[k], des=list(des), srcs=list(srcs), method=method,
                         obj=FEATURE_OBJ[f["code"]], verifier=verifier))
    for i, r in enumerate(reqs, 1):
        rid = f"REQ-{f['prefix']}-{i:02d}"
        r["id"] = rid
        ORDER.append(rid)
        REQ_META[rid] = r
        if r["draft"]:
            NEW_OF_DRAFT[r["draft"]] = rid
        for k in r["mine"]:
            NEW_OF_MINE[f"REQ-{k[0]}-{k[1]:02d}"] = rid
    FEATURES.append(dict(f, reqs=reqs))
assert len(NEW_OF_DRAFT) == 80
for d, k in MATCH.items():  # draft requirement cross-features (REQ-20) fold the data requirement there
    NEW_OF_MINE[f"REQ-{k[0]}-{k[1]:02d}"] = NEW_OF_DRAFT[d]

# ------------------------------------------------------------------ nonfunctional requirements
NFR_FORCE = {"NFR-ACC-01": "Accessibility:"}
NFR_FALLBACK = {"Before PartnerLink is promoted": ["DE-DB-01", "DE-DB-02", "DE-DB-03"]}
NFR_NOTE = {("5.1", 1), ("5.1", 4), ("5.4", 6)}  # draft bullets that explain rather than require
CAT = {"5.1": "PRF", "5.2": "SAF", "5.3": "SEC"}
CAT54 = {"Correctness": "COR", "Usability": "USE", "Accessibility": "ACC", "Portability": "POR",
         "Maintainability": "MNT", "Data integrity": "INT"}
NFR_DRAFT_HEAD = {"5.1": "5.1\tPerformance Requirements", "5.2": "5.2\tSafety Requirements",
                  "5.3": "5.3\tSecurity Requirements", "5.4": "5.4\tSoftware Quality Attributes"}
STOP = set("the a an of to and or in on for with by is are be shall will should as that it its at from".split())


def words(t):
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP}


def R(text):
    """Rewrites requirement identifiers of the draft and of the expanded data to the final identifiers."""
    def rng(m):
        a, b = m[1], m[2]
        keys = list(MINE)
        ia = keys.index((a.split("-")[1], int(a.split("-")[2])))
        ib = keys.index((b.split("-")[1], int(b.split("-")[2])))
        ids = sorted({NEW_OF_MINE[f"REQ-{p}-{n:02d}"] for p, n in keys[ia:ib + 1]}, key=ORDER.index)
        return compress(ids)

    def one(m):
        if m[1]:
            return rng(m)
        tok = m[0]
        if m[3]:
            return NEW_OF_DRAFT[int(m[3])]
        if tok.startswith("NFR"):
            return NFR_NEW.get(tok, tok)
        return NEW_OF_MINE.get(tok, tok)

    return re.sub(r"(REQ-[A-Z]+-\d\d) to (REQ-[A-Z]+-\d\d)|REQ-[A-Z]+-\d\d|REQ-(\d+)\b|NFR-[A-Z]+-\d\d", one, text)


def compress(ids):
    out, run = [], [ids[0]]
    for x in ids[1:]:
        if ORDER.index(x) == ORDER.index(run[-1]) + 1:
            run.append(x)
        else:
            out.append(run)
            run = [x]
    out.append(run)
    return ", ".join(f"{r[0]} to {r[-1]}" if len(r) > 2 else ", ".join(r) for r in out)


NFR_NEW = {}
NFRS = OrderedDict()
_counter = {}
for sec, (name, items) in srs_data.NFRS.items():
    bullets = texts(NFR_DRAFT_HEAD[sec], "bullet")
    intro = [t for t in texts(NFR_DRAFT_HEAD[sec], "p")]
    entries = []
    for i, b in enumerate(bullets):
        if (sec, i) in NFR_NOTE:
            entries.append(dict(id=None, text=b))
        else:
            cat = CAT.get(sec) or CAT54.get(b.split(":")[0], "QUA")
            entries.append(dict(id=None, cat=cat, text=b, des=[], srcs=[], method=None, mine=[]))
    req_entries = [e for e in entries if "cat" in e]
    for rid, t, des, srcs, method in items:
        w = words(t)
        best = max(req_entries, key=lambda e: len(w & words(e["text"])) / max(1, len(w)))
        if rid in NFR_FORCE:
            best = next(e for e in req_entries if e["text"].startswith(NFR_FORCE[rid]))
        score = len(w & words(best["text"])) / max(1, len(w))
        if score >= 0.45 or rid in NFR_FORCE:
            best["mine"].append(rid)
            best["des"] += [x for x in des if x not in best["des"]]
            best["srcs"] += [x for x in srcs if x not in best["srcs"]]
            best["method"] = best["method"] or method
        else:
            entries.append(dict(id=None, cat=rid.split("-")[1], text=t, des=list(des), srcs=list(srcs),
                                method=method, mine=[rid]))
    for e in entries:
        if "cat" not in e:
            continue
        for ref in re.findall(r"REQ-(\d+)", e["text"]):  # draft bullets citing a requirement share its design
            e["des"] += [x for x in REQ_META[NEW_OF_DRAFT[int(ref)]]["des"] if x not in e["des"]]
        for k, v in NFR_FALLBACK.items():
            if e["text"].startswith(k) and not e["des"]:
                e["des"] = list(v)
        if not e["srcs"]:
            e["srcs"] = ["SRC-02"]
        e["method"] = e["method"] or "I"
        _counter[e["cat"]] = _counter.get(e["cat"], 0) + 1
        e["id"] = f"NFR-{e['cat']}-{_counter[e['cat']]:02d}"
        for m in e["mine"]:
            NFR_NEW[m] = e["id"]
        assert e["des"], e["text"]
    NFRS[sec] = (name, intro, entries)

BUSINESS_RULES = texts("5.5\tBusiness Rules", "bullet")
assert len(BUSINESS_RULES) == 10


def deep(obj):
    if isinstance(obj, str):
        return R(obj)
    if isinstance(obj, list):
        return [deep(x) for x in obj]
    if isinstance(obj, tuple):
        return tuple(deep(x) for x in obj)
    if isinstance(obj, dict):
        return {k: deep(v) for k, v in obj.items()}
    return obj


# Data requirements kept as additions, examples and stimulus lists cite the data identifiers: rewrite them.
for f in FEATURES:
    f["example"] = R(f["example"])
    for r in f["reqs"]:
        if r["draft"] is None:
            r["text"] = R(r["text"])
        else:
            r["text"] = R(r["text"])  # draft text cites REQ-n
for sec in NFRS:
    for e in NFRS[sec][2]:
        e["text"] = R(e["text"])
BUSINESS_RULES = [R(b) for b in BUSINESS_RULES]
USE_CASES = deep(srs_extra.USE_CASES)
TBD_RESOLUTIONS = deep(srs_extra.TBD_RESOLUTIONS)
VALIDATION = deep(srs_extra.VALIDATION)
DATA_DICT = srs_extra.DATA_DICT
REVIEW_LOG = srs_extra.REVIEW_LOG

# ------------------------------------------------------------------ section 4 text from the draft
FEATURE_HEAD = {}
for _l in LINES:
    _m = re.match(r"<Heading 2> (4\.\d+)\t(.*)", _l)
    if _m:
        FEATURE_HEAD[_m[1]] = _m[2]


def feature_text(n):
    sub = f"4.{n}"
    desc = [t for k, t in under(f"{sub}.1\tDescription and Priority") if k == "p" and not t.startswith("Priority")]
    stims = []
    for k, t in under(f"{sub}.2\tStimulus/Response Sequences"):
        st, rs = t.split(" Response: ", 1)
        stims.append((fix(st.replace("Stimulus: ", "", 1)), fix(rs)))
    return [mono(R(fix(d))) for d in desc], stims


for n, f in enumerate(FEATURES, 1):
    desc, stims = feature_text(n)
    f["desc_draft"] = desc
    extra = []
    for st, rs in f["stim"]:
        best = max(difflib.SequenceMatcher(None, st.lower(), d[0].lower()).ratio() for d in stims)
        if best < 0.55:
            extra.append((st, rs))
    f["stim_all"] = stims + extra

# ------------------------------------------------------------------ glossary and future enhancements
GLOSSARY = []
for k, t in under("Appendix A: Glossary"):
    term, definition = fix(t).split(": ", 1)
    GLOSSARY.append((term, mono(definition)))
_have = {t.lower() for t, _ in GLOSSARY}
GLOSSARY += [(t, R(d)) for t, d in srs_extra.GLOSSARY if t.lower() not in _have]
GLOSSARY.sort(key=lambda x: x[0].lower())

FUTURE = [tuple(r) for k, r in under("Appendix C: Future Enhancements") if k == "table" for r in r[1:]]
FUTURE += [tuple(r) for r in srs_extra.FUTURE if r[0] not in {x[0] for x in FUTURE}]
