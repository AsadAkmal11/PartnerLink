"""Builds PartnerLink_SRS_Group_5_v2.1_Final.docx.

Version 2.1 keeps the text of the team's Version 2.0 draft (draft_v20.txt, read through restore.py) and adds the
new material around it. Usage: python build_srs.py <docs/SRS folder>
Then run finalize.ps1 to let Word fill in the contents, lists and page numbers and export the PDF.
"""
import re
import sys
from collections import OrderedDict

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from PIL import Image

import restore as D
from docxkit import FIG_STYLE, SRS, TAB_STYLE, add_field, para_border, set_font
from srs_data import DESIGN, SOURCES

USE_CASES, TBD_RESOLUTIONS, VALIDATION = D.USE_CASES, D.TBD_RESOLUTIONS, D.VALIDATION
DATA_DICT, REVIEW_LOG, FUTURE = D.DATA_DICT, D.REVIEW_LOG, D.FUTURE

ROOT = sys.argv[1]
DIAG = ROOT + "/diagrams/"
SCREENS = ROOT + "/screens/"
DOCX = ROOT + "/PartnerLink_SRS_Group_5_v2.1_Final.docx"
TITLE = "Software Requirements Specification for PartnerLink"

s = SRS()
doc = s.doc

# ------------------------------------------------------------------ data checks (SWE-059 completeness)
DE_IDS = OrderedDict((d[0], d) for d in DESIGN)
SRC_IDS = {x[0] for x in SOURCES}
ALL_REQS = []  # (id, area, des, srcs, method, objective, verifier)
for f in D.FEATURES:
    for r in f["reqs"]:
        ALL_REQS.append((r["id"], f["code"], r["des"], r["srcs"], r["method"], r["obj"], r["verifier"]))
for secno, (name, intro, entries) in D.NFRS.items():
    for e in entries:
        if e["id"]:
            ALL_REQS.append((e["id"], secno, e["des"], e["srcs"], e["method"], "None", "QA Engineer (Asad Akmal)"))
ids = [r[0] for r in ALL_REQS]
assert len(ids) == len(set(ids)), "duplicate requirement id"
for rid, _, des, srcs, *_ in ALL_REQS:
    assert des, f"{rid} has no design element"
    for d in des:
        assert d in DE_IDS, f"{rid} names unknown design element {d}"
    for x in srcs:
        assert x in SRC_IDS, f"{rid} names unknown source {x}"
BACK = OrderedDict((d, []) for d in DE_IDS)
for rid, _, des, *_ in ALL_REQS:
    for d in des:
        BACK[d].append(rid)
orphans = [d for d, r in BACK.items() if not r]
assert not orphans, f"design elements with no requirement: {orphans}"
N_FR = sum(len(f["reqs"]) for f in D.FEATURES)
N_NFR = len(ALL_REQS) - N_FR
N_LINKS = sum(len(r[2]) for r in ALL_REQS)
N_DRAFT = sum(1 for f in D.FEATURES for r in f["reqs"] if r["draft"])
COVERAGE = (f"{len(ALL_REQS)} of {len(ALL_REQS)} requirements traced forward; {len(DE_IDS)} of {len(DE_IDS)} "
            f"design elements traced back; 0 orphans.")

# ------------------------------------------------------------------ title page
for _ in range(3):
    s.p("", space_after=0)
rule = s.p("", space_after=24)
para_border(rule, "top", size=36)


def tline(text, size, after=6):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    para.paragraph_format.space_after = Pt(after)
    set_font(para.add_run(text), "Arial", size, bold=True)


tline("Software Requirements", 28, 0)
tline("Specification", 28, 28)
tline("for", 20, 28)
tline("PartnerLink", 28, 28)
tline("Version 2.1 (Final)", 14, 36)
tline("Prepared by Group 5", 14, 2)
for m in ("Abdul Rafay (2024017)", "Haris Farooq (2024395)", "Asad Akmal (2024355)", "Zawar Fahim (2024494)"):
    tline(m, 14, 2)
s.p("", space_after=24)
tline("Ghulam Ishaq Khan Institute of Engineering Sciences and Technology", 14, 2)
tline("Faculty of Computer Science and Engineering", 14, 36)
tline("4 December 2026", 14, 0)
for _ in range(2):
    s.p("", space_after=0)
cp = s.p("", align="center")
set_font(cp.add_run("Copyright © 1999 by Karl E. Wiegers. Permission is granted to use, modify, and distribute "
                    "this document."), "Times New Roman", 9, bold=True, italic=True)

# ------------------------------------------------------------------ front matter
sec = s.new_section(page_fmt="lowerRoman", start=2)
s.running_header(sec, TITLE)

s.heading_plain("Project Team")
s.p("PartnerLink was specified, built and verified by Group 5 for the Software Engineering course at GIKI, "
    "supervised by the course instructor, Mr. Israr Ahmad.")
