"""SRS v2.1 additions: conceptual model, DFDs, communication and extra sequence diagrams."""
import sys

from umlkit import ACCENT, FILL, FILL_ALT, FILL_DARK, FILL_GREEN, FILL_SYS, INK, MUTED, WHITE, Diagram

OUT = sys.argv[1] if len(sys.argv) > 1 else "."


# ------------------------------------------------------------------ conceptual data model
def conceptual():
    d = Diagram(1300, 640)

    def ent(x, y, name, sub, w=200, h=64, fill=FILL):
        d.rect(x, y, w, h, fill=fill, radius=8, width=1.6)
        d.text(x + w / 2, y + 24, name, 14, bold=True)
        d.text(x + w / 2, y + 45, sub, 10.5, color=MUTED)

    def m(x, y, t, align="center"):
        d.text(x, y, t, 11, bold=True, color=ACCENT, align=align)

    ent(550, 20, "User", "GIKI account, role, photo")
    ent(120, 210, "Student", "program, CGPA, bio")
    ent(550, 210, "Domain", "skill or research area")
    ent(980, 210, "Faculty member", "department, bio")
    ent(120, 400, "Team membership", "student in a project")
    ent(550, 400, "Project", "title, summary, team size")
    ent(980, 400, "Approval request", "status, note, time")
    ent(120, 560, "Match", "score for a pair of students", h=60)
    ent(980, 560, "Administrator", "reviews faculty", h=60, fill=FILL_ALT)

    # User generalisations
    d.line([(560, 84), (300, 210)], 1.4)
    d.label(410, 140, "is a", 11, italic=True)
    m(548, 98, "1", "right")
    m(282, 190, "0..1", "right")
    d.line([(740, 84), (1000, 210)], 1.4)
    d.label(890, 140, "is a", 11, italic=True)
    m(752, 98, "1", "left")
    m(1018, 190, "0..1", "left")
    d.line([(750, 40), (1270, 40), (1270, 590), (1180, 590)], 1.4)
    d.label(1100, 40, "is a", 11, italic=True)
    m(762, 28, "1", "left")
    m(1196, 578, "0..1", "left")
    # Domain links
    d.line([(320, 242), (550, 242)], 1.4)
    d.label(435, 230, "has skills / wants", 11, italic=True)
    m(334, 260, "*", "left")
    m(536, 260, "*", "right")
    d.line([(980, 242), (750, 242)], 1.4)
    d.label(865, 230, "researches", 11, italic=True)
    m(966, 260, "*", "right")
    m(764, 260, "*", "left")
    d.line([(650, 400), (650, 274)], 1.4)
    d.label(692, 337, "involves", 11, italic=True)
    m(662, 290, "*", "left")
    m(662, 386, "*", "left")
    # Projects and teams
    d.line([(1000, 274), (750, 420)], 1.4)
    d.label(880, 340, "posts", 11, italic=True)
    m(996, 292, "1", "right")
    m(766, 432, "*", "left")
    d.line([(550, 432), (320, 432)], 1.4)
    d.label(435, 420, "has members", 11, italic=True)
    m(536, 450, "1", "right")
    m(334, 450, "*", "left")
    d.line([(220, 274), (220, 400)], 1.4)
    d.label(256, 337, "joins", 11, italic=True)
    m(232, 290, "1", "left")
    m(232, 386, "*", "left")
    # Matches
    d.line([(120, 242), (60, 242), (60, 590), (120, 590)], 1.4)
    d.label(60, 420, "pairs", 11, italic=True)
    m(106, 230, "2", "right")
    m(106, 578, "*", "right")
    # Approvals
    d.line([(1080, 274), (1080, 400)], 1.4)
    d.label(1112, 337, "has", 11, italic=True)
    m(1092, 290, "1", "left")
    m(1092, 386, "1", "left")
    d.line([(1080, 464), (1080, 560)], 1.4, dash=(6, 4))
    d.label(1122, 512, "decides", 11, italic=True)
    m(1092, 478, "*", "left")
    m(1092, 548, "0..1", "left")
    return d.save(f"{OUT}/fig_conceptual.png")


