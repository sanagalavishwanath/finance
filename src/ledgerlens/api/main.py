from datetime import date
from ledgerlens.db.transactions import spend_by_description, save_transactions
import tempfile
import os
from ledgerlens.parse_statement import parse_statement
from ledgerlens.pipeline import find_all_findings
from pathlib import Path
from fastapi.responses import FileResponse
from ledgerlens.db.findings import save_findings, load_findings

DEMO_USER="demo-user"

from fastapi import FastAPI, HTTPException, UploadFile
app=FastAPI(title="ledger len")

@app.get("/health")
def health()->dict:
    return {"status":"ok"}


@app.get("/spend")
def spend(start:date, end:date)->list[dict]:
    if start>end:
        raise HTTPException(status_code=400, detail="strta must be beofrr")
    rows=spend_by_description(DEMO_USER,start,end)
    return [
        {"description": d, "total": str(total), "count": n}
        for d, total, n in rows
    ]


@app.post("/upload")
def upload(file:UploadFile):
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")
    content=file.file.read()
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tmp:
        tmp.write(content)
    try:
        transactions,unparsed=parse_statement(tmp.name)
    finally:
        os.remove(tmp.name)
    saved=save_transactions(DEMO_USER,transactions)
    findings = find_all_findings(transactions)
    save_findings(DEMO_USER, findings, transactions)
    return {
        "filename": file.filename,
        "parsed": len(transactions),
        "unparsed": len(unparsed),
        "saved": saved,
        "skipped": len(transactions) - saved,
        "findings": len(findings)
    }

@app.get("/findings")
def findings() -> list[dict]:
    rows = load_findings(DEMO_USER)
    return [
        {"id": i, "kind": k, "merchant": m, "summary": s, "score": float(sc), "evidence": list(ev)}
        for i, k, m, s, sc, ev in rows
    ]

@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")