s.table(["Member", "Registration", "Role", "Main responsibilities"], [
    ("Abdul Rafay", "2024017", "Team Lead", "Planning, scope and change control; hosting and deployment (F13); "
                                            "verification of deployment requirements."),
    ("Haris Farooq", "2024395", "Lead Developer", "Front end and API implementation; diagrams and design "
                                                  "elements of Appendices B and D."),
    ("Asad Akmal", "2024355", "QA Engineer", "Acceptance tests and verification of the functional and "
                                             "nonfunctional requirements (Appendix D)."),
    ("Zawar Fahim", "2024494", "Documentation Lead", "This SRS, the user documentation and the consistency of "
                                                     "all project documents."),
], [1.25, 1.0, 1.35, 2.9], size=10)

s.page_break()
s.heading_plain("Revision History")
revisions = list(D.REVISIONS) + [
    ("Group 5", "4 Dec. 2026", "Kept the Version 2.0 text and expanded it to the full course SRS structure: project "
                               "team, final UI screens, feature-based requirement identifiers, examples and added "
                               "requirements, numbered nonfunctional requirements, Sections 6.1 to 6.4, Appendix B "
                               "analysis models (conceptual model, data flow diagrams, communication and sequence "
                               "diagrams), bidirectional requirement and design traceability per NASA SWE-059, "
                               "elicitation sources, data dictionary, fully dressed use cases and editable sources",
     "2.1")]
s.table(["Name", "Date", "Reason For Changes", "Version"], revisions, [1.45, 0.9, 3.45, 0.7], size=8.5, center=(3,))

for title, code in (("Table of Contents", 'TOC \\o "1-2" \\h \\z \\u'),
                    ("List of Figures", f'TOC \\h \\z \\t "{FIG_STYLE},1"'),
                    ("List of Tables", f'TOC \\h \\z \\t "{TAB_STYLE},1"')):
    if title != "List of Tables":
        s.page_break()
    else:
        s.p("", space_after=0)
    s.heading_plain(title, size=16 if title.startswith("List") else 18)
    add_field(doc.add_paragraph(), code, "Update this field in Word to build the list.")

# ------------------------------------------------------------------ body (draft text kept; additions around it)
sec = s.new_section(page_fmt="decimal", start=1)
s.running_header(sec, TITLE)


def lead(t):  # bold the label before the first colon, as in the draft's Word formatting
    m = re.match(r"^([^:`]{2,48}): (.*)$", t, re.S)
    return f"**{m[1]}:** {m[2]}" if m else t


def draft(heading, bold_leads=False, skip=(), replace=None, after=None):
    """Writes the draft text under a heading. replace: {index: new text}; after: {index: [extra items]}."""
    items = [(k, t) for k, t in D.under(heading) if k != "table"]
    bullets = []
    for i, (k, t) in enumerate(items):
        if i in skip:
            continue
        t = (replace or {}).get(i) or D.R(t)
        t = D.mono(D.fix(t))
        if k == "bullet":
            bullets.append(lead(t) if bold_leads else t)
            bullets += (after or {}).get(i, [])
        else:
            if bullets:
                s.bullets(bullets)
                bullets = []
            s.p(t)
            for extra in (after or {}).get(i, []):
                s.p(extra)
    if bullets:
        s.bullets(bullets)


# ---- 1 Introduction
s.h1("1.\tIntroduction")
s.h2("1.1\tPurpose")
draft("1.1\tPurpose", replace={2: "This is Version 2.1, the final version of the SRS. It succeeds Versions 1.0 to "
                                   "2.0."})
s.h2("1.2\tDocument Conventions")
draft("1.2\tDocument Conventions", replace={
    0: "Functional requirements have unique identifiers of the form REQ-<feature>-<n>, for example REQ-AUTH-01. The "
       "feature prefixes are AUTH, PRF, FAC, APR, MAT, DIR, PRJ, MEM, RCH, PHO, DEL, LND and DEP (Section 4). Version "
       "2.1 replaced the REQ-1 to REQ-80 numbering of Version 2.0: each of those requirements keeps its wording, in "
       "the same order, as the first requirements of its feature. Appendix D maps every requirement to its feature.",
    6: "Figures and tables are numbered by section (Figure 3.1, Figure B.4, Table D.2) and are listed after the "
       "table of contents."},
    after={0: ["Nonfunctional requirements have identifiers of the form NFR-<area>-<n>, for example NFR-SEC-03 "
               "(Section 5). Business rules are numbered BR-1 to BR-10.",
               "Design elements have identifiers of the form DE-<kind>-<n> (UI, API, SVC, DB, INF, EXT); elicitation "
               "sources are SRC-01 to SRC-08; use cases are UC-01 to UC-16. Appendix D links all of them."]})
