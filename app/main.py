import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.llm_client import llm_service
from app.models import (
    FinishInterviewRequest,
    FinishInterviewResponse,
    SessionData,
    StartInterviewRequest,
    StartInterviewResponse,
)
from app.session_store import session_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("interview_server")

app = FastAPI(
    title="Interview Simulator API",
    version="1.1.0",
    description="REST API backend for the Interview Simulator Android application.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    client_host = request.client.host if request.client else "unknown"
    try:
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        logger.info(
            "%s %s -> %d (%.1f ms) from %s",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
            client_host,
        )
        return response
    except Exception:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        logger.exception(
            "Unhandled error on %s %s (%.1f ms) from %s",
            request.method,
            request.url.path,
            elapsed_ms,
            client_host,
        )
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    logger.warning("Invalid request to %s: %s", request.url.path, exc.errors())
    return JSONResponse(
        status_code=400,
        content={
            "detail": "Invalid request payload",
            "errors": jsonable_encoder(exc.errors()),
        },
    )


@app.get("/")
async def root():
    return {
        "status": "ok",
        "service": "Interview Simulator API",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "llmConfigured": settings.has_llm_key,
        "model": settings.llm_model,
    }


@app.post("/api/start-interview", response_model=StartInterviewResponse)
async def start_interview(payload: StartInterviewRequest) -> StartInterviewResponse:
    session_id = str(uuid.uuid4())
    logger.info(
        "Starting interview session=%s language=%s level=%s uiLanguage=%s",
        session_id,
        payload.language,
        payload.level,
        payload.uiLanguage,
    )

    recent_questions = session_store.get_recent_questions(
        language=payload.language,
        level=payload.level,
        ui_language=payload.uiLanguage,
    )

    questions = await llm_service.generate_questions(
        language=payload.language,
        level=payload.level,
        ui_language=payload.uiLanguage,
        avoid_questions=recent_questions,
    )

    session_store.save(
        SessionData(
            session_id=session_id,
            language=payload.language,
            level=payload.level,
            questions=questions,
            ui_language=payload.uiLanguage,
        )
    )

    return StartInterviewResponse(sessionId=session_id, questions=questions)


@app.post("/api/finish-interview", response_model=FinishInterviewResponse)
async def finish_interview(payload: FinishInterviewRequest) -> FinishInterviewResponse:
    session = session_store.get(payload.sessionId)
    language = session.language if session else "Software Engineering"
    level = session.level if session else "Junior"
    ui_language = payload.uiLanguage or (session.ui_language if session else "ru")

    logger.info(
        "Finishing interview session=%s found_in_memory=%s uiLanguage=%s answers_count=%d",
        payload.sessionId,
        session is not None,
        ui_language,
        len(payload.answers),
    )

    return await llm_service.evaluate_interview(
        language=language,
        level=level,
        answers=payload.answers,
        ui_language=ui_language,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host=settings.host, port=settings.port, reload=True)