# ------------------------------------------------------------------ DFD level 1
def dfd_level1():
    d = Diagram(1500, 955)

    def ext(x, y, w, name, dup=False):
        d.dfd_entity(x, y, w, 56, name)
        if dup:  # Gane-Sarson duplicate marker
            d.line([(x, y + 14), (x + 14, y)], 1.4)

    P = {}
    P[1] = d.dfd_process(300, 250, "1.0", "Register and\nsign in")
    P[2] = d.dfd_process(620, 250, "2.0", "Maintain profiles\nand photos")
    P[3] = d.dfd_process(940, 250, "3.0", "Compute and\nrank matches")
    P[8] = d.dfd_process(1260, 250, "8.0", "Prepare\nreach out")
    P[4] = d.dfd_process(300, 600, "4.0", "Search\ndirectories")
    P[5] = d.dfd_process(620, 600, "5.0", "Manage\nprojects")
    P[6] = d.dfd_process(940, 600, "6.0", "Manage project\nmembership")
    P[7] = d.dfd_process(1260, 600, "7.0", "Review faculty\napprovals")

    ext(330, 40, 260, "Student or faculty member")
    ext(870, 40, 140, "Student", dup=True)
    ext(1150, 40, 220, "Student or faculty", dup=True)
    ext(1385, 40, 105, "Gmail")
    ext(20, 572, 160, "Student or\nfaculty", dup=True)
    ext(630, 846, 170, "Faculty member")
    ext(960, 846, 150, "Student", dup=True)
    ext(1230, 846, 170, "Administrator")

    d.dfd_store(220, 420, 160, "D1", "users")
    d.dfd_store(540, 420, 160, "D2", "profiles")
    d.dfd_store(860, 420, 160, "D3", "matches")
    d.dfd_store(1180, 420, 180, "D7", "approvals")
    d.dfd_store(220, 760, 160, "D4", "domains")
    d.dfd_store(470, 760, 150, "D5", "projects")
    d.dfd_store(820, 760, 140, "D6", "members")

    f = d.flow
    # external flows
    f([(400, 96), (340, 204)], "registration, credentials,\nphoto / session token", 0.45, dx=-92, both=True)
    f([(520, 96), (590, 204)], "profile, skills,\nresearch areas, photo", 0.45, dx=86)
    f([(940, 204), (940, 96)], "ranked\nmatches", 0.5, dx=40)
    f([(1260, 96), (1260, 204)], "contact\nchoice", 0.5, dx=-38)
    f([(1360, 215), (1430, 96)], "compose\nrequest", 0.5, dx=40)
    f([(180, 600), (205, 600)], None, both=True)
    d.label(110, 650, "filters /\nresults", 10.5)
    f([(680, 846), (680, 646)], "project details,\nclose, reopen,\nteams", 0.8, dx=58, both=True)
    f([(1000, 846), (1000, 646)], "join / leave,\nteam status", 0.45, dx=50, both=True)
    f([(1300, 846), (1300, 646)], "decisions\n+ note", 0.45, dx=40, both=True)
    # process to process
    f([(715, 250), (845, 250)], "changed\nprofile", 0.5, dy=-22)
    # stores
    for x, top, bottom in ((300, 296, 420), (620, 296, 420), (940, 296, 420), (1260, 454, 554), (300, 646, 760),
                           (540, 646, 760), (880, 646, 760)):
        f([(x, top), (x, bottom)], both=True)
    d.label(338, 358, "account", 10.5, bg=None)
    d.label(658, 358, "profile", 10.5, bg=None)
    d.label(976, 358, "scores", 10.5, bg=None)
    d.label(1312, 504, "status,\nadmin, time", 10.5, bg=None)
    d.label(342, 710, "skills,\nareas", 10.5, bg=None)
    d.label(580, 710, "project", 10.5, bg=None)
    d.label(924, 710, "members", 10.5, bg=None)
    f([(700, 437), (800, 437), (800, 270), (845, 270)], "profiles", 0.3, dy=-12)
    f([(540, 445), (450, 445), (450, 600), (395, 600)], "profiles", 0.55, dx=34)
    f([(1190, 454), (1190, 505), (700, 505), (700, 554)], "approved?", 0.45, dy=-12)
    f([(620, 777), (800, 777), (800, 620), (845, 620)], "project,\nteam size", 0.93, dy=-24)
    d.text(20, 938, "Gane-Sarson notation: rounded boxes are processes, open-ended boxes are data stores (D1 to D7), "
                    "shadowed boxes are external entities; a corner slash marks a repeated entity.", 10.5,
           color=MUTED, align="left")
    return d.save(f"{OUT}/fig_dfd_level1.png")