s.h2("1.3\tIntended Audience and Reading Suggestions")
draft("1.3\tIntended Audience and Reading Suggestions", bold_leads=True, replace={
    5: "Section 1 introduces the document. Section 2 describes the product, its architecture and its environment. "
       "Section 3 describes the external interfaces. Section 4 gives the functional "
       "requirements by feature, each with an example. Section 5 gives the nonfunctional requirements and Section 6 "
       "the data model and other requirements. Appendix A is the glossary, Appendix B the analysis models, Appendix "
       "C the TBD list and future enhancements and Appendix D the traceability matrix. Appendices E to H hold the "
       "elicitation sources, the data dictionary, the fully dressed use cases and the editable sources. All readers "
       "are advised to read Sections 1 and 2 first."})
s.h2("1.4\tProduct Scope")
draft("1.4\tProduct Scope")
s.h2("1.5\tReferences")
refs = [t for k, t in D.under("1.5\tReferences")] + [
    "[9] Vercel, “Using the Python Runtime with Vercel Functions” and Neon, “Neon "
    "documentation.” [Online]. Available: https://vercel.com/docs and https://neon.tech/docs. [Accessed: Nov. "
    "30, 2026].",
    "[10] NASA, NASA Software Engineering Handbook (NASA-HDBK-2203), “SWE-059: Bidirectional Traceability "
    "Between Software Requirements and Software Design.” [Online]. Available: https://swehb.nasa.gov. "
    "[Accessed: Dec. 4, 2026]."]
for ref in refs:
    para = s.p(ref, space_after=4)
    para.paragraph_format.left_indent = Inches(0.45)
    para.paragraph_format.first_line_indent = Inches(-0.45)

# ---- 2 Overall description
s.h1("2.\tOverall Description")
s.h2("2.1\tProduct Perspective")
draft("2.1\tProduct Perspective", after={2: [
    "Figure B.22 breaks the two upper tiers into components and Figure B.23 shows where each part runs."]})
s.h2("2.2\tProduct Functions")
draft("2.2\tProduct Functions")
s.h2("2.3\tUser Classes and Characteristics")
draft("2.3\tUser Classes and Characteristics")
s.h2("2.4\tOperating Environment")
draft("2.4\tOperating Environment", bold_leads=True)
s.h2("2.5\tDesign and Implementation Constraints")
draft("2.5\tDesign and Implementation Constraints")
s.h2("2.6\tUser Documentation")
draft("2.6\tUser Documentation")
s.h2("2.7\tAssumptions and Dependencies")
draft("2.7\tAssumptions and Dependencies",
      replace={0: "**Assumptions.** The team assumes that:", 4: "**Dependencies.** The project depends on:"},
      after={2: ["users who choose Reach out have a Google account or can sign in to Gmail;"]})

# ---- 3 External interfaces
s.h1("3.\tExternal Interface Requirements")
s.h2("3.1\tUser Interfaces")
draft("3.1\tUser Interfaces", bold_leads=True)
s.p("Figures 3.1 to 3.9 are screenshots of the final release, taken from the running application with the "
    "demonstration data; the photos are generated initials, not real people. They show the landing page (Figures 3.1 "
    "and 3.2), Register (Figure 3.3), the student dashboard (Figure 3.4), Discovery (Figure 3.5), Projects (Figure "
    "3.6), Profile (Figure 3.7), Approvals (Figure 3.8) and the phone layout (Figure 3.9).")
for img, label, cap in (
        ("ui_landing.png", "Figure 3.1", "Landing page after the hero has built itself"),
        ("ui_landing_opening.png", "Figure 3.2", "Landing page opening frame (“Scroll to explore”)"),
        ("ui_register.png", "Figure 3.3", "Register page with role selector and photo picker"),
        ("ui_dashboard.png", "Figure 3.4", "Student dashboard with statistics and score ruler"),
        ("ui_discovery.png", "Figure 3.5", "Discovery page (student directory, faculty view)"),
        ("ui_projects.png", "Figure 3.6", "Projects page (student view, one project joined)"),
        ("ui_profile.png", "Figure 3.7", "Profile page with photo, fields and domains"),
        ("ui_approvals.png", "Figure 3.8", "Approvals page (administrator, pending filter)")):
    s.figure(SCREENS + img, label, cap, width=6.2)
a, b = Image.open(SCREENS + "ui_mobile_landing.png").convert("RGB"), Image.open(SCREENS + "ui_mobile_projects.png").convert("RGB")
pair = Image.new("RGB", (a.width + b.width + 60, max(a.height, b.height)), (255, 255, 255))
pair.paste(a, (0, 0))
pair.paste(b, (a.width + 60, 0))
pair.save(SCREENS + "ui_mobile_pair.png")
s.figure(SCREENS + "ui_mobile_pair.png", "Figure 3.9", "Phone layout at 390 pixels: landing page and Projects page",
         width=4.6)
