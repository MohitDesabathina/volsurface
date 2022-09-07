from pathlib import Path
import sys,json,time,os,platform
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import *

times=[]
for i in range(30):
    start=time.perf_counter_ns()
    r=analyze(seed=i)
    assert len(r['models'])==3
    times.append((time.perf_counter_ns()-start)/1e6)
doc=dict(host=platform.processor(),cores=os.cpu_count(),os=platform.system(),python=platform.python_version(),
    numpy=np.__version__,samples_ms=times,p50_p95_p99=np.percentile(times,[50,95,99]).tolist())
print(doc['p50_p95_p99'])
Path('docs/raw.json').write_text(json.dumps(doc,indent=2),encoding='utf8')
