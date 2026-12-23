from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, load_professor, load_student
from app.matching import recompute_for_student
from app.models import (
    ApprovalStatus,
    Domain,
    Professor,
    ProfessorApproval,
    ProfessorDomain,
    Student,
    User,
    UserRole,
)
from app.schemas import (
    ChangePasswordRequest,
    DeleteAccountRequest,
    LoginRequest,
    MeResponse,
    MessageOut,
    ProfessorRegisterRequest,
    StudentRegisterRequest,
    TokenResponse,
)
from app.security import create_access_token, hash_password, is_giki_email, verify_password
from app.serializers import professor_profile_out, student_profile_out, user_out

router = APIRouter(prefix="/auth", tags=["auth"])


def _add_user(db: Session, user: User) -> None:
    """Insert the user; two sign-ups racing for one email give the loser a 409, not a crash."""
    db.add(user)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered") from exc


@router.post("/register/student", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_student(payload: StudentRegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if not is_giki_email(email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student registration requires a @giki.edu.pk email",
        )
    if db.execute(select(User).where(User.email == email)).scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
        email=email,
        name=payload.name.strip(),
        password_hash=hash_password(payload.password),
        role=UserRole.student,
        avatar=payload.avatar or None,
    )
    _add_user(db, user)
    student = Student(user_id=user.id, cgpa=payload.cgpa, program=payload.program)
    db.add(student)
    db.commit()
    token = create_access_token(user.id, user.role.value)
    recompute_for_student(db, student.id)  # so the first dashboard visit already has matches
    return TokenResponse(access_token=token)


@router.post("/register/professor", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_professor(payload: ProfessorRegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if not is_giki_email(email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Professor registration requires a @giki.edu.pk email",
        )
    if db.execute(select(User).where(User.email == email)).scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    if payload.domain_ids:
        found = db.execute(select(Domain).where(Domain.id.in_(payload.domain_ids))).scalars().all()
        if len(found) != len(set(payload.domain_ids)):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid domain ids")

    user = User(
        email=email,
        name=payload.name.strip(),
        password_hash=hash_password(payload.password),
        role=UserRole.professor,
        avatar=payload.avatar or None,
    )
    _add_user(db, user)
    professor = Professor(
        user_id=user.id,
        department=payload.department.strip(),
    )
    db.add(professor)
    db.flush()
    for domain_id in set(payload.domain_ids):
        db.add(ProfessorDomain(professor_id=professor.id, domain_id=domain_id))
    db.add(ProfessorApproval(professor_id=professor.id, status=ApprovalStatus.PENDING))
    db.commit()
    token = create_access_token(user.id, user.role.value)
    return TokenResponse(access_token=token)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower()
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    token = create_access_token(user.id, user.role.value)
    return TokenResponse(access_token=token)


@router.get("/me", response_model=MeResponse)
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    student = load_student(db, user.id) if user.role == UserRole.student else None
    professor = load_professor(db, user.id) if user.role == UserRole.professor else None
    return MeResponse(
        user=user_out(user),
        student=student_profile_out(student) if student else None,
        professor=professor_profile_out(professor) if professor else None,
    )


@router.put("/me/password", response_model=MessageOut)
def change_my_password(
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Current password is incorrect")
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    return MessageOut(message="Password changed")


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_account(
    payload: DeleteAccountRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Permanently delete the signed-in account.

    The database cascades the rest: the student or faculty profile, skills and domains,
    project memberships, match scores, and any projects a professor posted.
    """
    if user.role == UserRole.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin accounts can't be deleted from the app",
        )
    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Incorrect password")
    user_id = user.id
    db.expunge_all()
    db.execute(delete(User).where(User.id == user_id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/ping-auth", response_model=MessageOut)
def ping_auth(_user: User = Depends(get_current_user)):
    return MessageOut(message="authenticated")