s.h2("3.2\tHardware Interfaces")
draft("3.2\tHardware Interfaces")
s.h2("3.3\tSoftware Interfaces")
_items = D.under("3.3\tSoftware Interfaces")
s.p(D.mono(D.fix(_items[0][1])))
s.table_caption("Table 3.1", "Main API endpoints")
_rows = [(r[0], f"`{r[1]}`", r[2], r[3]) for r in _items[2][1][1:]] + [
    ("GET", "`/api/health`", "Anyone", "Status and time (added in Version 2.1)"),
    ("POST", "`/api/matches/recompute`", "Administrator", "Recalculate every pair (added in Version 2.1)")]
s.table(["Method", "Path", "Who", "Purpose"], _rows, [1.05, 2.75, 1.2, 1.5], size=9)
s.bullets([lead(D.mono(D.fix(t))) for k, t in _items[3:] if k == "bullet"])
s.h2("3.4\tCommunications Interfaces")
draft("3.4\tCommunications Interfaces", after={1: [
    "Errors are returned as JSON with a `detail` field holding a readable message, and with the usual status codes: "
    "400 invalid request, 401 not signed in, 403 not allowed, 404 not found, 409 conflict, 422 failed validation."]})

# ---- 4 System features
s.h1("4.\tSystem Features")
draft("4.\tSystem Features", replace={0: (
    "The functional requirements are organised by system feature, F1 to F13. Each feature gives its description "
    "and priority, its stimulus/response sequences and its functional requirements. The sequence, activity and state "
    "machine diagrams that explain them are in Appendix B.")})
s.p(f"Version 2.1 adds a worked example to every feature, and adds requirements after the ones of Version 2.0, "
    f"for {N_FR} functional requirements in all. Appendix D traces every requirement to the design elements that "
    f"implement it.")
for n, f in enumerate(D.FEATURES, 1):
    s.h2(f"4.{n}\t{D.FEATURE_HEAD[f'4.{n}']}")
    s.h3(f"4.{n}.1\tDescription and Priority")
    for d in f["desc_draft"]:
        s.block(d)
    prio = [t for k, t in D.under(f"4.{n}.1\tDescription and Priority") if t.startswith("Priority")][0]
    s.block("**Priority:**" + prio[len("Priority:"):])
    s.h3(f"4.{n}.2\tStimulus/Response Sequences")
    for st, rs in f["stim_all"]:
        s.stim(D.mono(st), D.mono(rs))
    s.h3(f"4.{n}.3\tExample")
    s.block(f["example"])
    s.h3(f"4.{n}.4\tFunctional Requirements")
    for r in f["reqs"]:
        s.req(r["id"], D.mono(r["text"]) if r["draft"] else r["text"])

# ---- 5 NFRs
s.h1("5.\tOther Nonfunctional Requirements")
s.p(f"Version 2.1 numbers the nonfunctional requirements ({N_NFR} in all) so that they can be traced to design "
    "elements in the same way as the functional requirements (Appendix D). Statements that explain rather than "
    "require are kept as notes without a number.")
for secno, (name, intro, entries) in D.NFRS.items():
    s.h2(f"{secno}\t{name}")
    for t in intro:
        s.p(t)
    for e in entries:
        if e["id"] is None:
            s.block(D.mono(e["text"]))
        else:
            s.req(e["id"], D.mono(e["text"]), hang=1.05)
s.h2("5.5\tBusiness Rules")
for i, br in enumerate(D.BUSINESS_RULES, 1):
    s.req(f"BR-{i}", br, hang=0.6)

# ---- 6 Other requirements
s.h1("6.\tOther Requirements")
_six = [t for k, t in D.under("6.\tOther Requirements")]
s.h2("6.1\tDatabase Requirements")
_db = D.fix(_six[0]).replace("Database requirements. ", "")
for w in ("users", "students", "professors", "domains", "student_domains", "professor_domains", "project_domains",
          "professor_approvals", "projects", "project_members", "matches"):
    _db = re.sub(r"(?<![`\w])" + w + r"(?= (holds|and|hold|caches|link)\b|;|,)", f"`{w}`", _db, count=1)
_db = _db.replace("told apart by kind", "told apart by `kind`")
s.p(_db)
s.p("Figure B.1 is the conceptual data model of these entities (added in Version 2.1). Appendix F.1 lists every "
    "column, and NFR-INT-01 states the integrity rules.")
s.h2("6.2\tLegal and Privacy Requirements")
s.p(D.fix(_six[1]).replace("Legal and ethical requirements. ", ""))
s.bullets(["Photos are the user’s own; the registration hint explains that the photo is shown on the user’s "
           "card.",
           "The privacy condition for promoting PartnerLink to the whole student body is NFR-SAF-04 (Section 5.2)."])