# ------------------------------------------------------------------ DFD level 2: 3.0
def dfd_level2_matching():
    d = Diagram(1300, 560)
    d.rect(20, 40, 1260, 470, fill=None, dash=(8, 6), width=1.2)
    d.text(36, 58, "3.0 Compute and rank matches", 13, bold=True, align="left")
    xs = [170, 410, 650, 890, 1130]
    names = [("3.1", "Load profile\nsets"), ("3.2", "Compute factor\nvalues"), ("3.3", "Combine\nweighted score"),
             ("3.4", "Store pair\nscore"), ("3.5", "Select top 12\npeers")]
    for x, (n, t) in zip(xs, names):
        d.dfd_process(x, 220, n, t, w=180)
    for a, b, lbl in ((xs[0], xs[1], "skills, desired,\nprimary, CGPA"), (xs[1], xs[2], "J(skills), J(domains),\nX, C, D"),
                      (xs[2], xs[3], "score 0 to 1\n(4 places)")):
        d.flow([(a + 90, 220), (b - 90, 220)])
        d.label((a + b) / 2, 140, lbl, 10.5)
        d.line([((a + b) / 2, 158), ((a + b) / 2, 216)], 1.0, MUTED, dash=(3, 3))
    d.dfd_store(85, 380, 190, "D2", "student profiles")
    d.dfd_store(325, 430, 170, "D4", "domains")
    d.dfd_store(565, 380, 170, "W", "weights (fixed)")
    d.dfd_store(805, 380, 170, "D3", "matches")
    d.flow([(170, 380), (170, 266)], "profiles", 0.5, dx=34)
    d.flow([(410, 430), (410, 266)], "skill / research\nlists", 0.55, dx=-50)
    d.flow([(650, 380), (650, 266)], "0.35, 0.25, 0.15,\n0.15, 0.10", 0.5, dx=58)
    d.flow([(890, 266), (890, 380)], "upsert one row\nper pair", 0.5, dx=-54)
    d.flow([(975, 398), (1130, 398), (1130, 266)], "scores", 0.3, dy=-12)
    d.flow([(20, 120), (170, 120), (170, 174)], "changed profile (2.0) or\nrecompute request (admin)", 0.25,
           dy=-22)
    d.flow([(1130, 174), (1130, 100), (1280, 100)], "ranked matches", 0.7, dy=-12)
    d.text(20, 540, "The weights are constants in the matching engine (app/matching.py); W is shown as a store only to "
                    "make the input visible.", 10.5, color=MUTED, align="left")
    return d.save(f"{OUT}/fig_dfd_level2_matching.png")


