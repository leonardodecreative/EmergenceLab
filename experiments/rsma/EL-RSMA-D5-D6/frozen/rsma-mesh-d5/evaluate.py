"""Replay the fixed branches and score native snapshots and encoded-memory controls."""
import collections
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
SEEDS=(42,251,777)
CLASSES=('relevant','irrelevant','none')
STAGES=('Y','Z2','X','X_trace','X_timing','Theta','local')
PERSISTENT=tuple(x for x in STAGES if x!='X_timing')


def predict(values,labels,train,test,classes,degree):
    center=values[train].mean(axis=0)
    scale=np.maximum(values[train].std(axis=0),1e-6)
    a=(values[train]-center)/scale
    b=(values[test]-center)/scale
    target=np.eye(classes)[labels[train]]
    offset=target.mean(axis=0)
    if degree==1:
        train_kernel=a@a.T
        test_kernel=b@a.T
        penalty=1.
    else:
        width=a.shape[1]
        train_kernel=(1+a@a.T/width)**2
        test_kernel=(1+b@a.T/width)**2
        penalty=.1
    coefficients=np.linalg.solve(train_kernel+penalty*np.eye(len(train)),target-offset)
    return np.argmax(test_kernel@coefficients+offset,axis=1)


def bindings(rows):
    by_key=collections.defaultdict(list)
    for row in rows:
        if row['split']=='held-out' and row['case']!='none':
            by_key[(row['layout'],row['update'])].append(row['id'])
    assert len(by_key)==20 and all(len(ids)==2 for ids in by_key.values())
    return list(by_key.values())


def score(values,rows,pairs):
    values=np.asarray(values,dtype=float)
    labels=np.array([CLASSES.index(r['case']) for r in rows])
    train=np.arange(60)
    test=np.arange(60,120)
    positive=labels[test]!=2
    out={}
    for degree in (1,2):
        pred=predict(values,labels,train,test,3,degree)
        math_correct=pred==labels[test]
        table=np.zeros((3,3),dtype=int)
        for a,b in zip(labels[test],pred):
            table[a,b]+=1
        out[str(degree)]={'correct':int(math_correct.sum()),
                          'closure_correct':int(math_correct[positive].sum()),
                          'neutral_correct':int(math_correct[~positive].sum()),
                          'both_bindings_correct':int(sum(bool(math_correct[a-60] and math_correct[b-60])
                                                         for a,b in pairs)),
                          'confusion':table.tolist(),'prediction':pred.tolist()}
    out['goal_swap_collision']=sum(bool(np.array_equal(values[a],values[b])) for a,b in pairs)
    return out


def route_score(values,targets):
    labels=np.asarray(targets)
    return {str(d):int(np.sum(predict(np.asarray(values,float),labels,np.arange(20),np.arange(20,40),4,d)
                             ==labels[20:])) for d in (1,2)}


def replay(process,payload):
    process.stdin.write(json.dumps(payload)+'\n')
    process.stdin.flush()
    line=process.stdout.readline()
    if not line:
        raise RuntimeError('Replay worker closed its output early.')
    answer=json.loads(line)
    if 'error' in answer:
        raise RuntimeError(answer['error'])
    return answer['result']


def record(file,value):
    file.write(json.dumps(value,separators=(',',':'))+'\n')


def feature_bundle(stage):
    feature={k:np.asarray(v,float) for k,v in stage.items()}
    feature['combined']=np.concatenate([feature[k] for k in PERSISTENT],axis=1)
    feature['combined_timing']=np.concatenate([feature['combined'],feature['X_timing']],axis=1)
    return feature


