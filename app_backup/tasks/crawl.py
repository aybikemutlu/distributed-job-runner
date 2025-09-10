import subprocess, shlex, time
from datetime import datetime
from sqlalchemy.orm import Session
from app.tasks.celery_app import celery_app
from app.db.session import SessionLocal
from app.db.models import JobRun, RunStatus, RunType

KATANA_BIN = "/usr/local/bin/katana"

@celery_app.task(name="tasks.run_crawl")
def run_crawl(run_id: str):
    db: Session = SessionLocal()
    try:
        run = db.get(JobRun, run_id)
        if not run or run.type != RunType.crawl:
            return

        run.status = RunStatus.running
        run.started_at = datetime.utcnow()
        db.commit()

        url = run.input_json.get("start_url")
        timeout_sec = int(run.input_json.get("timeout_sec", 60))
        max_depth = run.input_json.get("max_depth")  # opsiyonel

        if not url:
            raise ValueError("start_url is required")

        # Katana komutu
        cmd = [KATANA_BIN, "-u", url, "-silent"]
        # derinlik verildiyse eklemeyi dene (verilmezse defaults)
        if max_depth is not None:
            cmd += ["-d", str(int(max_depth))]

        # Çalıştır
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout_sec,
        )

        # Çıktı satırlarını say (boş olmayan)
        lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
        total = len(lines)

        run.result_json = {
            "target_url": url,
            "total_urls": total,
            "tool": "katana",
            "exit_code": proc.returncode,
        }
        run.status = RunStatus.success if proc.returncode == 0 else RunStatus.failed
        run.finished_at = datetime.utcnow()
        db.commit()

    except Exception as e:
        if 'run' in locals() and run:
            run.status = RunStatus.failed
            run.error_message = str(e)
            run.finished_at = datetime.utcnow()
            db.commit()
    finally:
        db.close()
