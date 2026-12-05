import time
from aethergraph.jobs import Jobs
from aethergraph.examples import catalog

def test_worker_timeout_and_progress():
    g,m,o=catalog()["shortest-paths"];jobs=Jobs()
    try:
        i=jobs.submit(g,m,o,timeout=.0001)
        deadline=time.perf_counter()+2
        while jobs.get(i)["status"]=="running":
            assert time.perf_counter()<deadline
            time.sleep(.005)
        assert jobs.get(i)["status"]=="timeout"
        assert jobs.active is None
        i=jobs.submit(g,m,o,timeout=30)
        deadline=time.monotonic()+30
        while jobs.get(i)["status"] in ("running","queued"):
            assert time.monotonic()<deadline
            time.sleep(.03)
        result=jobs.get(i)
        assert result["status"]=="completed"
        assert result["progress"]=={"done":1,"total":1}
        assert jobs.active is None
    finally:jobs.close()
