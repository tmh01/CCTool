"""Exact, explicit CSR backend for large kernels (no per-state closure cache)."""
from dataclasses import dataclass,field
import json
from pathlib import Path
import subprocess
from lts import LTS,Tran

@dataclass
class CompactKernel:
    path: Path
    labels: list
    state_count: int
    edge_count: int
    native: Path=field(default_factory=lambda:Path(__file__).resolve().parent/'experiment/native')
    last_metrics: list=field(default_factory=list)


def gen_compact_cds(nets,kernel,unstable_tasks,*,render=False):
    if render:
        raise ValueError('Rendering a compact million-state kernel is not supported; render returned CDs instead.')
    unstable=set(unstable_tasks);msg={p for n in nets for p in n.msg_places};result=[]
    kernel.last_metrics=[]
    for i,net in enumerate(nets):
        visible=set(unstable)
        for f in net.flows:
            a,b=f.get_infor()
            if a in msg:visible.add(b)
            if b in msg:visible.add(a)
        order=sorted((j for j,t in enumerate(kernel.labels) if t in visible and t!='tau'),key=lambda j:kernel.labels[j])
        proc=subprocess.run([str(kernel.native),'cd',str(kernel.path),','.join(map(str,order))],check=True,capture_output=True,text=True)
        data=json.loads(proc.stdout);kernel.last_metrics.append({'native_seconds':data['seconds'],'subset_count':data['states'],'peak_rss_bytes':data['peak_rss_bytes']})
        own=set(net.trans);edges=[];index=0
        for a,t,b in data['trans']:
            source=f'{i}{a}';target=f'{i}{b}';label=kernel.labels[t]
            if label in unstable:
                middle=f'CS{i}{index}';index+=1
                edges.append(Tran(source,'SYNC_1_'+label,middle))
                if label in own:
                    second=f'CS{i}{index}';index+=1
                    edges.append(Tran(middle,label,second));middle=second
                edges.append(Tran(middle,'SYNC_2_'+label,target))
            else:edges.append(Tran(source,label,target))
        states=list(dict.fromkeys(x for t in edges for x in (t.state_from,t.state_to)))
        start=f'{i}0';ends=[f'{i}{v}' for v in data['ends']]
        states=list(dict.fromkeys(states+[start]+ends))
        result.append(LTS(start,ends,states,edges))
    return result
