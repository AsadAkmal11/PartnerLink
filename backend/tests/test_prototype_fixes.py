"""Regression tests for team rules, profile editing, sign-up matches and passwords."""

from concurrent.futures import ThreadPoolExecutor

import pytest

from test_partnerlink import api, login, new_student, post_project  # noqa: F401 (api is a fixture)


def my_id(api, headers):
    return api.get("/api/auth/me", headers=headers).json()["student"]["id"]


def test_simultaneous_joins_never_overfill(api):
    students = [new_student(api)[1] for _ in range(5)]
    with ThreadPoolExecutor(5) as pool:
        for _ in range(5):
            _, pid = post_project(api, team_size=1)
            codes = list(pool.map(lambda h: api.post(f"/api/projects/{pid}/join", headers=h).status_code, students))
            assert sorted(codes) == [200, 409, 409, 409, 409]


def test_team_cannot_shrink_below_members(api):
    prof, pid = post_project(api, team_size=3)
    for _ in range(2):
        assert api.post(f"/api/projects/{pid}/join", headers=new_student(api)[1]).status_code == 200
    assert api.patch(f"/api/projects/{pid}", headers=prof, json={"team_size": 1}).status_code == 409
    assert api.patch(f"/api/projects/{pid}", headers=prof, json={"team_size": 2}).json()["team_size"] == 2


def test_members_still_see_closed_project(api):
    prof, pid = post_project(api, team_size=2)
    member, outsider = new_student(api)[1], new_student(api)[1]
    api.post(f"/api/projects/{pid}/join", headers=member)
    api.patch(f"/api/projects/{pid}", headers=prof, json={"status": "CLOSED"})
    seen = lambda h, q: pid in [p["id"] for p in api.get(f"/api/projects{q}", headers=h).json()]
    assert seen(member, "?joined=true")
    assert not seen(member, "")
    assert not seen(outsider, "?joined=true")
    assert not seen(prof, "?joined=true")


def test_only_owner_can_remove_a_member(api):
    prof, pid = post_project(api, team_size=2)
    student = new_student(api)[1]
    api.post(f"/api/projects/{pid}/join", headers=student)
    url = f"/api/projects/{pid}/members/{my_id(api, student)}"
    assert api.delete(url, headers=login(api, "faculty.b@giki.edu.pk", "prof123")).status_code == 403
    assert api.delete(url, headers=new_student(api)[1]).status_code == 403
    assert api.delete(url, headers=prof).json()["members"] == []
    assert api.delete(url, headers=prof).status_code == 404


def test_new_student_has_matches_straight_away(api):
    assert api.get("/api/matches/recommendations", headers=new_student(api)[1]).json()


def test_null_clears_optional_fields_and_omitting_keeps_them(api):
    _, h = new_student(api, cgpa=3.5, program="CS")
    domain = api.get("/api/domains?kind=research").json()[0]["id"]
    put = lambda body: api.put("/api/profiles/student/me", headers=h, json=body).json()
    put({"bio": "Hello", "primary_domain_id": domain})
    kept = put({"name": "New Name"})
    assert (kept["cgpa"], kept["program"], kept["bio"], kept["primary_domain"]["id"]) == (3.5, "CS", "Hello", domain)
    gone = put({"cgpa": None, "program": None, "bio": None, "primary_domain_id": None})
    assert [gone[k] for k in ("cgpa", "program", "bio", "primary_domain")] == [None] * 4


@pytest.mark.parametrize("name", ["     ", " a "])
def test_blank_names_rejected(api, name):
    _, h = new_student(api)
    assert api.put("/api/profiles/student/me", headers=h, json={"name": name}).status_code == 422


def test_approval_note_is_private(api):
    admin = login(api, "admin@giki.edu.pk", "admin123")
    row = next(a for a in api.get("/api/admin/approvals", headers=admin).json() if a["professor_email"] == "faculty.b@giki.edu.pk")
    api.post(f"/api/admin/approvals/{row['id']}/approve", headers=admin, json={"note": "PRIVATE-NOTE"})
    assert "PRIVATE-NOTE" not in api.get("/api/professors", headers=new_student(api)[1]).text
    prof = login(api, "faculty.b@giki.edu.pk", "prof123")
    assert api.get("/api/auth/me", headers=prof).json()["professor"]["approval_note"] == "PRIVATE-NOTE"


def test_change_password(api):
    email, h = new_student(api)
    change = lambda old, new: api.put("/api/auth/me/password", headers=h, json={"current_password": old, "new_password": new}).status_code
    assert change("wrong-one", "newpassword") == 403
    assert change("password8", "short") == 422
    assert change("password8", "newpassword") == 200
    assert api.post("/api/auth/login", json={"email": email, "password": "password8"}).status_code == 401
    login(api, email, "newpassword")