# ------------------------------------------------------------------ DFD level 2: 5.0 and 6.0
def dfd_level2_projects():
    d = Diagram(1300, 640)
    d.rect(20, 40, 620, 560, fill=None, dash=(8, 6), width=1.2)
    d.text(36, 58, "5.0 Manage projects", 13, bold=True, align="left")
    d.rect(660, 40, 620, 560, fill=None, dash=(8, 6), width=1.2)
    d.text(676, 58, "6.0 Manage project membership", 13, bold=True, align="left")

    d.dfd_process(170, 180, "5.1", "Validate\nproject fields")
    d.dfd_process(470, 180, "5.2", "Check owner\nand approval")
    d.dfd_process(470, 400, "5.3", "Store, close,\nreopen or delete")
    d.dfd_process(810, 180, "6.1", "Check join\neligibility")
    d.dfd_process(1130, 180, "6.2", "Add or remove\nmember")
    d.dfd_process(1130, 400, "6.3", "Return project\nwith team")

    d.dfd_store(80, 520, 170, "D7", "professor_approvals")
    d.dfd_store(385, 520, 170, "D5", "projects")
    d.dfd_store(855, 520, 190, "D6", "project_members")

    d.flow([(20, 140), (75, 140)], "title, summary,\nsize, domains", 0.0, dx=40, dy=-26)
    d.flow([(265, 180), (375, 180)], "valid fields", 0.5, dy=-12)
    d.flow([(150, 520), (150, 330), (420, 330), (420, 226)], "approved?", 0.6, dy=-12)
    d.flow([(470, 226), (470, 354)], "authorised\nrequest", 0.5, dx=48)
    d.flow([(470, 446), (470, 520)], both=True)
    d.label(510, 484, "project", 10.5, bg=None)
    d.flow([(170, 226), (170, 290), (60, 290)], "400 / 422\nwith reason", 0.7, dy=-22)

    d.flow([(660, 140), (715, 140)], "join / leave", 0.0, dx=40, dy=-12)
    d.flow([(555, 538), (700, 538), (700, 226), (760, 226)], "status, team size", 0.6, dx=-62)
    d.flow([(900, 520), (900, 226)], "members", 0.4, dx=36)
    d.flow([(905, 180), (1035, 180)], "eligible", 0.5, dy=-12)
    d.flow([(810, 134), (810, 90), (1270, 90)], "400 / 409 with reason", 0.7, dy=-12)
    d.flow([(1060, 226), (1060, 300), (980, 300), (980, 520)], "insert /\ndelete row", 0.72, dx=44)
    d.flow([(1180, 226), (1180, 354)], "updated\nmembers", 0.5, dx=40)
    d.flow([(1225, 400), (1280, 400)], "card, n / size,\nteam list", 1.0, dx=-30, dy=-26)
    return d.save(f"{OUT}/fig_dfd_level2_projects.png")


# ------------------------------------------------------------------ process decomposition
def decomposition():
    d = Diagram(1300, 520)

    def node(cx, y, num, name, w=150, fill=FILL):
        d.rect(cx - w / 2, y, w, 52, fill=fill, radius=8)
        d.text(cx, y + 15, num, 11, bold=True, color=MUTED)
        d.text(cx, y + 34, name, 11.5)
        return (cx, y)

    root = node(650, 20, "0", "PartnerLink system", w=200, fill=FILL_DARK)
    lvl1 = ["Register and sign in", "Maintain profiles", "Compute and rank", "Search directories",
            "Manage projects", "Manage membership", "Review approvals", "Prepare reach out"]
    xs = [90 + i * 160 for i in range(8)]
    for i, (x, name) in enumerate(zip(xs, lvl1)):
        node(x, 150, f"{i + 1}.0", name)
        d.line([(650, 72), (650, 110), (x, 110), (x, 150)], 1.2)
    lvl2 = {2: ["3.1 Load profile sets", "3.2 Compute factors", "3.3 Combine score", "3.4 Store pair score",
                "3.5 Select top 12"],
            4: ["5.1 Validate fields", "5.2 Check owner, approval", "5.3 Store / close / delete"],
            5: ["6.1 Check eligibility", "6.2 Add / remove member", "6.3 Return team"]}
    for idx, items in lvl2.items():
        x = xs[idx]
        for j, t in enumerate(items):
            y = 260 + j * 48
            d.rect(x - 70, y, 140, 38, fill=WHITE, radius=6, width=1.2)
            d.text(x, y + 19, t, 10.5)
            d.line([(x - 78, y + 19), (x - 70, y + 19)], 1.1)
        d.line([(x - 78, 202), (x - 78, 260 + (len(items) - 1) * 48 + 19)], 1.1)
    d.text(20, 500, "Level 2 is drawn for the three processes with the most internal logic (3.0, 5.0 and 6.0); the "
                    "other Level 1 processes are single API operations.", 10.5, color=MUTED, align="left")
    return d.save(f"{OUT}/fig_dfd_decomposition.png")


