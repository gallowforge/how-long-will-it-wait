import json,sys,collections
"""A quick look at one run: python3 show.py DIR"""
D=sys.argv[1]; P=collections.defaultdict(list)
for l in open(D+'/events.jsonl'):
    e=json.loads(l)
    if 'pair' in e: P[e['pair']].append(e)
for p,es in P.items():
    g=lambda w:[e for e in es if e['e']==w]
    t0=(g('silent from here') or g('sent') or [e for e in g('socket') if e['state']=='SYN-SENT'] or es)[0]['t']
    end=[f"exit {e['code']} at {e['t']-t0:.1f}" for e in g('exit')]+['STILL' for e in g('still waiting at the end')]
    err=open(f"{D}/log/{p.replace(' ','.')}.err").read().strip().split('\n')[-1][:110]
    print(f"{p:24} conns {len(g('taken')) or len([e for e in g('socket') if e['state']=='SYN-SENT'])} asked {len(g('asked'))} closed {[round(e['t']-t0,1) for e in es if e['e'].startswith('client') or e.get('state')=='gone']} {end} | {err}")
