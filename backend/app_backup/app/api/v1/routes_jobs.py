# app/app/api/v1/routes_jobs.py
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.db.models import JobRun, RunType, RunStatus

from app.app.api.v1.schemas import (
    EnqueueCommandReq,
    EnqueueResp,
    RunDetail,
    CommandResult,      # Komut sonucu için eski şema (docs’ta örnek olsun diye kalabilir)
    EnqueueCrawlReq,    # <- CRAWL POST body şeması
    CrawlResult,        # <- Bilgi amaçlı (result’ı genel döndüreceğiz)
)

from app.tasks.command import run_system_command   # Celery task (command)
from app.tasks.crawl import run_crawl             # Celery task (crawl)

router = APIRouter(prefix="/api/v1", tags=["jobs"])

# ---------- DB session dependency ----------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------- KOMUT JOB ----------
@router.post("/jobs/command", response_model=EnqueueResp)
def enqueue_command(req: EnqueueCommandReq, db: Session = Depends(get_db)):
    # 1) run kaydı oluştur
    run = JobRun(
        type=RunType.command,
        status=RunStatus.queued,
        input_json=req.model_dump()
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    # 2) kuyruğa bırak
    run_system_command.delay(run.id)

    # 3) run_id dön
    return EnqueueResp(run_id=run.id, status="queued")

# ---------- CRAWL JOB ----------
@router.post("/jobs/crawl", response_model=EnqueueResp)
def enqueue_crawl(req: EnqueueCrawlReq, db: Session = Depends(get_db)):
    run = JobRun(
        type=RunType.crawl,
        status=RunStatus.queued,
        input_json=req.model_dump()
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    run_crawl.delay(run.id)

    return EnqueueResp(run_id=run.id, status="queued")

# ---------- RUN DETAYI ----------
@router.get("/runs/{run_id}", response_model=RunDetail)
def get_run(run_id: str, db: Session = Depends(get_db)):
    run = db.get(JobRun, run_id)
    if not run:
        raise HTTPException(404, "run not found")
    return RunDetail(
        id=run.id,
        type=run.type.value,
        status=run.status.value,
        input_json=run.input_json,
        error_message=run.error_message,
        queued_at=run.queued_at.isoformat(),
        started_at=run.started_at.isoformat() if run.started_at else None,
        finished_at=run.finished_at.isoformat() if run.finished_at else None,
    )

# ---------- SONUÇ (GENELLEŞTİRİLMİŞ) ----------
@router.get("/runs/{run_id}/result")
def get_result(run_id: str, db: Session = Depends(get_db)):
    run = db.get(JobRun, run_id)
    if not run:
        raise HTTPException(404, "run not found")
    if run.result_json is None:
        raise HTTPException(404, "result not ready yet")
    # Command için: {"stdout","stderr","exit_code"}
    # Crawl için:   {"target_url","total_urls","tool","exit_code"}
    return run.result_json

