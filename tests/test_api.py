import time
from fastapi.testclient import TestClient
from aethergraph.server import create_app

def test_loopback_api(tmp_path):
    app=create_app(tmp_path,8774)
    with TestClient(app,base_url="http://127.0.0.1:8774") as c:
        assert c.get("/api/v1/health",headers={"Host":"evil.example"}).status_code==403
        token=c.get("/api/v1/health").json()["token"]
        h={"Origin":"http://127.0.0.1:8774","X-Aether-Token":token}
        assert c.post("/api/v1/projects",json={"id":"p"}).status_code==403
        assert c.post("/api/v1/projects",headers=h,json={"id":"../p"}).status_code==422
        assert c.post("/api/v1/projects",headers=h,json={"id":"p"}).status_code==200
        state=c.get("/api/v1/projects/p/graph").json()
        g=state["hash"]
        assert c.post("/api/v1/projects/p/edits",headers=h,json={"expected_hash":"wrong","operations":[]}).status_code==409
        r=c.post("/api/v1/projects/p/runs",headers=h,json={"revision":g,"method":"shortest.dijkstra","options":{"source":"a","target":"c","field":"w"}})
        assert r.status_code==200
        j=r.json()["job"];start=time.monotonic()
        while True:
            r=c.get("/api/v1/jobs/"+j).json()
            if r["status"] not in ("queued","running"):break
            assert time.monotonic()-start<30;time.sleep(.03)
        assert r["status"]=="completed" and r["detail"]["data"]["distance"]==2
        assert c.get("/api/v1/projects/p/results/"+r["run_id"]).json()["input_hash"]==g
        s=c.post("/api/v1/projects/p/scene",headers=h,json={"revision":g,"run_id":r["run_id"]})
        assert s.status_code==200 and s.json()["graph_hash"]==g
        assert c.get("/assets/cytoscape.min.js").status_code==200
        assert c.post("/api/v1/projects/p/imports",headers=h,json={"format":"csv","content":"id","options":{"nodes":"/etc/passwd"}}).status_code==422
        assert c.post("/api/v1/projects/p/edits",headers={**h,"Content-Type":"application/json"},content='{"expected_hash":"x","expected_hash":"y"}').status_code==422
