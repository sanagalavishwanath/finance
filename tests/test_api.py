import pytest
from fastapi.testclient import TestClient

from ledgerlens.api import main
from ledgerlens.db.connection import get_connection

TEST_USER = "test-user"

CSV = (
    "Date,Narration,Chq./Ref.No.,Value Dt,Withdrawal Amt.,Deposit Amt.,Closing Balance\n"
    "28/06/26,UPI-NETFLIX-NETFLIX@okaxis,REF0,28/06/26,649.00,,50000.00\n"
    "28/07/26,UPI-NETFLIX-NETFLIX@okaxis,REF1,28/07/26,649.00,,49351.00\n"
    "28/08/26,UPI-NETFLIX-NETFLIX@okaxis,REF2,28/08/26,649.00,,48702.00\n"
    "28/09/26,UPI-NETFLIX-NETFLIX@okaxis,REF3,28/09/26,799.00,,47903.00\n"
)


def wipe():
    # findings first: finding_evidence points at transactions
    with get_connection() as conn:
        conn.execute("DELETE FROM findings WHERE user_id = %s", (TEST_USER,))
        conn.execute("DELETE FROM transactions WHERE user_id = %s", (TEST_USER,))


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "DEMO_USER", TEST_USER)
    wipe()
    yield TestClient(main.app)
    wipe()


def upload(client):
    return client.post("/upload", files={"file": ("demo.csv", CSV, "text/csv")})


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_spend_rejects_bad_input(client):
    assert client.get("/spend?start=banana&end=2026-11-01").status_code == 422
    assert client.get("/spend?start=2026-11-01&end=2026-10-01").status_code == 400


def test_upload_rejects_non_csv(client):
    r = client.post("/upload", files={"file": ("resume.pdf", b"%PDF-1.4", "application/pdf")})
    assert r.status_code == 400


def test_upload_is_repeatable(client):
    first = upload(client).json()
    assert (first["parsed"], first["saved"], first["skipped"]) == (4, 4, 0)
    second = upload(client).json()
    assert (second["saved"], second["skipped"]) == (0, 4)


def test_findings_after_upload(client):
    upload(client)
    found = client.get("/findings").json()
    assert len(found) == 1
    assert found[0]["kind"] == "price_change"
    assert found[0]["merchant"] == "netflix"
    assert len(found[0]["evidence"]) == 2


def test_findings_empty_for_new_user(client):
    assert client.get("/findings").json() == []