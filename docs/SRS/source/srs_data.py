"""Requirement, design-element and source data for the PartnerLink SRS (v2.1).

Every functional and nonfunctional requirement names the design elements (DE-...) that implement it, which is
what the bidirectional traceability matrix in Appendix D is generated from.
"""

# ------------------------------------------------------------------ elicitation sources (Appendix E)
SOURCES = [
    ("SRC-01", "Feasibility Report [1]", "Document", "Oct. 2026",
     "Problem statement, current partner-finding practice, data model and the 2-second retrieval target."),
    ("SRC-02", "Project Scope Document [2]", "Document", "Oct. 2026",
     "Baseline features F1 to F10, objectives O1 to O6, exclusions, deliverables and acceptance criteria."),
    ("SRC-03", "Tentative project description [3]", "Document", "Oct. 2026",
     "Original idea: GIKI-only matching of FYP partners and supervisors."),
    ("SRC-04", "Existing-solution study: CATME Team-Maker [6]", "Comparative study", "Oct. 2026",
     "Showed the gap: no student-driven search, faculty directory or project listing."),
    ("SRC-05", "GIKI FYP Library [4]", "Site visit", "Oct. 2026",
     "Reference-data idea, deferred to Appendix C because cataloguing was not permitted in time."),
    ("SRC-06", "Prototype iteration reviews by the team", "Review of running software", "Nov. to Dec. 2026",
     "Projects, membership, Reach out, profile photos, account deletion, landing page and phone layout "
     "(Versions 1.4 to 2.1, repository history [5])."),
    ("SRC-07", "GIKI institutional conventions", "Domain knowledge", "Oct. 2026",
     "The @giki.edu.pk address format and the department-owned FYP registration process."),
    ("SRC-08", "Hosting platform documentation (Vercel, Neon) [9]", "Document", "Nov. 2026",
     "Serverless constraints: stateless API, environment secrets, no persistent disk."),
]

# ------------------------------------------------------------------ design elements (Appendix D.2)
DESIGN = [
    # id, name, kind, implementation
    ("DE-UI-01", "Landing page", "UI page", "frontend/src/pages/LandingPage.jsx, landing/PartnerLinkLanding.tsx"),
    ("DE-UI-02", "Sign-in page", "UI page", "frontend/src/pages/LoginPage.jsx"),
    ("DE-UI-03", "Register page", "UI page", "frontend/src/pages/RegisterPage.jsx"),
    ("DE-UI-04", "Dashboard page", "UI page", "frontend/src/pages/DashboardPage.jsx"),
    ("DE-UI-05", "Discovery page", "UI page", "frontend/src/pages/DiscoveryPage.jsx"),
    ("DE-UI-06", "Projects page and project card", "UI page", "frontend/src/pages/ProjectsPage.jsx, components/ProjectCard.jsx"),
    ("DE-UI-07", "Profile page", "UI page", "frontend/src/pages/ProfilePage.jsx"),
    ("DE-UI-08", "Approvals page", "UI page", "frontend/src/pages/AdminApprovalsPage.jsx"),
    ("DE-UI-09", "App shell, navigation and route guards", "UI module", "frontend/src/components/layout.jsx, App.jsx"),
    ("DE-UI-10", "Authentication context", "UI module", "frontend/src/context/AuthContext.jsx"),
    ("DE-UI-11", "API client", "UI module", "frontend/src/services/api.js"),
    ("DE-UI-12", "UI kit (PersonCard, Avatar, AvatarPicker, ReachOut)", "UI module", "frontend/src/components/ui.jsx"),
    ("DE-UI-13", "Stylesheet and responsive rules", "UI module", "frontend/src/styles/index.css"),
    ("DE-API-01", "Auth router", "API router", "backend/app/routers/auth.py"),
    ("DE-API-02", "Profiles router", "API router", "backend/app/routers/profiles.py"),
    ("DE-API-03", "Students router", "API router", "backend/app/routers/students.py"),
    ("DE-API-04", "Professors router", "API router", "backend/app/routers/professors.py"),
    ("DE-API-05", "Projects router", "API router", "backend/app/routers/projects.py"),
    ("DE-API-06", "Matches router", "API router", "backend/app/routers/matches.py"),
    ("DE-API-07", "Admin approvals router", "API router", "backend/app/routers/admin.py"),
    ("DE-API-08", "Domains router", "API router", "backend/app/routers/domains.py"),
    ("DE-API-09", "Health router", "API router", "backend/app/routers/health.py"),
    ("DE-SVC-01", "Security module (bcrypt, JWT)", "Service", "backend/app/security.py"),
    ("DE-SVC-02", "Dependencies and role guards", "Service", "backend/app/deps.py"),
    ("DE-SVC-03", "Matching engine", "Service", "backend/app/matching.py"),
    ("DE-SVC-04", "Request schemas and validation", "Service", "backend/app/schemas.py"),
    ("DE-SVC-05", "Response serializers", "Service", "backend/app/serializers.py"),
    ("DE-SVC-06", "Configuration settings", "Service", "backend/app/config.py"),
    ("DE-SVC-07", "Startup, migration, seed and CORS", "Service", "backend/app/main.py, database.py, seed.py"),
    ("DE-SVC-08", "ORM models and session", "Service", "backend/app/models.py, database.py"),
    ("DE-DB-01", "users table", "Database table", "users"),
    ("DE-DB-02", "students table", "Database table", "students"),
    ("DE-DB-03", "professors table", "Database table", "professors"),
    ("DE-DB-04", "domains table", "Database table", "domains"),
    ("DE-DB-05", "student_domains table", "Database table", "student_domains"),
    ("DE-DB-06", "professor_domains table", "Database table", "professor_domains"),
    ("DE-DB-07", "professor_approvals table", "Database table", "professor_approvals"),
    ("DE-DB-08", "projects table", "Database table", "projects"),
    ("DE-DB-09", "project_domains table", "Database table", "project_domains"),
    ("DE-DB-10", "project_members table", "Database table", "project_members"),
    ("DE-DB-11", "matches table", "Database table", "matches"),
    ("DE-INF-01", "Vercel build and routing configuration", "Infrastructure", "vercel.json, .vercelignore"),
    ("DE-INF-02", "Serverless API entrypoint", "Infrastructure", "api/index.py, requirements.txt, .python-version"),
    ("DE-INF-03", "Neon PostgreSQL database", "Infrastructure", "DATABASE_URL (Vercel environment)"),
    ("DE-EXT-01", "Gmail compose interface", "External interface", "https://mail.google.com/mail/?view=cm"),
]