s.h2("6.3\tData Retention")
s.bullets([D.R(t) for t in [
    "Accounts and their data are kept until the account holder deletes them; deletion is immediate and complete "
    "(REQ-DEL-04).",
    "Match scores are derived data: they are recalculated on profile changes and removed with either student "
    "(REQ-MAT-09).",
    "Approval records keep only the latest decision for each professor (future enhancement E-7 would keep a full "
    "history).",
    "PartnerLink keeps no separate backup copies; backups are those provided by the hosting database service. The "
    "local development database is a file excluded from the repository."]])
s.h2("6.4\tContinued Operation, Change Control and Traceability Maintenance")
for t in _six[2:4]:
    head, rest = t.split(". ", 1)
    s.p(f"**{head}.** {D.fix(rest)}")
s.p("Each change request also updates the traceability matrix of Appendix D: new or changed requirements are linked "
    "to their design elements, removed design elements are traced back to the requirements they affected, and the "
    "completeness check is run again before the change is accepted (Appendix D.6).")

# ---- Appendix A
s.h1("Appendix A: Glossary")
for term, definition in D.GLOSSARY:
    s.p(f"**{term}:** {definition}", space_after=4)

# ---- Appendix B
s.h1("Appendix B: Analysis Models")
s.p("This appendix holds the analysis and design models of PartnerLink. Every model was drawn from the "
    "implemented system (its data model, API endpoints and pages), so the figures and the code agree. The editable "
    "sources of every figure are listed in Appendix H.")
s.h2("B.1\tConceptual Data Model")
s.p("Figure B.1 shows the main entities and how they relate, without implementation detail. A user is a student, a "
    "faculty member or an administrator. Students and faculty choose domains; faculty post projects; students join "
    "projects through team memberships; every pair of students has one match score; and every faculty member has "
    "one approval request decided by an administrator.")
s.figure(DIAG + "fig_conceptual.png", "Figure B.1", "Conceptual data model")

s.h2("B.2\tMatch Score Worked Example")
_b = D.under("Appendix B: Analysis Model — Match Score Worked Example")
_intro = D.fix(_b[0][1]).replace(
    "The one analysis model kept is the one the QA Engineer needs most.",
    "Version 2.1 restores a full set of models in this appendix; the worked example below is the one the QA "
    "Engineer needs most.")
s.p(_intro)
s.p("**Inputs.** " + _b[1][1].split(". ", 1)[1])
s.table_caption("Table B.1", "Worked example inputs")
s.table(_b[2][1][0], [tuple(r) for r in _b[2][1][1:]], [1.5, 2.5, 2.5], size=10)
s.p("**Calculation.**")
s.table_caption("Table B.2", "Worked example calculation")
_calc = [tuple(r) for r in _b[4][1][1:]]
_calc[-1] = ("**S (score)**", _calc[-1][1], "", "", f"**{_calc[-1][4]}**")
s.table(_b[4][1][0], _calc, [1.35, 2.85, 0.65, 0.6, 0.75], size=9.5, center=(2, 3, 4))
s.p(D.fix(_b[5][1]))
s.p("**Observation.** " + D.mono(D.fix(_b[6][1])).split(". ", 1)[1].replace(" domains list", " `domains` list"))

s.h2("B.3\tUse Case Diagram")
s.p("Figure B.2 shows the use cases of each actor. Student, faculty member and administrator all generalise a "
    "signed-in user, who can sign in and out, edit their profile and photo, browse students, reach out and delete "
    "their account. Each use case is written out in full in Appendix G.")
s.figure(DIAG + "fig_usecase.png", "Figure B.2", "Use case diagram of PartnerLink", width=6.1)

s.h2("B.4\tClass Diagram")
s.p("Figure B.3 is the class diagram of the domain model, with the main attributes and operations of each class "
    "and the enumerations that constrain them.")
s.figure(DIAG + "fig_class.png", "Figure B.3", "Class diagram of the PartnerLink domain model")

s.h2("B.5\tSequence Diagrams")
s.p("Figures B.4 to B.8 show the five core scenarios as sequence diagrams: registration (SD-01), faculty approval "
    "and first project (SD-02), joining a project (SD-03), viewing ranked matches (SD-04) and deleting an account "
    "(SD-05). Each shows the browser page, the API router, supporting modules and the database, and the "
    "alternative paths that end in an error response.")
for img, label, cap in (("fig_seq_register.png", "Figure B.4", "Sequence diagram: student registration with profile photo"),
                        ("fig_seq_approval.png", "Figure B.5", "Sequence diagram: faculty approval and first project "
                                                               "posting"),
                        ("fig_seq_join.png", "Figure B.6", "Sequence diagram: a student joins a project"),
                        ("fig_seq_recommendations.png", "Figure B.7", "Sequence diagram: a student views ranked matches"),
                        ("fig_seq_delete.png", "Figure B.8", "Sequence diagram: a user deletes their account")):
    s.figure(DIAG + img, label, cap)