# ------------------------------------------------------------------ communication diagrams
def obj(d, cx, cy, name, w=None, fill=FILL):
    w = w or d.text_size(name, 12.5, bold=True)[0] + 30
    d.rect(cx - w / 2, cy - 22, w, 44, fill=fill, radius=3)
    d.text(cx, cy, name, 12.5, bold=True, underline=True)


def comm_post_project():
    d = Diagram(1300, 600)
    A = (110, 300)
    d.actor(110, 240, "Faculty member")
    UI, API, DEPS, PRJ, DB = (400, 300), (720, 300), (720, 110), (1060, 300), (720, 500)
    obj(d, *UI, ":ProjectsPage")
    obj(d, *API, ":ProjectsRouter")
    obj(d, *DEPS, ":deps (load_professor)")
    obj(d, *PRJ, ":Project")
    obj(d, *DB, ":Database")
    d.comm_link((150, 300), (UI[0] - 80, 300), ["1: submit Post a project"], side=-1)
    d.comm_link((UI[0] + 80, 300), (API[0] - 85, 300), ["1.1: POST /api/projects", "1.4: 201 ProjectOut"], side=-1)
    d.comm_link((API[0], 278), (DEPS[0], 132), ["1.1.1: load_professor(user)", "1.1.2: approval = APPROVED?"],
                side=1)
    d.comm_link((API[0] + 85, 300), (PRJ[0] - 50, 300), ["1.1.3: create(title, summary, size)",
                                                          "1.1.4: set domains and skills"], side=-1)
    d.comm_link((API[0], 322), (DB[0], 478), ["1.1.5: INSERT projects, project_domains", "1.1.6: commit"], side=1)
    d.note(980, 420, 290, 70, "If 1.1.2 fails the router answers 403\nand steps 1.1.3 to 1.1.6 do not run.")
    return d.save(f"{OUT}/fig_comm_post_project.png")


def comm_update_profile():
    d = Diagram(1300, 600)
    d.actor(110, 240, "Student")
    UI, API, STU, ENG, DB = (400, 300), (720, 300), (720, 110), (1060, 300), (720, 500)
    obj(d, *UI, ":ProfilePage")
    obj(d, *API, ":ProfilesRouter")
    obj(d, *STU, ":Student")
    obj(d, *ENG, ":MatchingEngine")
    obj(d, *DB, ":Database")
    d.comm_link((150, 300), (UI[0] - 70, 300), ["1: Save profile"], side=-1)
    d.comm_link((UI[0] + 70, 300), (API[0] - 85, 300), ["1.1: PUT /api/profiles/student/me",
                                                         "1.3: 200 StudentProfileOut"], side=-1)
    d.comm_link((API[0], 278), (STU[0], 132), ["1.1.1: validate domain ids", "1.1.2: update fields, links, photo"],
                side=1)
    d.comm_link((API[0] + 85, 300), (ENG[0] - 85, 300), ["1.1.4: recompute_for_student(id)"], side=-1)
    d.comm_link((API[0], 322), (DB[0], 478), ["1.1.3: commit profile"], side=1)
    d.comm_link((ENG[0], 322), (DB[0] + 60, 480), ["1.1.4.1 *[each other student]:", "upsert matches row",
                                                    "1.1.4.2: commit"], side=-1)
    return d.save(f"{OUT}/fig_comm_update_profile.png")


