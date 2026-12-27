from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.db.models import JobRun, RunType, RunStatus

from app.app.api.v1.schemas import (
    EnqueueCommandReq,
    EnqueueResp,
    RunDetail,
    CommandResult,      
    EnqueueCrawlReq,    
    CrawlResult,        
)

from app.tasks.command import run_system_command   
from app.tasks.crawl import run_crawl             

router = APIRouter(prefix="/api/v1", tags=["jobs"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/jobs/command", response_model=EnqueueResp)
def enqueue_command(req: EnqueueCommandReq, db: Session = Depends(get_db)):
    
    run = JobRun(
        type=RunType.command,
        status=RunStatus.queued,
        input_json=req.model_dump()
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    
    run_system_command.delay(run.id)

    
    return EnqueueResp(run_id=run.id, status="queued")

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

@router.get("/runs/{run_id}/result")
def get_result(run_id: str, db: Session = Depends(get_db)):
    run = db.get(JobRun, run_id)
    if not run:
        raise HTTPException(404, "run not found")
    if run.result_json is None:
        raise HTTPException(404, "result not ready yet")
    
    
    return run.result_json

