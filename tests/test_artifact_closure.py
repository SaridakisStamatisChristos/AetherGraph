from fastapi.testclient import TestClient
from aethergraph.server import create_app
import time

def test_persistent_artifacts_and_timeline(tmp_path):
    with TestClient(create_app(tmp_path),base_url="http://127.0.0.1:8774") as c:
        h={"Origin":"http://127.0.0.1:8774","X-Aether-Token":c.get("/api/v1/health").json()["token"]}
        g=c.post("/api/v1/projects",headers=h,json={"id":"p"}).json()["hash"]
        j=c.post("/api/v1/projects/p/runs",headers=h,json={"revision":g,"method":"traversal.bfs","options":{"source":"a"}}).json()["job"]
        deadline=time.monotonic()+30
        while True:
            r=c.get("/api/v1/jobs/"+j).json()
            if r["status"] not in ("queued","running"):break
            assert time.monotonic()<deadline;time.sleep(.03)
        assert r["status"]=="completed"
        run=r["run_id"]
        body={"run_id":run,"frames":2,"fps":30,"scene":{"width":320,"height":240},"keyframes":[{"frame":0,"annotation":"First"}]}
        assert c.post("/api/v1/projects/p/timeline",headers=h,json=body).json()["annotation"]=="First"
        j=c.post("/api/v1/projects/p/animation",headers=h,json=body).json()["job"]
        deadline=time.monotonic()+30
        while True:
            r=c.get("/api/v1/jobs/"+j).json()
            if r["status"] not in ("queued","running"):break
            assert time.monotonic()<deadline;time.sleep(.03)
        assert r["status"]=="completed",r
        url=r["detail"]["url"]
        assert c.get(url).content[:2]==b"PK"
    with TestClient(create_app(tmp_path),base_url="http://127.0.0.1:8774") as c:
        assert c.get(url).content[:2]==b"PK"
