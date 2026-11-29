from datetime import date
from ledgerlens.db.transactions import spend_by_description, save_transactions
import tempfile
import os
import json
from ledgerlens.parse_statement import parse_statement
from ledgerlens.pipeline import find_all_findings
from pathlib import Path
from fastapi.responses import FileResponse
from ledgerlens.db.findings import save_findings, load_findings
from ledgerlens.jobs import process_job
from ledgerlens.jobs import create_job
from ledgerlens.jobs import create_job, get_job,count_recent_jobs
from pydantic import BaseModel, Field
from ledgerlens.auth import hash_password
from ledgerlens.db.users import create_user
from ledgerlens.auth import hash_password, verify_password, create_token
from ledgerlens.db.users import create_user, get_user_by_email
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from ledgerlens.auth import read_token



from fastapi import FastAPI, HTTPException, UploadFile
app=FastAPI(title="ledger len")
bearer = HTTPBearer(auto_error=False)



def current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    if creds is None:
        raise HTTPException(status_code=401, detail="missing token")
    user_id = read_token(creds.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="invalid or expired token")
    return str(user_id)


@app.get("/me")
def me(user_id: str = Depends(current_user)):
    return {"user_id": user_id}

UPLOADS_PER_MINUTE = 10
if count_recent_jobs(user_id) >= UPLOADS_PER_MINUTE:
        raise HTTPException(
            status_code=429,
            detail="too many uploads, try again in a minute",
            headers={"Retry-After": "60"},
        )

@app.get("/health")
def health()->dict:
    return {"status":"ok"}


@app.get("/spend")
def spend(start:date, end:date,user_id: str = Depends(current_user))->list[dict]:
    if start>end:
        raise HTTPException(status_code=400, detail="strta must be beofrr")
    rows=spend_by_description(DEMO_USER,start,end)
    return [
        {"description": d, "total": str(total), "count": n}
        for d, total, n in rows
    ]


@app.post("/upload")
def upload(file:UploadFile,user_id: str = Depends(current_user)):
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")
    content=file.file.read()
    job_id=create_job(DEMO_USER, file.filename, content)
    return {"job_id": job_id, "status": "queued"}

@app.get("/findings")
def findings(user_id: str = Depends(current_user)) -> list[dict]:
    rows = load_findings(DEMO_USER)
    return [
        {"id": i, "kind": k, "merchant": m, "summary": s, "score": float(sc), "evidence": list(ev)}
        for i, k, m, s, sc, ev in rows
    ]

@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")

@app.get("/jobs/{job_id}")
def job_status(job_id:int,user_id: str = Depends(current_user)):
    row=get_job(job_id,DEMO_USER)
    if row is None:
        raise HTTPException(status_code=404, detail="job not found")
    jid,status,result=row
    if status=="done" and result:
        result = json.loads(result)
    return {"job_id": jid, "status": status, "result": result}


class RegisterIn(BaseModel):
    email:str=Field(pattern=r"^[^@\s]+@[^@\s]+$", max_length=200)
    password:str=Field(min_length=8, max_length=200)


@app.post("/register",status_code=201)
def register(body:RegisterIn):
    user_id=create_user(body.email, hash_password(body.password))
    if user_id is None:
        raise HTTPException(status_code=409, detail="email already registered")
    return {"id":user_id}


class LoginIn(BaseModel):
    email: str
    password: str

@app.post("/login")
def login(body:LoginIn):
    row=get_user_by_email(body.email)
    if row is None or not verify_password(row[1], body.password):
        raise HTTPException(status_code=401, detail="wrong email or password")
    return {"access_token": create_token(row[0]), "token_type": "bearer"}