# ------------------------------------------------------------------ features and functional requirements
# Each feature: code, prefix, title, priority, description, stimulus/response pairs, example, requirements.
# Each requirement: (text, design elements, sources, verification method)
FEATURES = [
    dict(
        code="F1", prefix="AUTH", title="Registration, Sign-in and Roles", priority="High (Must)",
        desc="Registration is open only to GIKI email addresses and requires a profile photo. A visitor registers "
             "either as a student or as a professor; administrator accounts are created by the system operator. "
             "Registered users sign in with their email address and password and receive a signed session token "
             "that the browser sends with every request. The sequence and activity diagrams for this feature are "
             "Figures B.4 and B.13.",
        stim=[
            ("A visitor submits the registration form with a photo, a GIKI email address and a password.",
             "The system checks the domain, that the address is not already registered, the password length and "
             "the photo, creates the account and signs the user in."),
            ("A visitor registers with a non-GIKI address or an address that is already registered.",
             "The system rejects the registration and says why."),
            ("A registered user signs in with the correct email address and password.",
             "The system issues a token and opens the dashboard."),
            ("A user signs in with a wrong email address or password.",
             "The system rejects the sign-in with a message that does not reveal which of the two was wrong."),
            ("A signed-in user chooses Log out.", "The system discards the token on that device and shows the home page."),
            ("A request reaches a protected endpoint without a valid token, or from a role that is not allowed.",
             "The system refuses it (401 Not authenticated or 403 Insufficient permissions)."),
        ],
        example="Sara registers with sara.khan@giki.edu.pk, a photo and the password “vision24”. The account "
                "is created and she lands on her dashboard. A friend who tries friend@gmail.com is told that student "
                "registration requires a @giki.edu.pk email.",
        reqs=[
            ("The system shall allow a visitor to register either as a student or as a professor, chosen with a role "
             "selector on the registration form.", ["DE-UI-03", "DE-API-01"], ["SRC-02"], "T"),
            ("The system shall accept registration only from email addresses in the configured GIKI domain "
             "(`giki.edu.pk` by default) and shall reject any other address with a message naming the required "
             "domain.", ["DE-API-01", "DE-SVC-01", "DE-SVC-06"], ["SRC-02", "SRC-07"], "T"),
            ("The system shall reject a registration whose email address is already registered (409 Email already "
             "registered).", ["DE-API-01", "DE-DB-01"], ["SRC-02"], "T"),
            ("The system shall store email addresses in lower case and compare them without regard to case.",
             ["DE-API-01", "DE-DB-01"], ["SRC-02"], "T"),
            ("The system shall require a password of at least 8 characters when an account is registered.", ["DE-UI-03", "DE-SVC-04"],
             ["SRC-02"], "T"),
            ("The system shall store passwords only as salted bcrypt hashes and shall never return a password or "
             "hash in any response.", ["DE-SVC-01", "DE-SVC-05", "DE-DB-01"], ["SRC-02"], "T, I"),
            ("The system shall require a full name of 2 to 120 characters for every registration; a student may "
             "also give a program and a CGPA between 0.00 and 4.00.", ["DE-SVC-04", "DE-API-01", "DE-DB-02"],
             ["SRC-02"], "T"),
            ("The system shall require a professor to give a department of 2 to 160 characters, shall let the "
             "professor select research domains, and shall reject unknown domain identifiers (400 Invalid domain "
             "ids).", ["DE-API-01", "DE-DB-03", "DE-DB-06"], ["SRC-02"], "T"),
            ("The system shall create an approval request in the Pending state for every new professor account.",
             ["DE-API-01", "DE-DB-07"], ["SRC-02"], "T"),
            ("After a successful registration the system shall sign the new user in and open the dashboard.",
             ["DE-API-01", "DE-UI-10", "DE-UI-04"], ["SRC-06"], "D"),
            ("The system shall let a registered user sign in with email address and password and shall then issue "
             "a token signed with the server secret (HS256) and valid for 7 days.",
             ["DE-UI-02", "DE-API-01", "DE-SVC-01", "DE-SVC-06"], ["SRC-02"], "T"),
            ("The system shall reject a failed sign-in with the same message (401 Invalid email or password) "
             "whichever of the two was wrong.", ["DE-API-01"], ["SRC-02"], "T"),
            ("The client shall keep the token on the device and send it as an `Authorization: Bearer` header with "
             "every API request.", ["DE-UI-10", "DE-UI-11"], ["SRC-02"], "I"),
            ("The system shall let a signed-in user sign out, which removes the token from the device and shows "
             "the home page.", ["DE-UI-09", "DE-UI-10"], ["SRC-02"], "D"),
            ("On start, the client shall load the current account and role profile (`GET /api/auth/me`), and shall "
             "clear the session when the token is rejected (401 or 403).", ["DE-API-01", "DE-UI-10"], ["SRC-06"],
             "T"),
            ("The system shall provide three roles, student, professor and administrator, fixed at registration; no "
             "function shall let a user change their own role.", ["DE-DB-01", "DE-API-01", "DE-API-02"],
             ["SRC-02"], "I"),
            ("The system shall not offer administrator registration; an administrator account shall be created at "
             "start-up only from the administrator email and password configured by the system operator "
             "(REQ-DEP-06).", ["DE-SVC-07", "DE-SVC-06"], ["SRC-02", "SRC-08"], "I"),
            ("The system shall require a valid token on every endpoint except health, registration and sign-in "
             "(401 Not authenticated) and shall refuse functions that the caller’s role does not permit (403 "
             "Insufficient permissions).", ["DE-SVC-02"], ["SRC-02"], "T"),
            ("The client shall send signed-out visitors who open a workspace page to the sign-in page, and shall "
             "send non-administrators who open the Approvals page to their dashboard.", ["DE-UI-09"], ["SRC-02"],
             "D"),
            ("The client shall send a signed-in user who opens the registration page to their dashboard.",
             ["DE-UI-03"], ["SRC-06"], "D"),
        ],
    ),
    dict(
        code="F2", prefix="PRF", title="Student Profiles", priority="High (Must)",
        desc="Students keep a profile of their name, program, CGPA, one-line bio, primary research domain, skills and "
             "desired research domains. Skills and domains are chosen from lists maintained by the system. Saving a "
             "profile re-ranks that student’s matches, as the communication diagram in Figure B.10 shows.",
        stim=[
            ("A student edits their profile and saves it.",
             "The system validates and saves the profile and recalculates the student’s match scores."),
            ("A student selects an unknown or invalid domain, or a CGPA outside 0 to 4.",
             "The system rejects the change and shows the reason next to the form."),
            ("A signed-in user opens a student’s card in the directory or in the matches.",
             "The system shows the name, photo, program, bio, skills, desired domains and CGPA."),
        ],
        example="Bilal adds Linux to his skills and saves. His card shows the new skill at once, and his score with "
                "Omar, who also lists Linux, rises the next time either of them opens the dashboard.",
        reqs=[
            ("The system shall let a student edit their name, program, CGPA, bio and primary research domain.",
             ["DE-UI-07", "DE-API-02", "DE-DB-02"], ["SRC-02"], "T"),
            ("The system shall let a student select skills only from the system skill list and desired domains only "
             "from the system research-domain list, and shall reject identifiers that are not on those lists.",
             ["DE-API-02", "DE-DB-04", "DE-API-08"], ["SRC-02"], "T"),
            ("The system shall store a student’s skills and desired domains as separate typed links (SKILL and "
             "DESIRED_DOMAIN), at most one link per student, domain and type.", ["DE-DB-05", "DE-SVC-08"],
             ["SRC-01"], "I"),
            ("The system shall reject a CGPA outside the range 0.00 to 4.00 and a name outside 2 to 120 characters.",
             ["DE-SVC-04"], ["SRC-02"], "T"),
            ("When a student saves their profile, the system shall recalculate the match score between that student "
             "and every other student (Section 4.5).", ["DE-API-02", "DE-SVC-03", "DE-DB-11"], ["SRC-01"], "T"),
            ("The system shall clear the primary research domain when the student chooses None.", ["DE-API-02"],
             ["SRC-06"], "T"),
            ("The Profile page shall load the student’s current values and show the skill list and the "
             "research-domain list as selectable chips.", ["DE-UI-07", "DE-API-08"], ["SRC-06"], "D"),
            ("After saving, the Profile page shall confirm “Profile saved. Matches are being re-ranked.”, "
             "or show the reason when saving fails.", ["DE-UI-07"], ["SRC-06"], "D"),
            ("The system shall show a student’s name, photo, program, bio, CGPA, skills and desired domains on "
             "their card to every signed-in user.", ["DE-UI-12", "DE-API-03", "DE-SVC-05"], ["SRC-02"], "T"),
            ("The system shall return the same profile to the student on the Profile page as other users see on "
             "the card, so that a student can check what is shown about them.", ["DE-API-02", "DE-SVC-05"],
             ["SRC-06"], "I"),
        ],
    ),
    dict(
        code="F3", prefix="FAC", title="Faculty Profiles", priority="High (Must)",
        desc="Faculty members keep a profile of their name, department, bio and research domains. A new faculty "
             "account is pending until an administrator approves it. Pending and rejected faculty can still browse "
             "the student directory, but they are not listed to students and cannot post projects. Figure B.11 "
             "shows the lifecycle of a faculty account.",
        stim=[
            ("A professor registers.", "The system creates the account and an approval request with status Pending."),
            ("A faculty member opens their dashboard.",
             "The system shows whether the account is pending, approved or rejected, and any note from the "
             "administrator."),
            ("A faculty member edits their profile.", "The system saves the changes; the approval status is "
                                                      "unchanged."),
        ],
        example="Faculty Member C registers and sees “pending” on the dashboard. The Projects page explains "
                "that projects can be posted once an administrator approves the account, while Discovery already lets "
                "them browse students.",
        reqs=[
            ("The system shall let a faculty member edit their name, department, bio and research domains, chosen "
             "from the system research-domain list.", ["DE-UI-07", "DE-API-02", "DE-DB-03", "DE-DB-06"],
             ["SRC-02"], "T"),
            ("The system shall replace a faculty member’s research domains as a set each time the profile is "
             "saved.", ["DE-API-02", "DE-DB-06"], ["SRC-06"], "T"),
            ("The system shall show a faculty member their approval status and any note recorded by the "
             "administrator on the dashboard.", ["DE-UI-04", "DE-API-01"], ["SRC-02"], "D"),
            ("The system shall not change the approval status when a faculty member edits their profile.",
             ["DE-API-02", "DE-DB-07"], ["SRC-06"], "T"),
            ("The system shall not list a pending or rejected faculty member in the faculty directory.",
             ["DE-API-04"], ["SRC-02"], "T"),
            ("The system shall refuse a project from a faculty member whose account is not approved (403 You can "
             "post projects once an admin approves your faculty account).", ["DE-API-05"], ["SRC-02"], "T"),
            ("The system shall let every faculty member, whatever their approval status, browse the student "
             "directory.", ["DE-API-03", "DE-SVC-02"], ["SRC-06"], "T"),
            ("The faculty dashboard shall list the faculty member’s projects and link to the Projects and "
             "Discovery pages.", ["DE-UI-04"], ["SRC-06"], "D"),
        ],
    ),
    dict(
        code="F4", prefix="APR", title="Faculty Approval Workflow", priority="High (Must)",
        desc="Administrators review faculty registrations in an approval queue and approve or reject each one, with "
             "an optional note. Each decision records the administrator and the time, and an administrator can "
             "revisit a decision. Figure B.5 shows the sequence and Figure B.11 the resulting states.",
        stim=[
            ("An administrator opens Approvals and selects a status filter.",
             "The system lists the matching requests with photo, name, email, department and research domains."),
            ("An administrator approves a request, optionally with a note.",
             "The system marks it Approved, records the administrator, time and note, lists the faculty member in "
             "the directory and lets them post projects."),
            ("An administrator rejects a request, optionally with a note.",
             "The system marks it Rejected, records the administrator, time and note, removes the faculty member "
             "from the directory and hides their projects from students."),
            ("A user who is not an administrator calls an approval endpoint.", "The system refuses with 403."),
        ],
        example="The administrator opens the Pending filter, sees Faculty Member D with research domains NLP and "
                "Machine Learning, and approves with the note “Verified with the department”. Faculty "
                "Member D appears in the faculty directory straight away.",
        reqs=[
            ("The system shall provide administrators with an approval queue filtered by status: pending (the "
             "default), approved, rejected or all.", ["DE-UI-08", "DE-API-07"], ["SRC-02"], "T"),
            ("The queue shall show, for each request, the professor’s photo, name, email, department, research "
             "domains, status and request time, newest first.", ["DE-UI-08", "DE-API-07", "DE-SVC-05"],
             ["SRC-02"], "D"),
            ("The system shall let an administrator approve or reject a request and record an optional note with "
             "the decision.", ["DE-UI-08", "DE-API-07"], ["SRC-02"], "T"),
            ("The system shall record, for the latest decision on each request, the deciding administrator, the "
             "decision time, the new "
             "status and the note.", ["DE-API-07", "DE-DB-07"], ["SRC-02"], "T"),
            ("The system shall let an administrator change an earlier decision, from approved to rejected or from "
             "rejected to approved.", ["DE-API-07"], ["SRC-06"], "T"),
            ("The system shall allow only administrators to view the queue and to approve or reject requests.",
             ["DE-SVC-02", "DE-API-07"], ["SRC-02"], "T"),
            ("The system shall answer a decision on an unknown request with 404 Approval request not found.",
             ["DE-API-07"], ["SRC-06"], "T"),
            ("The system shall apply a decision immediately: approved faculty are listed to students and may post "
             "projects; rejected faculty are unlisted and their projects are hidden from students.",
             ["DE-API-04", "DE-API-05"], ["SRC-02"], "T"),
            ("The workspace navigation shall show the Approvals tab only to administrators.", ["DE-UI-09"],
             ["SRC-02"], "D"),
        ],
    ),
    dict(
        code="F5", prefix="MAT", title="Ranked Peer Recommendations", priority="High (Must)",
        desc="Each student receives a list of other students ranked by a compatibility score between 0 and 1. The "
             "score combines skill overlap, desired-domain overlap, skill and interest complementarity, CGPA "
             "closeness and primary-domain alignment. Scores are calculated in advance and cached so that the "
             "dashboard loads quickly (Figures B.7 and B.17). Appendix B.2 works through one example by hand.",
        stim=[
            ("A student opens the dashboard.",
             "The system returns the 12 highest-scoring peers from the cache and shows each with a percentage "
             "match."),
            ("A student saves their profile.", "The system recalculates every pair that includes that student."),
            ("An administrator requests a full recalculation.", "The system recalculates every pair of students."),
        ],
        example="Aria (Python, PyTorch, OpenCV; Computer Vision, Robotics) and Bilal (Python, PyTorch, Linux; "
                "Computer Vision, Machine Learning) score 0.4379, shown to both as a 44% match.",
        reqs=[
            ("The system shall calculate, for every unordered pair of students a and b, the score "
             "S = 0.35·J(skills) + 0.25·J(domains) + 0.15·X + 0.15·C + 0.10·D.",
             ["DE-SVC-03"], ["SRC-01", "SRC-02"], "T, A"),
            ("The system shall calculate J(skills) and J(domains) as the Jaccard similarity |A ∩ B| / "
             "|A ∪ B| of the two skill sets and of the two desired-domain sets, and shall treat two empty sets "
             "as similarity 0.", ["DE-SVC-03"], ["SRC-01"], "T, A"),
            ("The system shall calculate the complementarity X as the mean of J(skills of a, desired domains of b) "
             "and J(skills of b, desired domains of a).", ["DE-SVC-03"], ["SRC-06"], "T, A"),
            ("The system shall calculate CGPA closeness as C = 1 − |CGPA(a) − CGPA(b)| / 4, and shall use "
             "C = 0.5 when either CGPA is missing.", ["DE-SVC-03"], ["SRC-01"], "T, A"),
            ("The system shall set primary-domain alignment D to 1 when both students have the same primary "
             "domain, and otherwise to J(domains).", ["DE-SVC-03"], ["SRC-01"], "T, A"),
            ("The system shall limit the score to the range 0 to 1 and round it to four decimal places.",
             ["DE-SVC-03"], ["SRC-01"], "T"),
            ("The system shall cache the scores in `matches`, holding exactly one row per unordered pair (the two "
             "identifiers stored in sorted order) with the score and the time it was calculated.",
             ["DE-DB-11", "DE-SVC-03"], ["SRC-01"], "T, I"),
            ("The system shall recalculate scores when a student saves their profile (REQ-PRF-05), for all pairs at "
             "start-up, and when an administrator calls `POST /api/matches/recompute`; when running locally it "
             "shall also refresh all pairs every five minutes.", ["DE-SVC-03", "DE-SVC-07", "DE-API-06"],
             ["SRC-01"], "T"),
            ("A full recalculation shall delete cached rows for pairs that no longer exist, such as pairs that "
             "include a deleted student.", ["DE-SVC-03", "DE-DB-11"], ["SRC-06"], "T"),
            ("The recommendations endpoint shall serve students only and return at most the requested number of "
             "peers (default 12, allowed 1 to 50).", ["DE-API-06", "DE-SVC-02"], ["SRC-02"], "T"),
            ("The dashboard shall show a student their 12 highest-scoring peers in descending order of score, each "
             "with the score as a percentage, photo, name, program, bio, up to three skills, up to two desired "
             "domains, CGPA and a Reach out link.", ["DE-UI-04", "DE-UI-12"], ["SRC-02"], "D"),
            ("The dashboard shall show a score ruler: the top peers as bars whose length is their percentage "
             "match.", ["DE-UI-04"], ["SRC-06"], "D"),
            ("The dashboard shall show four statistics: the number of matches, the best fit as a percentage, the "
             "number of the student’s skills and the student’s CGPA.", ["DE-UI-04"], ["SRC-06"], "D"),
            ("The system shall never recommend a student to themselves.", ["DE-SVC-03"], ["SRC-02"], "T"),
            ("The system shall present recommendations as candidates for voluntary contact and shall not form or "
             "assign groups.", ["DE-UI-04"], ["SRC-02"], "I"),
        ],
    ),
    dict(
        code="F6", prefix="DIR", title="Searchable Directories", priority="High (Must)",
        desc="The Discovery page has a student directory and an approved-faculty directory. Both can be searched "
             "and filtered, and both offer Reach out on every card. Faculty cards also show the supervisor’s "
             "open projects.",
        stim=[
            ("A signed-in user opens Discovery.", "The system lists all students, sorted by name."),
            ("The user types a search term or a skill or domain filter.",
             "The system updates the list to the records that match all the filters entered."),
            ("The user switches to the faculty directory.",
             "The system lists approved faculty only, each with up to three open projects."),
        ],
        example="Faculty Member A types “PyTorch” in the skill filter and “vision” in the "
                "research-domain filter; the list narrows to Aria Noor and Bilal Ahmed.",
        reqs=[
            ("The system shall provide a student directory to every signed-in user: students, faculty members of "
             "any approval status and administrators.", ["DE-API-03", "DE-SVC-02"], ["SRC-02", "SRC-06"], "T"),
            ("The student directory shall support a free-text search over name, email and program, matched "
             "without regard to case.", ["DE-API-03", "DE-UI-05"], ["SRC-02"], "T"),
            ("The student directory shall support a skill filter matched against skill names.", ["DE-API-03"],
             ["SRC-02"], "T"),
            ("The student directory shall support a research-domain filter matched against desired domains and "
             "the primary domain.", ["DE-API-03"], ["SRC-02"], "T"),
            ("When several filters are entered, the system shall return only records that match all of them.",
             ["DE-API-03"], ["SRC-02"], "T"),
            ("The system shall sort the student directory alphabetically by name.", ["DE-API-03"], ["SRC-02"], "T"),
            ("The system shall provide a faculty directory that lists approved faculty only, with a free-text "
             "search over name, email and department and a research-domain filter.", ["DE-API-04", "DE-UI-05"],
             ["SRC-02", "SRC-04"], "T"),
            ("Each faculty card shall show up to three of the supervisor’s open projects and a link to the "
             "Projects page filtered to that supervisor.", ["DE-UI-05", "DE-UI-12", "DE-API-04"], ["SRC-06"], "D"),
            ("The Discovery page shall update results as the user types, after a pause of about 200 ms.",
             ["DE-UI-05"], ["SRC-06"], "D"),
            ("The Discovery page shall show the number of results and, when there are none, a message saying so.",
             ["DE-UI-05"], ["SRC-06"], "D"),
            ("Each student card shall show up to four skills, up to two desired domains and the CGPA.",
             ["DE-UI-05", "DE-UI-12"], ["SRC-06"], "D"),
        ],
    ),
    dict(
        code="F7", prefix="PRJ", title="FYP Projects", priority="High (Must)",
        desc="Approved faculty members post the FYP projects they want to supervise, with a title, a summary, a team "
             "size and the research domains and skills involved. They can edit, close, reopen and delete their own "
             "projects. Students see every open project of every approved supervisor. Figure B.9 shows how a "
             "project is posted and Figure B.12 its lifecycle.",
        stim=[
            ("An approved faculty member submits the Post a project form.",
             "The system validates and saves the project as Open and lists it for students."),
            ("A pending or rejected faculty member tries to post a project.",
             "The system refuses and explains that posting is possible once an administrator approves the "
             "account."),
            ("The owner edits, closes, reopens or deletes a project.",
             "The system applies the change; deletion asks for confirmation first."),
            ("A student opens Projects and searches or filters.",
             "The system lists the matching open projects of approved faculty, newest first."),
        ],
        example="Faculty Member A posts “Crop disease detection from drone imagery” with a team size of 3, "
                "the domains Machine Learning and Computer Vision and the skills OpenCV, Python and PyTorch.",
        reqs=[
            ("The system shall let an approved faculty member post a project with a title of 4 to 160 characters, "
             "a summary of 20 to 4,000 characters, a team size from 1 to 6 (default 3), and research domains and "
             "skills chosen from the system lists.", ["DE-UI-06", "DE-API-05", "DE-SVC-04", "DE-DB-08", "DE-DB-09"],
             ["SRC-06"], "T"),
            ("The system shall refuse a project posted by anyone who is not a professor (403 Only faculty can post "
             "projects) or by a professor who is not approved.", ["DE-API-05", "DE-SVC-02"], ["SRC-06"], "T"),
            ("The system shall reject unknown research-domain or skill identifiers (400 Invalid domain or skill "
             "ids).", ["DE-API-05", "DE-DB-04"], ["SRC-06"], "T"),
            ("The system shall let the owner of a project edit any of its fields.", ["DE-UI-06", "DE-API-05"],
             ["SRC-06"], "T"),
            ("The system shall let the owner close a project and reopen a closed project.",
             ["DE-UI-06", "DE-API-05", "DE-DB-08"], ["SRC-06"], "T"),
            ("The system shall let the owner delete a project after confirming the deletion in a dialog.",
             ["DE-UI-06", "DE-API-05"], ["SRC-06"], "T"),
            ("The system shall allow only the owner of a project, or an administrator, to change or delete it (403 "
             "Only the faculty member who posted this project can change it).", ["DE-API-05"], ["SRC-06"], "T"),
            ("The system shall show students only open projects of approved faculty, newest first.",
             ["DE-API-05"], ["SRC-06"], "T"),
            ("The system shall show owners their own closed projects in My projects and shall show administrators "
             "all projects.", ["DE-API-05"], ["SRC-06"], "T"),
            ("The system shall let projects be searched by title, summary, faculty name and department, and "
             "filtered by research domain or skill name.", ["DE-API-05", "DE-UI-06"], ["SRC-06"], "T"),
            ("The Projects page shall give faculty members a choice between My projects (the default) and All "
             "open.", ["DE-UI-06"], ["SRC-06"], "D"),
            ("The system shall answer requests for an unknown project with 404 Project not found.", ["DE-API-05"],
             ["SRC-06"], "T"),
            ("Each project card shall show the title, the supervisor’s photo, name and department, the summary "
             "and the domain and skill tags.", ["DE-UI-06", "DE-UI-12"], ["SRC-06"], "D"),
            ("The Projects page shall accept a search term in its address (`?search=`) so that links from faculty "
             "cards open it already filtered.", ["DE-UI-06"], ["SRC-06"], "D"),
        ],
    ),
    dict(
        code="F8", prefix="MEM", title="Project Membership", priority="High (Must)",
        desc="Students join the projects they are interested in, up to the team size the supervisor set, and can "
             "leave again. Each card shows how many places are taken. The supervisor and the team members can see "
             "who is in the team. Figure B.6 shows the join sequence and Figure B.14 the overall workflow.",
        stim=[
            ("A student clicks Join project on an open project with a free place.",
             "The system adds the student to the team and marks the card Joined."),
            ("A student tries to join a closed project, a project of an unapproved supervisor, a project they "
             "already joined or a full project.", "The system refuses and gives the reason."),
            ("A student clicks Leave.", "The system removes the student from the team and frees the place."),
        ],
        example="Aria joins the crop disease project; its card changes from “1/3 joined” to “2/3 "
                "joined” and shows a Joined stamp, and Faculty Member A sees Aria in the team list.",
        reqs=[
            ("The system shall let a student join an open project of an approved faculty member.",
             ["DE-UI-06", "DE-API-05", "DE-DB-10"], ["SRC-06"], "T"),
            ("The system shall refuse to let a student join a closed project or a project whose supervisor is not "
             "approved (400 This project is not open for new members).", ["DE-API-05"], ["SRC-06"], "T"),
            ("The system shall refuse to let a student join a project twice (409 You have already joined this "
             "project).", ["DE-API-05", "DE-DB-10"], ["SRC-06"], "T"),
            ("The system shall refuse a join when the team already has as many members as its team size (409 This "
             "project's team is already full).", ["DE-API-05"], ["SRC-06"], "T"),
            ("The system shall allow only students to join projects (403 Only students can join projects).",
             ["DE-API-05", "DE-SVC-02"], ["SRC-06"], "T"),
            ("The system shall let a student leave a project they joined, and shall answer a leave request from a "
             "non-member with 404 You are not a member of this project.", ["DE-UI-06", "DE-API-05", "DE-DB-10"],
             ["SRC-06"], "T"),
            ("The system shall store at most one membership per student and project.", ["DE-DB-10"], ["SRC-06"],
             "I"),
            ("Each project card shall show the number of members out of the team size, and a Joined, Full or "
             "Closed mark where it applies.", ["DE-UI-06"], ["SRC-06"], "D"),
            ("The system shall show the team list, with each member’s photo, name and program, to the project "
             "owner and to the members of that team only.", ["DE-UI-06", "DE-UI-12"], ["SRC-06"], "D"),
            ("The Projects page shall let a student filter to the projects they have joined.", ["DE-UI-06"],
             ["SRC-06"], "D"),
            ("After joining or leaving, the Projects page shall confirm the action, for example “You joined "
             "<title>.”", ["DE-UI-06"], ["SRC-06"], "D"),
            ("The Join button shall be disabled and read Team full when the project is full or closed.",
             ["DE-UI-06"], ["SRC-06"], "D"),
        ],
    ),
    dict(
        code="F9", prefix="RCH", title="Reach Out through Gmail", priority="Medium (Should)",
        desc="Every person card and project card has a Reach out button. It opens a Gmail compose window in a new "
             "tab, already addressed to the person and with a subject that fits the context. The user writes and "
             "sends the message in Gmail; PartnerLink itself never sends, stores or reads email.",
        stim=[("A user clicks Reach out on a card.",
               "The browser opens a Gmail compose tab with the recipient and subject filled in.")],
        example="On the crop disease project card, Reach out opens Gmail addressed to Faculty Member A with the "
                "subject “FYP: Crop disease detection from drone imagery”.",
        reqs=[
            ("The system shall show a Reach out link on student cards, faculty cards, recommendation cards, project "
             "cards and in project team lists.", ["DE-UI-12", "DE-UI-04", "DE-UI-05", "DE-UI-06"], ["SRC-06"], "D"),
            ("Reach out shall open `https://mail.google.com/mail/?view=cm&fs=1` with the recipient (`to`) and "
             "subject (`su`) filled in, in a new browser tab.", ["DE-UI-12", "DE-EXT-01"], ["SRC-06"], "T"),
            ("The subject shall fit the context: “FYP: <title>” for a project, “FYP project "
             "opportunity” when faculty contact a student, “FYP group at PartnerLink” between "
             "students and “FYP supervision” when a student contacts faculty.", ["DE-UI-12"], ["SRC-06"],
             "I"),
            ("Reach out links shall open with `noopener` and `noreferrer` so that Gmail cannot reach back into "
             "PartnerLink.", ["DE-UI-12"], ["SRC-06"], "I"),
            ("The system shall not send, store or read any email message.", ["DE-UI-12", "DE-EXT-01"], ["SRC-06"],
             "I"),
        ],
    ),
    dict(
        code="F10", prefix="PHO", title="Profile Photos", priority="Medium (Should)",
        desc="Every student and faculty member adds a profile photo at registration so that others can recognise "
             "them. The browser crops and shrinks the photo before upload, and the server checks it again. Small "
             "round photos appear wherever a person is shown.",
        stim=[
            ("A user chooses an image file in the photo picker.",
             "The browser crops it to a centred square, resizes it to 256 by 256 pixels and shows a round preview."),
            ("A user changes or removes their photo on the Profile page and saves.",
             "The system stores the new photo or clears it; cards show the user’s initials when there is no "
             "photo."),
        ],
        example="An 800 by 600 pixel phone photo becomes a 256 by 256 pixel JPEG of about 6 KB before it is sent.",
        reqs=[
            ("The registration form shall require a profile photo, for students and for professors, and shall say "
             "“Add a profile photo so others can recognise you.” when none is chosen.", ["DE-UI-03"],
             ["SRC-06"], "T"),
            ("The browser shall crop the chosen image to a centred square and resize it to a 256 by 256 pixel JPEG "
             "before upload, and shall reject files that are not images or that are larger than 15 MB.",
             ["DE-UI-12"], ["SRC-06"], "T"),
            ("The server shall accept a profile photo only as PNG, JPEG or WebP data of at most 300 KB and shall "
             "reject anything else with the reason.", ["DE-SVC-04"], ["SRC-06"], "T"),
            ("The system shall let a user change or remove their photo from the Profile page.",
             ["DE-UI-07", "DE-API-02"], ["SRC-06"], "T"),
            ("The system shall show a small round photo next to the person’s name on directory and "
             "recommendation cards, project supervisor lines, team lists, the page header and the approval queue, "
             "and shall show the person’s initials when there is no photo.",
             ["DE-UI-12", "DE-UI-09", "DE-UI-08", "DE-UI-06", "DE-SVC-05"], ["SRC-06"], "D"),
            ("The system shall store the photo with the account and shall add the photo column automatically to "
             "databases created before it existed.", ["DE-DB-01", "DE-SVC-07"], ["SRC-06"], "T"),
            ("The photo picker shall show a round preview of the chosen photo and offer Change photo and Remove.",
             ["DE-UI-12"], ["SRC-06"], "D"),
        ],
    ),
    dict(
        code="F11", prefix="DEL", title="Account Deletion", priority="Medium (Should)",
        desc="Students and faculty members can permanently delete their own account from the Profile page after "
             "confirming their password. Everything that belongs to the account is removed with it (Figure B.8).",
        stim=[
            ("A user opens Delete account, reads the warning, types their password and confirms.",
             "The system deletes the account and its data, signs the user out and shows the home page."),
            ("The user types a wrong password.", "The system refuses with “Incorrect password” and "
                                                 "deletes nothing."),
        ],
        example="A faculty member who deletes their account also removes their two projects; students who had "
                "joined them simply no longer see those projects.",
        reqs=[
            ("The system shall let a student or a faculty member delete their own account permanently.",
             ["DE-UI-07", "DE-API-01"], ["SRC-02", "SRC-06"], "T"),
            ("Before deleting, the Profile page shall explain exactly what will be removed for that role.",
             ["DE-UI-07"], ["SRC-06"], "D"),
            ("The system shall require the account’s current password and refuse the deletion when it is wrong "
             "(403 Incorrect password).", ["DE-API-01", "DE-SVC-01"], ["SRC-06"], "T"),
            ("When an account is deleted, the system shall also delete its profile, skill and domain links, project "
             "memberships and match scores; for a faculty member it shall also delete the approval record and every "
             "project they posted, with those projects’ memberships.",
             ["DE-DB-01", "DE-DB-02", "DE-DB-03", "DE-DB-05", "DE-DB-06", "DE-DB-07", "DE-DB-08", "DE-DB-10",
              "DE-DB-11"], ["SRC-02"], "T"),
            ("After deleting an account, the client shall clear the session on that device and load the home page; "
             "the deleted credentials shall no longer sign in.", ["DE-UI-07", "DE-UI-10"], ["SRC-06"], "T"),
            ("The system shall not allow an administrator account to be deleted through the application (403).",
             ["DE-API-01"], ["SRC-06"], "T"),
            ("The delete button shall stay disabled until a password is typed, and a Cancel button shall close the "
             "confirmation without deleting anything.", ["DE-UI-07"], ["SRC-06"], "D"),
        ],
    ),
    dict(
        code="F12", prefix="LND", title="Landing Page and Responsive Interface", priority="Medium (Should)",
        desc="The public landing page explains PartnerLink. It opens on a frame that says “Scroll to "
             "explore”, with collaborator cursors waiting in the corners; as the visitor scrolls, the cursors "
             "build the page. The whole application adapts to phone screens without changing the desktop layout "
             "(Figures 3.1, 3.2 and 3.9).",
        stim=[
            ("A visitor opens the home page.",
             "The opening frame shows a pulsing “Scroll to explore” label and a down arrow."),
            ("The visitor scrolls down, or back up.",
             "The page builds itself in step with the scroll position, or takes itself apart again."),
            ("A user opens any page on a phone.", "The page fits the screen without horizontal scrolling."),
        ],
        example="On a 390-pixel phone the hero shows one cursor in each corner, the headline stacks above the "
                "buttons and the navigation becomes a compact row under the logo.",
        reqs=[
            ("The system shall provide a public landing page that explains PartnerLink, shows sample matches and the "
             "steps from sign-up to supervisor, and links to registration and sign-in.", ["DE-UI-01"],
             ["SRC-06"], "D"),
            ("The landing page shall open on a frame that shows a pulsing “Scroll to explore” label with "
             "a down arrow and the collaborator cursors in the corners.", ["DE-UI-01"], ["SRC-06"], "D"),
            ("The landing page shall build itself in step with the scroll position and take itself apart again "
             "when the visitor scrolls back up.", ["DE-UI-01"], ["SRC-06"], "D"),
            ("When the user’s system asks for reduced motion, the landing page shall show the finished page "
             "without animation.", ["DE-UI-01", "DE-UI-13"], ["SRC-06"], "D"),
            ("Every page shall be usable without horizontal scrolling on screens 360 pixels wide or wider, and the "
             "layout for screens 720 pixels or wider shall be unchanged by the phone adaptations.",
             ["DE-UI-13", "DE-UI-01"], ["SRC-06"], "D"),
            ("The workspace navigation shall offer Dashboard, Discovery, Projects and Profile (and Approvals for "
             "administrators), with a compact navigation row on small screens.", ["DE-UI-09"], ["SRC-06"], "D"),
            ("The workspace header shall show the user’s photo or initials, name and role, and a Log out "
             "button.", ["DE-UI-09", "DE-UI-12"], ["SRC-06"], "D"),
            ("Each workspace page shall open with a numbered label, a heading and a short explanation of its "
             "purpose.", ["DE-UI-04", "DE-UI-05", "DE-UI-06", "DE-UI-07", "DE-UI-08"], ["SRC-06"], "D"),
            ("The client shall show a not-found page for unknown public addresses and shall send unknown workspace "
             "addresses to the dashboard.", ["DE-UI-09"], ["SRC-06"], "D"),
        ],
    ),
    dict(
        code="F13", prefix="DEP", title="Hosted Deployment", priority="Medium (Should)",
        desc="PartnerLink runs on Vercel with a PostgreSQL database hosted by Neon, as the deployment diagram in "
             "Figure B.23 shows. The same code runs locally with a SQLite file. The API prepares its own database "
             "on start-up. This feature replaces the Docker packaging of Version 1.2.",
        stim=[
            ("A team member runs the production deployment command.",
             "Vercel builds the front end, packages the API function and serves the new version at the production "
             "URL."),
            ("The API starts with an empty or older database.",
             "It creates missing tables and columns and loads the skill and research-domain lists."),
        ],
        example="`vercel deploy --prod` publishes a new version to https://partnerlink-blush.vercel.app in about a "
                "minute; the first request afterwards starts a fresh function instance.",
        reqs=[
            ("The system shall be deployable to Vercel with the front end served as static files, every `/api/*` "
             "request routed to the Python API function, and every other path answered with the single-page "
             "application.", ["DE-INF-01", "DE-INF-02"], ["SRC-08"], "D"),
            ("The system shall keep production data in PostgreSQL and shall run locally on a SQLite file without a "
             "database server.", ["DE-INF-03", "DE-SVC-06", "DE-SVC-08"], ["SRC-08"], "T"),
            ("The system shall convert `postgres://` and `postgresql://` addresses to the psycopg 3 driver and "
             "shall not keep pooled database connections between serverless requests.",
             ["DE-SVC-06", "DE-SVC-08"], ["SRC-08"], "T"),
            ("On start-up, the API shall create missing tables and columns and load the skill and research-domain "
             "lists and demonstration records without duplicating data that already exists.", ["DE-SVC-07"],
             ["SRC-06"], "T"),
            ("On a hosted deployment, the API shall refuse to start while the token-signing secret is still the "
             "development default.", ["DE-SVC-07", "DE-SVC-06"], ["SRC-08"], "T"),
            ("On a hosted deployment, the API shall create the administrator account only when an administrator "
             "password has been configured.", ["DE-SVC-07"], ["SRC-08"], "T"),
            ("The system shall read the database address, the token-signing secret and the administrator password "
             "only from environment variables and shall never store them in the repository.",
             ["DE-SVC-06", "DE-INF-01"], ["SRC-08"], "I"),
            ("The API shall provide an unauthenticated health endpoint (`GET /api/health`) that reports its status "
             "and the current time.", ["DE-API-09"], ["SRC-08"], "T"),
            ("On a hosted deployment the API shall not run the background refresh loop; locally it shall refresh "
             "all match scores every five minutes.", ["DE-SVC-07"], ["SRC-08"], "I"),
            ("The API shall accept cross-origin requests only from the configured origins, and from any local "
             "address only in development.", ["DE-SVC-07"], ["SRC-08"], "I"),
        ],
    ),
]

