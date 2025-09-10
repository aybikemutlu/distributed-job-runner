import subprocess, shlex
from datetime import datetime
from sqlalchemy.orm import Session
from app.tasks.celery_app import celery_app
from app.db.session import SessionLocal
from app.db.models import JobRun, RunStatus, RunType

# Basit whitelist
ALLOWED_CMDS = {"ls", "pwd", "whoami", "cat", "echo"}

def _safe_command_parts(cmd: str):
    parts = shlex.split(cmd)
    if not parts or parts[0] not in ALLOWED_CMDS:
        raise ValueError(f"command not allowed: {parts[0] if parts else cmd}")
    return parts

@celery_app.task(name="tasks.run_system_command")
def run_system_command(run_id: str):
    db: Session = SessionLocal()
    try:
        run = db.get(JobRun, run_id)
        if not run or run.type != RunType.command:
            return

        run.status = RunStatus.running
        run.started_at = datetime.utcnow()
        db.commit()

        cmd = run.input_json.get("command", "")
        cwd = run.input_json.get("cwd", ".")
        timeout_sec = int(run.input_json.get("timeout_sec", 30))

        parts = _safe_command_parts(cmd)
        proc = subprocess.run(
            parts,
            cwd=cwd if cwd else ".",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout_sec,
        )

        run.result_json = {
            "stdout": proc.stdout[-10000:],
            "stderr": proc.stderr[-10000:],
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