def main():
    for manifest in ('DESIGN-SHA256.json','ANALYSIS-SHA256.json'):
        for path,digest in json.loads((ROOT/manifest).read_text()).items():
            assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest
    data=json.loads((ROOT/'dataset.json').read_text())
    rows=data['rows']
    pairs=bindings(rows)
    layer=np.load(OUT/'layer20.npy',allow_pickle=False).astype(float)
    assert layer.shape==(45,1536)
    matrix=np.load(ROOT.parent/'rsma-mesh-d4/results/features.npz',allow_pickle=False)['projection']
    normalized=layer/(np.sqrt(np.mean(layer**2,axis=1))[:,None]+1e-6)
    projected=normalized@matrix.T
    base_idx=[r['baseline'] for r in rows]
    update_idx=[r['update'] for r in rows]
    train_rows=np.stack([projected[base_idx[:60]],projected[update_idx[:60]]],axis=1).reshape(-1,24)
    center=train_rows.mean(axis=0)
    scale=np.maximum(train_rows.std(axis=0),1e-6)
    bins=np.clip(np.floor((np.tanh((projected-center)/scale)+1)*8),0,15).astype(int)
    b,u=bins[base_idx],bins[update_idx]
    rb,ru=layer[base_idx],layer[update_idx]
    controls={'latest_only':u,'fifo':np.column_stack((b,u)),'delta':u-b,
              'raw_latest':ru,'raw_fifo':np.column_stack((rb,ru)),'raw_delta':ru-rb}
    baseline_targets=[r['best_letter'] for r in rows[::3]]
    result={'bindings':pairs,'controls':{k:score(v,rows,pairs) for k,v in controls.items()},
            'baseline_route':{'raw':route_score(rb[::3],baseline_targets),'bins':route_score(b[::3],baseline_targets)},
            'seeds':{},'calibration':{'mean':center.tolist(),'std':scale.tolist()}}
    arrays={'projection':matrix,'bins':bins,'calibration_mean':center,'calibration_std':scale}
    process=subprocess.Popen(['node',str(ROOT/'replay.cjs')],stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE,text=True)
    try:
        with gzip.open(OUT/'trace-evidence.jsonl.gz','wt',encoding='utf-8') as evidence:
            for seed in SEEDS:
                result['seeds'][str(seed)]={}
                for blind,mode in [(False,'peer_on'),(True,'peer_off')]:
                    for reset,condition in [(False,'retained'),(True,'reset')]:
                        key=mode+'_'+condition
                        stages={h:{k:[] for k in STAGES} for h in ('primary','secondary')}
                        checkpoints=[]
                        pre_features=[]
                        totals=collections.Counter()
                        for i in range(0,len(rows),3):
                            group=rows[i:i+3]
                            reply=replay(process,dict(seed=seed,blind=blind,reset=reset,
                                                      baseline=b[i].tolist(),updates=u[i:i+3].tolist()))
                            pre_features.append(reply['preReport']['values'])
                            checkpoints.append(reply['expectedHash'])
                            record(evidence,{'seed':seed,'mode':key,'baseline':group[0]['baseline'],
                                'hash':reply['expectedHash'],'initial_X':reply['preReport']['xRaw'],
                                'baseline_events':reply['baselineJournal']})
                            for row,branch in zip(group,reply['branches']):
                                assert branch['openingHash']==reply['expectedHash']
                                assert branch['origin']==(0 if reset else 8)
                                for horizon in ('primary','secondary'):
                                    for stage in STAGES:
                                        stages[horizon][stage].append(branch[horizon]['values'][stage])
                                totals.update({f'{phase}_{k}':v for phase in ('stimulation','quiet')
                                                for k,v in branch[phase].items() if k!='maxResidual'})
                                totals['maxResidual']=max(totals['maxResidual'],
                                    branch['stimulation']['maxResidual'],branch['quiet']['maxResidual'])
                                totals.update(e['kind'] for e in branch['journal'])
                                record(evidence,{'seed':seed,'mode':key,'id':row['id'],
                                    'hash':branch['openingHash'],'origin':branch['origin'],
                                    'primary_X':branch['primary']['xRaw'],'secondary_X':branch['secondary']['xRaw'],
                                    'followup_events':branch['journal'],'ledger':branch['ledger']})
                        entry={'checkpoint_hashes':checkpoints,'telemetry':dict(totals)}
                        result['seeds'][str(seed)][key]=entry
                        pre=feature_bundle({stage:[v[stage] for v in pre_features] for stage in STAGES})
                        entry['baseline_route']={k:route_score(v,baseline_targets) for k,v in pre.items()}
                        for horizon in ('primary','secondary'):
                            features=feature_bundle(stages[horizon])
                            entry[horizon]={k:score(v,rows,pairs) for k,v in features.items()}
                            for name,values in features.items():
                                if name not in ('combined','combined_timing'):
                                    arrays[f'{seed}_{key}_{horizon}_{name}']=values
                            if reset:
                                assert all(f['goal_swap_collision']==20 for f in entry[horizon].values())
                                for stage in entry[horizon].values():
                                    for degree in ('1','2'):
                                        prediction=stage[degree]
                                        assert prediction['correct']<=40 and prediction['both_bindings_correct']==0
                        print(seed,key,'primary',[(d,entry['primary']['combined'][d]['correct'])
                            for d in ('1','2')],flush=True)
    finally:
        process.stdin.close()
        process.wait(timeout=10)
    for control in ('latest_only','raw_latest'):
        assert result['controls'][control]['goal_swap_collision']==20
        for degree in ('1','2'):
            assert result['controls'][control][degree]['correct']<=40
            assert result['controls'][control][degree]['both_bindings_correct']==0
    np.savez_compressed(OUT/'features.npz',**arrays)
    (OUT/'scores.json').write_text(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
