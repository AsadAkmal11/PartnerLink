"""
PartnerLink acceptance + boundary tests (runs on a throw-away SQLite database).

HOW TO RUN (from the repo, on the branch that holds backend/app):
    cd backend
    pip install -r requirements.txt pytest httpx
    # put this file in backend/tests/
    python -m pytest tests -v
"""
import os, sys, tempfile, uuid
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///" + (Path(tempfile.mkdtemp()) / "test.db").as_posix()
sys.path.insert(0, os.environ.get("PARTNERLINK_BACKEND", str(Path(__file__).resolve().parent.parent)))

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="session")
def api():
    with TestClient(app) as client:      # start-up creates tables and seeds demo data
        yield client


def login(api, email, password):
    r = api.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def new_student(api, **extra):
    email = f"u{uuid.uuid4().hex[:10]}@giki.edu.pk"
    body = {"name": "Test Student", "email": email, "password": "password8", **extra}
    r = api.post("/api/auth/register/student", json=body)
    assert r.status_code == 201, r.text
    return email, {"Authorization": "Bearer " + r.json()["access_token"]}


def post_project(api, team_size=1):
    prof = login(api, "faculty.a@giki.edu.pk", "prof123")
    r = api.post("/api/projects", headers=prof, json={
        "title": "QA test project", "summary": "A project used only by the tests.", "team_size": team_size})
    assert r.status_code == 201, r.text
    return prof, r.json()["id"]


# ---------- The eight test cases on the slide ----------
def test_TC01_non_giki_email_rejected(api):
    r = api.post("/api/auth/register/student", json={"name": "Friend", "email": "friend@gmail.com", "password": "password8"})
    assert r.status_code == 400 and "@giki.edu.pk" in r.json()["detail"]

def test_TC02_password_of_7_rejected(api):
    r = api.post("/api/auth/register/student", json={"name": "Short", "email": "short@giki.edu.pk", "password": "1234567"})
    assert r.status_code == 422 and "password" in r.json()["detail"][0]["loc"]

def test_TC03_wrong_password(api):
    r = api.post("/api/auth/login", json={"email": "aria.noor@giki.edu.pk", "password": "wrongpass"})
    assert r.status_code == 401 and r.json()["detail"] == "Invalid email or password"

def test_TC04_pending_professor_cannot_post(api):
    prof = login(api, "faculty.c@giki.edu.pk", "prof123")
    r = api.post("/api/projects", headers=prof, json={"title": "Should fail", "summary": "This must not be stored at all."})
    assert r.status_code == 403
    admin = login(api, "admin@giki.edu.pk", "admin123")
    assert "Should fail" not in api.get("/api/projects?include_closed=true", headers=admin).text

def test_TC05_student_cannot_open_approvals(api):
    r = api.get("/api/admin/approvals", headers=login(api, "aria.noor@giki.edu.pk", "student123"))
    assert r.status_code == 403 and r.json()["detail"] == "Insufficient permissions"

def test_TC06_full_team_refused(api):
    _, pid = post_project(api, team_size=1)
    assert api.post(f"/api/projects/{pid}/join", headers=new_student(api)[1]).status_code == 200
    r = api.post(f"/api/projects/{pid}/join", headers=new_student(api)[1])
    assert r.status_code == 409 and "already full" in r.json()["detail"]

def test_TC07_worked_example_score(api):
    r = api.get("/api/matches/recommendations", headers=login(api, "aria.noor@giki.edu.pk", "student123"))
    scores = {m["student"]["name"]: m["similarity_score"] for m in r.json()}
    assert scores["Bilal Ahmed"] == 0.4379

def test_TC08_delete_needs_right_password(api):
    email, h = new_student(api)
    r = api.request("DELETE", "/api/auth/me", headers=h, json={"password": "not-my-password"})
    assert r.status_code == 403 and r.json()["detail"] == "Incorrect password"
    login(api, email, "password8")       # account still exists


# ---------- Boundary value analysis ----------
@pytest.mark.parametrize("length,expected", [(7, 422), (8, 201), (9, 201)])
def test_BVA_password_length(api, length, expected):
    r = api.post("/api/auth/register/student", json={"name": "Edge", "email": f"p{uuid.uuid4().hex[:8]}@giki.edu.pk", "password": "x" * length})
    assert r.status_code == expected

@pytest.mark.parametrize("cgpa,expected", [(-0.01, 422), (0, 201), (4.0, 201), (4.01, 422)])
def test_BVA_cgpa(api, cgpa, expected):
    r = api.post("/api/auth/register/student", json={"name": "Edge", "email": f"c{uuid.uuid4().hex[:8]}@giki.edu.pk", "password": "password8", "cgpa": cgpa})
    assert r.status_code == expected

@pytest.mark.parametrize("size,expected", [(0, 422), (1, 201), (6, 201), (7, 422)])
def test_BVA_team_size(api, size, expected):
    prof = login(api, "faculty.a@giki.edu.pk", "prof123")
    r = api.post("/api/projects", headers=prof, json={"title": "Edge size", "summary": "Boundary test of team size.", "team_size": size})
    assert r.status_code == expected


# ---------- State transition: PENDING -> APPROVED -> REJECTED ----------
def test_STATE_faculty_approval(api):
    admin = login(api, "admin@giki.edu.pk", "admin123")
    student = login(api, "aria.noor@giki.edu.pk", "student123")
    row = next(a for a in api.get("/api/admin/approvals", headers=admin).json() if a["professor_email"] == "faculty.d@giki.edu.pk")
    listed = lambda: "faculty.d@giki.edu.pk" in api.get("/api/professors", headers=student).text
    assert row["status"] == "PENDING" and not listed()
    assert api.post(f"/api/admin/approvals/{row['id']}/approve", headers=admin, json={"note": "ok"}).json()["status"] == "APPROVED"
    assert listed()
    assert api.post(f"/api/admin/approvals/{row['id']}/reject", headers=admin).json()["status"] == "REJECTED"
    assert not listed()


# ---------- Other rules ----------
def test_no_token_is_401(api):
    assert api.get("/api/students").status_code == 401

def test_duplicate_join_refused(api):
    _, pid = post_project(api, team_size=3)
    _, s = new_student(api)
    assert api.post(f"/api/projects/{pid}/join", headers=s).status_code == 200
    assert api.post(f"/api/projects/{pid}/join", headers=s).status_code == 409

def test_closed_project_refused(api):
    prof, pid = post_project(api, team_size=3)
    api.patch(f"/api/projects/{pid}", headers=prof, json={"status": "CLOSED"})
    assert api.post(f"/api/projects/{pid}/join", headers=new_student(api)[1]).status_code == 400