# ------------------------------------------------------------------ extra sequence diagrams
def seq_recommendations():
    d = Diagram(1300, 820)
    X = {"s": 90, "ui": 320, "api": 590, "eng": 850, "db": 1130}
    B = 800
    d.lifeline(X["s"], 20, B, "Student", kind="actor")
    for k, n, st in (("ui", "Dashboard", "React"), ("api", "/api/matches", "FastAPI"),
                     ("eng", "Matching engine", "module"), ("db", "Database", "PostgreSQL")):
        d.lifeline(X[k], 40, B, n, stereo=st, w=170)
    d.activation(X["ui"], 150, 770)
    d.activation(X["api"], 195, 420)
    d.activation(X["eng"], 260, 380)
    d.activation(X["db"], 290, 330)
    d.activation(X["db"], 350, 375)
    d.msg(X["s"], X["ui"] - 6, 160, "open Dashboard", num=1)
    d.msg(X["ui"] + 6, X["api"] - 6, 205, "GET /api/matches/recommendations?limit=12", num=2)
    d.msg(X["api"], X["api"], 222, "require role = student", num=3)
    d.msg(X["api"] + 6, X["eng"] - 6, 270, "recommendations_for(student, 12)", num=4)
    d.msg(X["eng"] + 6, X["db"] - 6, 300, "SELECT matches ORDER BY score DESC LIMIT 12", num=5)
    d.msg(X["db"] - 6, X["eng"] + 6, 328, "12 pair rows", reply=True)
    d.msg(X["eng"] + 6, X["db"] - 6, 360, "SELECT peer students + domains", num=6)
    d.msg(X["eng"] - 6, X["api"] + 6, 400, "[(peer, score)]", reply=True)
    d.msg(X["api"] - 6, X["ui"] + 6, 440, "200 MatchRecommendation[]", reply=True)
    d.fragment(160, 470, 1100, 300, "loop", [(None, "[for each peer, in score order]")])
    d.msg(X["ui"], X["ui"], 520, "render PersonCard: photo, name, % match,", num=7)
    d.text(X["ui"] + 54, 556, "skills, domains, CGPA, Reach out", 11.5, align="left")
    d.msg(X["ui"] - 6, X["s"], 620, "ranked match cards", reply=True)
    d.note(560, 650, 520, 90, "Scores are read from the matches cache and never calculated\non this request. They are "
                               "refreshed when a profile is saved (REQ-PRF-06),\nat start-up, and on an administrator's "
                               "request (REQ-MAT-08).")
    return d.save(f"{OUT}/fig_seq_recommendations.png")


def seq_delete_account():
    d = Diagram(1300, 860)
    X = {"u": 90, "ui": 330, "api": 620, "sec": 880, "db": 1140}
    B = 840
    d.lifeline(X["u"], 20, B, "Student or faculty", kind="actor")
    for k, n, st in (("ui", "Profile page", "React"), ("api", "/api/auth/me", "FastAPI"), ("sec", "Security", "module"),
                     ("db", "Database", "PostgreSQL")):
        d.lifeline(X[k], 40, B, n, stereo=st, w=170)
    d.activation(X["ui"], 150, 810)
    d.activation(X["api"], 290, 690)
    d.msg(X["u"], X["ui"] - 6, 160, "open Delete account, read warning", num=1)
    d.msg(X["u"], X["ui"] - 6, 205, "type password, confirm", num=2)
    d.msg(X["ui"] + 6, X["api"] - 6, 300, "DELETE /api/auth/me {password}  (Bearer JWT)", num=3)
    d.msg(X["api"] + 6, X["sec"] - 6, 345, "decode token, load user", num=4)
    d.msg(X["sec"] - 6, X["api"] + 6, 372, "user", reply=True)
    d.fragment(160, 395, 1100, 330, "alt", [(None, "[role = admin]"), (455, "[password does not match]"),
                                           (535, "[else]")])
    d.msg(X["api"] - 6, X["ui"] + 6, 440, "403 Admin accounts can't be deleted", reply=True)
    d.msg(X["api"] + 6, X["sec"] - 6, 490, "verify_password", num=5)
    d.msg(X["api"] - 6, X["ui"] + 6, 520, "403 Incorrect password", reply=True)
    d.msg(X["api"] + 6, X["db"] - 6, 580, "DELETE FROM users WHERE id = ?", num=6)
    d.activation(X["db"], 585, 665)
    d.label(X["db"] - 190, 625, "7: foreign keys cascade: profile, links,\nmemberships, matches, approval, projects",
            11, italic=True)
    d.msg(X["db"] - 6, X["api"] + 6, 665, "ok", reply=True)
    d.msg(X["api"] - 6, X["ui"] + 6, 700, "204 No Content", reply=True)
    d.msg(X["ui"], X["ui"], 745, "clear token, load home page", num=8)
    d.msg(X["ui"] - 6, X["u"], 800, "home page, signed out", reply=True)
    return d.save(f"{OUT}/fig_seq_delete.png")


