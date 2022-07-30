from fastapi.testclient import TestClient
from launch import create
import tempfile
from pathlib import Path


def test_api():
    path=Path(tempfile.mkdtemp(dir=".runtime"))/"settings.db"
    def client():
        return TestClient(create(8815,path),base_url="http://127.0.0.1:8815")
    c=client()
    assert c.get("/snapshot",headers={"origin":"https://invalid.local"}).status_code==403
    a=c.get("/snapshot")
    assert a.status_code==200 and a.headers["cache-control"]=="no-store"
    prefs=a.json()["inputs"]
    prefs["seed"]=16
    payload={"revision":0,"inputs":prefs}
    assert c.post("/save",json=payload).status_code==403
    c.headers.update({"x-lab":"synthetic"})
    assert c.post("/save",json=payload).status_code==200
    assert c.post("/save",json=payload).status_code==409
    assert client().get("/snapshot").json()["inputs"]["seed"]==16
    for invalid in (-1,100000,"5",1.5):
        prefs["seed"]=invalid
        assert c.post("/price",json=payload).status_code==422
    assert c.post("/price",json={"data":"x"*5000}).status_code==413