s.h2("B.6\tCommunication Diagrams")
s.p("Figures B.9 and B.10 show two scenarios as communication diagrams, which emphasise which objects work "
    "together rather than the timing. Messages are numbered in nested order (1, 1.1, 1.1.1).")
s.figure(DIAG + "fig_comm_post_project.png", "Figure B.9", "Communication diagram: posting a project")
s.figure(DIAG + "fig_comm_update_profile.png", "Figure B.10", "Communication diagram: saving a profile re-ranks matches")

s.h2("B.7\tState Diagrams")
s.p("Figure B.11 shows the lifecycle of a faculty account through the approval workflow, and Figure B.12 the "
    "lifecycle of an FYP project, including the derived Full state while it is open.")
s.figure(DIAG + "fig_state_faculty.png", "Figure B.11", "State machine diagram: faculty account approval status")
s.figure(DIAG + "fig_state_project.png", "Figure B.12", "State machine diagram: FYP project lifecycle")

s.h2("B.8\tActivity Diagrams")
s.p("Figure B.13 is the registration workflow and Figure B.14 the swimlane workflow from posting a project to a "
    "complete team.")
s.figure(DIAG + "fig_act_register.png", "Figure B.13", "Activity diagram: registration workflow", width=5.4)
s.figure(DIAG + "fig_act_project.png", "Figure B.14", "Activity diagram: from project posting to a complete team", width=5.9)

s.h2("B.9\tData Flow Diagrams")
s.p("The data flow diagrams decompose PartnerLink from the context level to Level 2. Figure B.15 is the context "
    "(Level-0) diagram. Figure B.16 breaks the system into eight processes and seven data stores (D1 to D7). "
    "Figures B.17 and B.18 decompose the three processes with the most internal logic: 3.0 Compute and rank "
    "matches, and 5.0 and 6.0, project management and membership. Figure B.19 shows the whole decomposition.")
s.figure(DIAG + "fig_context.png", "Figure B.15", "System context diagram (Level-0 DFD) of PartnerLink")
s.figure(DIAG + "fig_dfd_level1.png", "Figure B.16", "Level 1 data flow diagram (processes 1.0 to 8.0)")
s.figure(DIAG + "fig_dfd_level2_matching.png", "Figure B.17", "Level 2 data flow diagram for process 3.0")
s.figure(DIAG + "fig_dfd_level2_projects.png", "Figure B.18", "Level 2 data flow diagram for processes 5.0 and 6.0")
s.figure(DIAG + "fig_dfd_decomposition.png", "Figure B.19", "Process decomposition, context to Level 2")

s.h2("B.10\tEntity-Relationship Diagram")
s.p("Figure B.20 is the entity-relationship diagram of the eleven tables, in crow’s foot notation with "
    "primary and foreign keys.")
s.figure(DIAG + "fig_er.png", "Figure B.20", "Entity-relationship diagram of the PartnerLink database")
s.h2("B.11\tHigh-Level Architecture")
s.p("Figure B.21 shows the layered three-tier client-server architecture described in Section 2.1.")
s.figure(DIAG + "fig_architecture.png", "Figure B.21", "High-level architecture (layered three-tier client\u2013server)")
s.h2("B.12\tComponent Diagram")
s.p("Figure B.22 shows the logical components of the web client and the API, the REST interface between them and "
    "their dependencies on the database and Gmail.")
s.figure(DIAG + "fig_component.png", "Figure B.22", "Component diagram")
s.h2("B.13\tDeployment Diagram")
s.p("Figure B.23 shows where each part runs: the browser on the user’s device, the static build and the Python "
    "function on Vercel, the database on Neon and the developer workstation that deploys new versions.")
s.figure(DIAG + "fig_deployment.png", "Figure B.23", "Deployment diagram")

# ---- Appendix C
s.h1("Appendix C: TBD List and Future Enhancements")
s.p("Table C.1 records how each of the 27 TBD items of Version 1.2 was closed: decided in a requirement of this SRS, "
    "or moved to the future enhancements of Table C.2.")
s.table_caption("Table C.1", "Resolution of the Version 1.2 TBD items")
s.table(["ID", "Open question (v1.2)", "Resolution"], TBD_RESOLUTIONS, [0.65, 2.25, 3.6], size=9)
for k, t in D.under("Appendix C: Future Enhancements"):
    if k == "p":
        s.p(D.fix(t))
s.table_caption("Table C.2", "Future enhancements")
s.table(["ID", "Enhancement", "Origin", "Note"], FUTURE, [0.5, 2.6, 1.0, 2.4], size=9.5)

# ---- Appendix D
s.h1("Appendix D: Requirements Traceability Matrix")
s.h2("D.1\tApproach")
for k, t in D.under("Appendix D: Traceability Matrix"):
    if k == "p":
        s.p(D.fix(t))
