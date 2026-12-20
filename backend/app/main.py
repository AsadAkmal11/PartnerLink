import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, SessionLocal, engine, ensure_columns
from app.matching import recompute_all_matches
from app.routers import admin, auth, domains, health, matches, professors, profiles, projects, students
from app.seed import seed_database

logger = logging.getLogger("partnerlink")
settings = get_settings()


async def _match_refresh_loop(stop_event: asyncio.Event) -> None:
    """Periodically refresh cached MATCH scores."""
    while not stop_event.is_set():
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=300)
            break
        except asyncio.TimeoutError:
            db = SessionLocal()
            try:
                count = recompute_all_matches(db)
                logger.info("Periodic match refresh updated %s pairs", count)
            except Exception:  # noqa: BLE001
                logger.exception("Periodic match refresh failed")
            finally:
                db.close()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    print(f"PartnerLink API using database: {engine.url.drivername}", flush=True)
    if settings.hosted and settings.jwt_secret == "partnerlink-dev-secret-change-me":
        raise RuntimeError("Set the JWT_SECRET environment variable before running on a hosted deployment")
    Base.metadata.create_all(bind=engine)
    ensure_columns()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

    if settings.hosted:
        # Serverless: no long-running loop. Scores are recomputed whenever a profile changes.
        yield
        return
    stop_event = asyncio.Event()
    task = asyncio.create_task(_match_refresh_loop(stop_event))
    yield
    stop_event.set()
    await task


app = FastAPI(
    title="PartnerLink API",
    description="GIKI FYP partner matching platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    # In development, accept the Vite dev/preview server on any local port or host alias.
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?" if settings.node_env == "development" else None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(domains.router, prefix="/api")
app.include_router(profiles.router, prefix="/api")
app.include_router(students.router, prefix="/api")
app.include_router(professors.router, prefix="/api")
app.include_router(matches.router, prefix="/api")
app.include_router(projects.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
