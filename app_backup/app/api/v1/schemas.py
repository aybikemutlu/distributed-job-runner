from typing import Optional, Literal
from pydantic import BaseModel, Field

class EnqueueCommandReq(BaseModel):
    command: str = Field(..., examples=["ls -la"])
    cwd: str = Field(".", examples=["."])
    timeout_sec: int = Field(30, ge=1, le=300)

class EnqueueResp(BaseModel):
    run_id: str
    status: Literal["queued"]

class RunDetail(BaseModel):
    id: str
    type: str
    status: str
    input_json: Optional[dict]
    error_message: Optional[str] = None
    queued_at: str
    started_at: Optional[str] = None
    finished_at: Optional[str] = None

class CommandResult(BaseModel):
    stdout: str
    stderr: str
    exit_code: int

class EnqueueCrawlReq(BaseModel):
    start_url: str = Field(..., examples=["https://example.com"])
    max_depth: int | None = Field(None, ge=1, le=5)
    timeout_sec: int = Field(60, ge=5, le=300)

class CrawlResult(BaseModel):
    target_url: str
    total_urls: int
    tool: str | None = "katana"
    exit_code: int | None = 0

