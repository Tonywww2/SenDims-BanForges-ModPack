"""Read local paired Minecraft speed tests. Measurements use the JVM and server clocks."""
from collections import Counter
import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import statistics

ACTIONS = ('far', 'route', 'far2', 'batch')
STALL = re.compile(r"\[([\d.]+)s\].*? Allocation Stall \((Render thread|Server thread)\) ([\d.]+)ms")


def average(values):
    return round(statistics.mean(values), 2) if values else None


def median(values):
    return round(statistics.median(values), 2) if values else None


def sample_stages(folder):
    with (folder/'data.jsonl').open(encoding='utf8') as f:
        data = [json.loads(line) for line in f if line.strip()]
    if not data:
        raise ValueError('No samples')
    gc = (folder/'gc.log').read_text('utf8', errors='ignore')
    match = re.search(r"^\[(.+?)\]\[([\d.]+)s\]", gc)
    if not match:
        raise ValueError('Expected GC log with wall clock and uptime')
    origin = datetime.fromisoformat(match[1]).timestamp() - float(match[2])
    def ms_to_uptime(ms):
        return round(ms / 1000 - origin, 3)
    waits = STALL.findall(gc)
    log = (folder/'game.log').read_text('utf8', errors='ignore')
    with (folder/'vm.csv').open(encoding='utf-8-sig') as f:
        heap = [(int(r['millis']), int(r['used'])) for r in csv.DictReader(f) if r.get('used')]
    errors = []
    stages = {}
    report = {
        'run':folder.name, 'workers':re.findall(r'worldgen workers: (\d+) on',log)[:1],
        'dfc_compile_log_count':log.count('[C2ME dfc] compiled root '),
        'heap_MiB':{k:int(v) for k,v in re.findall(r'\] (Min|Initial|Max|Soft Max) Capacity: (\d+)M',gc)},
        'saved':'All dimensions are saved' in log, 'errors':errors, 'stages':stages,
        'jei_items':re.findall(r'Added (\d+) ingredients',log)[:1],
        'feed_observations':re.findall(r'feed held to (\d+/\d+)', log),
        'other_errors':{name:log.count(name) for name in (
            'OutOfMemoryError', 'Watchdog detected', 'LinkageError', 'VerifyError',
            'Failed to complete lifecycle event', 'Exception generating new chunk',
            'Exception ticking world', 'Failed to save chunk', 'Saving oversized chunk',
            'Detected setBlock in a far chunk', "Can't keep up!")},
    }
    if not report['saved']:
        errors.append('missing save')
    if any(report['heap_MiB'].get(x)!=12288 for x in ('Min','Initial','Max')):
        errors.append('heap mismatch')
    def fail(tag,msg):
        errors.append(f'{tag}: {msg}')
    for action in ACTIONS:
        server = [r['server'] for r in data if r['server'].get('action') == action]
        clients = [r['client'] for r in data if r['client'].get('action') == action]
        if not server or not clients:
            fail(action,'missing samples')
            continue
        last = server[-1]
        start = last['start']
        stage = stages[action] = {}
        if action == 'batch':
            if not last.get('done') or last.get('count') != last.get('planned') or last.get('count') != 1089:
                fail(action,'incomplete task')
                continue
            end = last['end']
            stage.update(chunks=last['count'],task_ms=last['taskMs'],
                         chunks_s=round(last['count']*1000/(end-start),2))
        else:
            target = {'far':(4128.5,1024.5),'far2':(-4095.5,4096.5),'route':(5152.5,1024.5)}[action]
            flags = clients[-1].get('flags',{})
            if not flags.get('done') or max(c.get('square',0) for c in clients)!=289:
                fail(action, 'no 17x17 completion')
                continue
            if abs(last['x']-target[0])>=2 or abs(last['z']-target[1])>=2:
                fail(action,'destination mismatch')
            end = flags['done']
            for key in ('pos','core','p95'):
                stage[key+'_s'] = round((flags[key]-start)/1000,3) if key in flags else None
            if action == 'route':
                steps=last.get('steps',[])
                if len(steps)!=32 or any(step[4]!=1 for step in steps):
                    fail(action,'incomplete route')
                stage.update(step_count=len(steps),movement_s=round((last['end']-start)/1000,3),
                             catchup_s=round((end-last['end'])/1000,3),
                             tp_ms_sum=sum(s[3]-s[2] for s in steps),tp_ms_max=max(s[3]-s[2] for s in steps))
            else:
                if last.get('code')!=1:
                    fail(action,'teleport failed')
                stage['tp_s']=round((last['tpEnd']-start)/1000,3)
        if end <= start:
            fail(action,'invalid clock')
            continue
        a,b = ms_to_uptime(start),ms_to_uptime(end)
        stage['window_s']=[a,b]
        stage['epoch_ms']=[int(start),int(end)]
        stage['elapsed_s']=round((end-start)/1000,3)
        rows = [r for r in data if start <= r['now']*1000 < end]
        if len(rows)>1:
            stage['cpu_equiv_cores']=round((rows[-1]['procsec']-rows[0]['procsec'])/(rows[-1]['now']-rows[0]['now']),2)
            stage['cpu_host_pct']=average([r['cpu'] for r in rows])
            stage['min_free_MiB']=round(min(r['free'] for r in rows)/2**20,1)
        current = [n for ts,n in heap if start <= ts < end]
        stage['heap_peak_MiB'] = round(max(current)/2**20,1) if current else None
        # Each 5-tick group occurs in several samples. Select each group only once.
        frames = {g[0]:g for c in clients for g in c.get('frames',[]) if start <= g[0] < end}
        if frames:
            stage['frames']=sum(g[1] for g in frames.values())
            stage['frames_over_50ms']=sum(g[2] for g in frames.values())
            stage['max_frame_ms']=round(max(g[3] for g in frames.values()),2)
            stage['frames_over_50ms_per_min']=round(60000 * stage['frames_over_50ms'] / (end-start),2)
        stage['reported_fps_median']=median([c['fps'] for c in {c['now']:c for c in clients if start<=c['now']<end}.values()])
        for name in ('Render thread','Server thread'):
            wait = [float(n) for ts,th,n in waits if th==name and a<=float(ts)<b]
            stage[name]=dict(count=len(wait),ms=round(sum(wait),2),max_ms=max(wait,default=0))
    tracks=folder/'all.tsv'
    if tracks.is_file():
        weights={k:Counter() for k in stages}
        lo,hi=float('inf'),-float('inf')
        with tracks.open(encoding='utf8') as stream:
            for line in stream:
                ts,n,thread,obj,frame,*rest=line.rstrip('\n').split('\t')
                t=int(ts)/1000-origin
                lo,hi=min(lo,t),max(hi,t)
                for tag,stage in stages.items():
                    a,b=stage.get('window_s',(0,0))
                    if a<=t<b:
                        c=weights[tag]
                        c['total']+=int(n)
                        if thread.startswith('streamsreflowing-sampler'):
                            c['streams_sampler']+=int(n)
                        if thread.startswith('C2ME worker'):
                            c['c2me_workers']+=int(n)
                        if 'DfcCompiler.' in frame:
                            c['dfc_first']+=int(n)
                            if thread.startswith('streamsreflowing-sampler'):
                                c['streams_dfc_first']+=int(n)
                            if obj in ('[B', 'java.lang.String') and frame.endswith(('.get', '.emit')):
                                c['dfc_get_emit_strings_and_bytes']+=int(n)
                        break
        for k,stage in stages.items():
            a,b=stage.get('window_s',(0,0))
            if b>a and lo<=a and hi>=b:
                stage['allocation_MiB_s']=round(weights[k]['total']/2**20/(b-a),2)
                stage['allocation_MiB_overlapping']={name:round(n/2**20,1) for name,n in weights[k].items()}
    return report


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path,nargs='+')
    parser.add_argument('--windows',type=Path,help='CSV for JFR analysis of one run, no header')
    args=parser.parse_args()
    if args.windows and len(args.run)!=1:
        parser.error('--windows needs exactly one run')
    results=[sample_stages(f) for f in args.run]
    print(json.dumps(results,indent=2))
    if args.windows and not results[0]['errors']:
        with args.windows.open('x', encoding='utf8', newline='') as f:
            csv.writer(f).writerows((tag,*v['epoch_ms']) for tag,v in results[0]['stages'].items())
    raise SystemExit(int(any(v['errors'] for v in results)))