def seq_approval():
    d = Diagram(1300, 820)
    X = {"a": 80, "ui": 300, "api": 600, "db": 900, "f": 1190}
    B = 800
    d.lifeline(X["a"], 20, B, "Administrator", kind="actor")
    d.lifeline(X["f"], 20, B, "Faculty member", kind="actor")
    for k, n, st in (("ui", "Approvals page", "React"), ("api", "/api/admin, /api/projects", "FastAPI"),
                     ("db", "Database", "PostgreSQL")):
        d.lifeline(X[k], 40, B, n, stereo=st, w=200 if k == "api" else 170)
    d.activation(X["ui"], 150, 600)
    d.activation(X["api"], 195, 300)
    d.activation(X["api"], 395, 560)
    d.activation(X["api"], 650, 760)
    d.activation(X["db"], 230, 265)
    d.activation(X["db"], 470, 505)
    d.activation(X["db"], 685, 720)
    d.msg(X["a"], X["ui"] - 6, 160, "open Approvals", num=1)
    d.msg(X["ui"] + 6, X["api"] - 6, 205, "GET /api/admin/approvals?status=PENDING", num=2)
    d.msg(X["api"] + 6, X["db"] - 6, 240, "SELECT approvals JOIN professors", num=3)
    d.msg(X["db"] - 6, X["api"] + 6, 265, "pending requests", reply=True)
    d.msg(X["api"] - 6, X["ui"] + 6, 295, "200 ApprovalOut[]", reply=True)
    d.msg(X["ui"] - 6, X["a"], 330, "queue with photo, department, domains", reply=True)
    d.msg(X["a"], X["ui"] - 6, 370, "Approve (optional note)", num=4)
    d.msg(X["ui"] + 6, X["api"] - 6, 405, "POST /api/admin/approvals/{id}/approve {note}", num=5)
    d.msg(X["api"], X["api"], 425, "require role = admin", num=6)
    d.msg(X["api"] + 6, X["db"] - 6, 480, "UPDATE approval: APPROVED, admin, time", num=7)
    d.msg(X["db"] - 6, X["api"] + 6, 505, "ok", reply=True)
    d.msg(X["api"] - 6, X["ui"] + 6, 550, "200 ApprovalOut", reply=True)
    d.msg(X["ui"] - 6, X["a"], 590, "row marked Approved", reply=True)
    d.label(650, 625, "later: the faculty member is now listed and may post projects", 11, italic=True, color=MUTED)
    d.msg(X["f"], X["api"] + 6, 660, "POST /api/projects {title, summary, team_size, domain_ids}", num=8)
    d.msg(X["api"] + 6, X["db"] - 6, 695, "check approval = APPROVED; INSERT projects", num=9)
    d.msg(X["db"] - 6, X["api"] + 6, 720, "ok", reply=True)
    d.msg(X["api"] + 6, X["f"], 755, "201 ProjectOut (OPEN, visible to students)", reply=True)
    return d.save(f"{OUT}/fig_seq_approval.png")


if __name__ == "__main__":
    for fn in (conceptual, dfd_level1, dfd_level2_matching, dfd_level2_projects, decomposition, comm_post_project,
               comm_update_profile, seq_recommendations, seq_delete_account, seq_approval):
        print(fn())