# ------------------------------------------------------------------ nonfunctional requirements (Section 5)
NFRS = {
    "5.1": ("Performance Requirements", [
        ("NFR-PRF-01", "Retrieving a student’s 12 recommendations shall take no more than 2 seconds with 500 "
                       "student profiles in the database, because scores are read from the cache rather than "
                       "calculated on request. (500 students form 500 × 499 / 2 = 124,750 pairs.)",
         ["DE-SVC-03", "DE-DB-11", "DE-API-06"], ["SRC-01"], "T"),
        ("NFR-PRF-02", "Directory and project listings shall return within 2 seconds with 500 student profiles and "
                       "100 projects.", ["DE-API-03", "DE-API-05"], ["SRC-01"], "T"),
        ("NFR-PRF-03", "Saving a student profile, including the recalculation of that student’s pairs, shall "
                       "complete within 3 seconds with 500 student profiles.", ["DE-API-02", "DE-SVC-03"],
         ["SRC-01"], "T"),
        ("NFR-PRF-04", "Profile photos shall be at most 300 KB on the server; after the browser’s resizing "
                       "they are about 6 to 30 KB, which keeps directory responses small.",
         ["DE-UI-12", "DE-SVC-04"], ["SRC-06"], "T"),
        ("NFR-PRF-05", "Directory searches shall send at most one request per pause in typing (about 200 ms).",
         ["DE-UI-05"], ["SRC-06"], "I"),
    ]),
    "5.2": ("Safety Requirements", [
        ("NFR-SAF-01", "Scores shall be presented as an aid to voluntary choices only, never as a measure of "
                       "academic ability or a guarantee of project success.", ["DE-UI-04"], ["SRC-02"], "I"),
        ("NFR-SAF-02", "The score factors shall be documented (Section 4.5 and Appendix B.2) so that users and "
                       "evaluators can check them.", ["DE-SVC-03"], ["SRC-02"], "I"),
        ("NFR-SAF-03", "Destructive actions (deleting a project, deleting an account) shall ask for confirmation "
                       "and say what will be removed.", ["DE-UI-06", "DE-UI-07"], ["SRC-06"], "D"),
    ]),
    "5.3": ("Security Requirements", [
        ("NFR-SEC-01", "All production traffic shall use HTTPS, provided by Vercel.", ["DE-INF-01"], ["SRC-08"], "D"),
        ("NFR-SEC-02", "Passwords shall be stored only as salted bcrypt hashes.", ["DE-SVC-01"], ["SRC-02"], "I"),
        ("NFR-SEC-03", "Session tokens shall be signed with a server secret and expire after 7 days; a hosted "
                       "deployment shall refuse to run with the development secret.", ["DE-SVC-01", "DE-SVC-07"],
         ["SRC-08"], "T"),
        ("NFR-SEC-04", "Access shall follow least privilege by role, enforced on the server for every protected "
                       "endpoint.", ["DE-SVC-02"], ["SRC-02"], "T"),
        ("NFR-SEC-05", "All input shall be validated on the server (field lengths, CGPA range, domain identifiers, "
                       "photo type and size); the browser’s checks are a convenience only.", ["DE-SVC-04"],
         ["SRC-02"], "T"),
        ("NFR-SEC-06", "Database access shall go through the ORM with bound parameters, never through SQL text "
                       "built from user input.", ["DE-SVC-08"], ["SRC-02"], "I"),
        ("NFR-SEC-07", "Cross-origin requests shall be limited to the configured origins.", ["DE-SVC-07"],
         ["SRC-08"], "I"),
        ("NFR-SEC-08", "Secrets shall be held only in environment variables.", ["DE-SVC-06", "DE-INF-01"],
         ["SRC-08"], "I"),
        ("NFR-SEC-09", "External links (Reach out) shall open with `noopener` and `noreferrer`.", ["DE-UI-12"],
         ["SRC-06"], "I"),
    ]),
    "5.4": ("Software Quality Attributes", [
        ("NFR-COR-01", "Correctness: match scores shall equal the hand calculation of Appendix B.2 to four decimal "
                       "places.", ["DE-SVC-03"], ["SRC-01"], "A"),
        ("NFR-USE-01", "Usability: every action shall give visible feedback (saved, joined, refused with a "
                       "reason).", ["DE-UI-04", "DE-UI-06", "DE-UI-07", "DE-UI-08"], ["SRC-06"], "D"),
        ("NFR-USE-02", "Usability: validation messages shall name the field or rule that failed.",
         ["DE-UI-03", "DE-UI-07", "DE-SVC-04"], ["SRC-06"], "D"),
        ("NFR-USE-03", "Usability: every page shall use the same visual language: display headings, pill-shaped "
                       "buttons, overprinted card headers and small round photos.", ["DE-UI-13", "DE-UI-12"],
         ["SRC-06"], "I"),
        ("NFR-ACC-01", "Accessibility: every form field shall have a visible label.", ["DE-UI-12"], ["SRC-06"], "I"),
        ("NFR-ACC-02", "Accessibility: images that carry no information shall be hidden from screen readers.",
         ["DE-UI-12", "DE-UI-01"], ["SRC-06"], "I"),
        ("NFR-ACC-03", "Accessibility: motion shall respect the reduced-motion preference.",
         ["DE-UI-01", "DE-UI-13"], ["SRC-06"], "D"),
        ("NFR-ACC-04", "Accessibility: keyboard focus shall be visible on buttons and on the photo picker.",
         ["DE-UI-13"], ["SRC-06"], "D"),
        ("NFR-POR-01", "Portability: the application shall work in current Chrome, Edge, Firefox and Safari on "
                       "desktop and mobile.", ["DE-UI-13"], ["SRC-06"], "D"),
        ("NFR-POR-02", "Portability: the same code shall run on Vercel and on a developer laptop.",
         ["DE-SVC-06", "DE-INF-02"], ["SRC-08"], "D"),
        ("NFR-MNT-01", "Maintainability: the API shall be split into routers by feature, with shared models, "
                       "serializers and security modules (Figure B.22).",
         ["DE-API-01", "DE-API-02", "DE-API-03", "DE-API-04", "DE-API-05", "DE-API-06", "DE-API-07", "DE-API-08"],
         ["SRC-06"], "I"),
        ("NFR-MNT-02", "Maintainability: new database columns shall be added automatically at start-up, without "
                       "manual migration.", ["DE-SVC-07"], ["SRC-06"], "T"),
        ("NFR-REL-01", "Reliability: the API shall keep no state between requests; all state shall live in the "
                       "database.", ["DE-INF-02", "DE-SVC-07"], ["SRC-08"], "I"),
        ("NFR-INT-01", "Data integrity: `matches` shall hold at most one row per pair of students.",
         ["DE-DB-11"], ["SRC-01"], "I"),
        ("NFR-INT-02", "Data integrity: `project_members` shall hold at most one row per student and project, and "
                       "a project shall never have more members than its team size.", ["DE-DB-10", "DE-API-05"],
         ["SRC-06"], "T"),
        ("NFR-INT-03", "Data integrity: every foreign key shall cascade on delete, so that deleting a record "
                       "removes its dependent rows.", ["DE-SVC-08", "DE-DB-02", "DE-DB-10"], ["SRC-01"], "I"),
    ]),
}

BUSINESS_RULES = [
    "Only holders of a GIKI email address may register.",
    "A user chooses between student and professor at registration and cannot change role later. Administrator "
    "accounts are created by the system operator.",
    "A professor is pending until an administrator approves them. Only approved faculty are listed to students and "
    "only approved faculty may post projects.",
    "Every faculty member may browse the student directory.",
    "Only administrators approve or reject faculty, and the latest decision on each request records the administrator, time and note.",
    "Only the owner of a project, or an administrator, may change or delete it.",
    "A student may join an open project of an approved supervisor while the team has a free place, and may leave at "
    "any time. A project never has more members than its team size.",
    "A user may edit and delete only their own profile and account.",
    "PartnerLink recommends candidates for voluntary selection. It does not form or assign groups.",
    "Official FYP group registration and supervisor allocation remain with the department.",
]