s.p("Following NASA SWE-059 [10], Version 2.1 extends the matrix to bidirectional traceability between the "
    "software requirements and the software design. Every requirement maps forward to the design elements that "
    "implement it, and every design element maps back to the requirements that caused it. The matrix has these "
    "properties:")
s.bullets([
    "**Unique identifiers:** requirements (REQ-..., NFR-...), design elements (DE-...), sources (SRC-...) and use "
    "cases (UC-...) each have a unique, stable identifier (Section 1.2).",
    "**Forward traceability (Table D.2):** each requirement lists its feature, the Scope Document objective it "
    "supports, its source, its design elements, its verification method and the person who verifies it.",
    "**Backward traceability (Table D.3):** each design element lists every requirement that traces to it, so a "
    "change to a page, router or table shows at once which requirements to re-verify.",
    "**Completeness (Table D.4):** an automated check confirms that no requirement lacks a design element and no "
    "design element lacks a requirement.",
    "**Maintenance and review (D.6):** the matrix is updated with every change request and reviewed at each major "
    "milestone.",
])
s.p("Design elements are pages, modules, routers, tables and infrastructure items of the release in the repository "
    "[5]. Nonfunctional requirements list their Section 5 subsection in the feature column.")

s.h2("D.2\tDesign Element Register")
s.table_caption("Table D.1", "Design element register")
s.table(["ID", "Design element", "Kind", "Implementation", "Reqs"],
        [(d[0], d[1], d[2], d[3], str(len(BACK[d[0]]))) for d in DESIGN], [0.85, 1.75, 0.95, 2.55, 0.4],
        size=8.5, center=(4,))

s.h2("D.3\tForward Traceability: Requirements to Design")
s.table_caption("Table D.2", "Forward traceability")
s.table(["REQ ID", "Feature", "Objective", "Source", "Design elements", "Method", "Verified by"],
        [(rid, area, obj, ", ".join(srcs), ", ".join(des), method, who)
         for rid, area, des, srcs, method, obj, who in ALL_REQS],
        [0.9, 0.4, 0.55, 0.55, 2.0, 0.45, 1.65], size=7.5, center=(1, 2, 5))

s.h2("D.4\tBackward Traceability: Design to Requirements")
s.table_caption("Table D.3", "Backward traceability")
s.table(["Design element", "Name", "Traced from requirements"],
        [(d, DE_IDS[d][1], ", ".join(r)) for d, r in BACK.items()], [0.85, 1.5, 4.15], size=7.5)

s.h2("D.5\tCoverage Summary")
s.table_caption("Table D.4", "Traceability completeness check")
s.table(["Measure", "Result"], [
    ("Functional requirements", f"{N_FR} ({N_DRAFT} from Version 2.0, {N_FR - N_DRAFT} added in Version 2.1)"),
    ("Nonfunctional requirements", str(N_NFR)),
    ("Design elements", str(len(DE_IDS))),
    ("Requirement to design links", str(N_LINKS)),
    ("Requirements with at least one design element (forward)", f"{len(ALL_REQS)} of {len(ALL_REQS)} (100%)"),
    ("Design elements with at least one requirement (backward)", f"{len(DE_IDS)} of {len(DE_IDS)} (100%)"),
    ("Requirements with a recorded source", f"{len(ALL_REQS)} of {len(ALL_REQS)} (100%)"),
    ("Unknown or duplicate identifiers", "0"),
], [3.9, 2.6], size=10)
s.p("The check runs every time this document is generated from its sources (Appendix H): the build stops if a "
    "requirement has no design element, names an unknown one, or if a design element is not traced from any "
    "requirement.")

s.h2("D.6\tMaintenance and Milestone Reviews")
s.p("The matrix is maintained throughout the project lifecycle. Each change request updates it in the same change "
    "as the requirement, and the matrix is reviewed at every major milestone for completeness and consistency. "
    "Table D.5 records the reviews so far; the next review is due with the next change request or release.")
s.table_caption("Table D.5", "Traceability reviews at project milestones")
s.table(["Milestone", "Date", "Version", "What was checked", "Result"],
        [tuple(c.format(coverage=COVERAGE) for c in r) for r in REVIEW_LOG], [1.2, 0.85, 0.6, 2.2, 1.65], size=9,
        center=(2,))

# ---- Appendix E
s.h1("Appendix E: Elicitation Sources Register")
s.p("Table E.1 lists the sources the requirements were elicited from; Table D.2 names the source of every "
    "requirement. Student and faculty interviews and a questionnaire were planned in the Feasibility Report [1] but "
    "were not conducted for Release 1.0; the team relied on the documents, the comparative study and reviews of the "
    "running prototype listed here.")
src_count = {x[0]: sum(1 for r in ALL_REQS if x[0] in r[3]) for x in SOURCES}
s.table_caption("Table E.1", "Elicitation sources register")
s.table(["ID", "Source", "Type", "Date", "What it contributed", "Reqs"],
        [(x[0], x[1], x[2], x[3], x[4], str(src_count[x[0]])) for x in SOURCES],
        [0.6, 1.45, 0.95, 0.8, 2.3, 0.4], size=8.5, center=(5,))

# ---- Appendix F
s.h1("Appendix F: Data Dictionary and Validation Rules")
s.p("This appendix gives the exact data PartnerLink stores and accepts. It is the counterpart of the domain data "
    "formats in other SRS documents.")
s.h2("F.1\tData Dictionary")
s.table_caption("Table F.1", "Tables and columns")
s.table(["Table", "Columns and constraints"], DATA_DICT, [1.4, 5.1], size=9)
s.h2("F.2\tValidation Rules")
s.table_caption("Table F.2", "Validation rules and responses")
s.table(["Field or action", "Rule", "Response when it fails"], VALIDATION, [1.4, 2.7, 2.4], size=9)
s.h2("F.3\tReference Lists")
s.p(D.R("The skill and research-domain lists are loaded at start-up (REQ-DEP-04)."))
s.table_caption("Table F.3", "Skill and research-domain lists")
s.table(["List", "Entries"], [
    ("Skills (12)", "Python, PyTorch, OpenCV, C/C++, Arduino, PCB Design, React, Node.js, PostgreSQL, Networking, "
                    "Linux, Go"),
    ("Research domains (8)", "Computer Vision, Embedded Systems, NLP, Robotics, Web Platforms, Cybersecurity, Machine "
                             "Learning, Distributed Systems"),
], [1.5, 5.0], size=9.5)

# ---- Appendix G
s.h1("Appendix G: Fully Dressed Use Cases")
s.p("Each use case gives its primary actor, stakeholders and interests, preconditions, success guarantee, main "
    "success scenario, extensions, special requirements and the requirements it covers. The use case diagram is "
    "Figure B.2.")
for i, uc in enumerate(USE_CASES, 1):
    s.h3(f"G.{i}\t{uc['id']} {uc['name']}")
    s.kv_table([
        ("Primary actor", uc["actor"]),
        ("Stakeholders and interests", uc["stake"]),
        ("Preconditions", uc["pre"]),
        ("Success guarantee", uc["post"]),
        ("Main success scenario", [f"{k}. {t}" for k, t in enumerate(uc["main"], 1)]),
        ("Extensions", uc["ext"]),
        ("Special requirements", uc["special"]),
        ("Requirements", uc["reqs"]),
    ])

# ---- Appendix H
s.h1("Appendix H: Editable Sources and Links")
s.h3("H.1\tQuick Links")
s.table_caption("Table H.1", "Quick links")
s.table(["Item", "Where"], [
    ("Live application", "https://partnerlink-blush.vercel.app [7]"),
    ("Source code", "https://github.com/AsadAkmal11/PartnerLink [5]"),
    ("This SRS (Word and PDF)", "docs/SRS/PartnerLink_SRS_Group_5_v2.1_Final.docx and .pdf"),
    ("All figures (PNG)", "docs/SRS/diagrams/ and docs/SRS/screens/"),
], [1.8, 4.7], size=9.5)
s.h3("H.2\tAll Sources")
s.p("Every figure and this document are generated from text sources in the repository, so they can be edited and "
    "rebuilt; rebuilding also re-runs the traceability check of Appendix D.5.")
s.table_caption("Table H.2", "Editable sources")
s.table(["File", "What it produces"], [
    ("docs/SRS/source/umlkit.py", "Drawing toolkit for every UML and data flow figure"),
    ("docs/SRS/source/diagrams_c.py", "Figures B.1, B.5, B.7 to B.10 and B.16 to B.19"),
    ("docs/SRS/diagrams/*.png", "Figures B.2 to B.4, B.6, B.11 to B.15 and B.20 to B.23 (images from Version 2.0)"),
    ("docs/SRS/screens/*.png", "Figures 3.1 to 3.9, captured from the running application"),
    ("docs/SRS/source/draft_v20.txt", "The Version 2.0 text, kept word for word in this version"),
    ("docs/SRS/source/restore.py", "Reads the Version 2.0 text, maps old to new identifiers and merges the additions"),
    ("docs/SRS/source/srs_data.py", "Requirements, design elements and sources (Sections 4 and 5, Appendices D, E)"),
    ("docs/SRS/source/srs_extra.py", "Use cases, glossary, TBD resolutions, data dictionary (Appendices A, C, F, G)"),
    ("docs/SRS/source/build_srs.py", "This document, including the traceability tables and checks"),
    ("docs/SRS/source/finalize.ps1", "Word step: fills the contents, lists and page numbers and exports the PDF"),
], [2.6, 3.9], size=9)

s.save(DOCX)
print(DOCX)
print(f"functional {N_FR}, nonfunctional {N_NFR}, design elements {len(DE_IDS)}, links {N_LINKS}")
