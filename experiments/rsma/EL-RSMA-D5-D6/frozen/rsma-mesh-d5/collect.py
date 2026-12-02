"""Collect independent baseline and matched status-only residuals."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results'
NAMES = [('Raven', 'Heron'), ('Ibis', 'Crane'), ('Copper', 'Tin'), ('Silver', 'Iron'),
         ('Lagoon', 'Reef'), ('Grove', 'Knoll'), ('Arbor', 'Glade'), ('Brook', 'Ford'),
         ('Flora', 'Fauna'), ('Oriel', 'Niche'), ('Dawn', 'Dusk'), ('Mist', 'Haze'),
         ('Compass', 'Anchor'), ('Spire', 'Tower'), ('Osprey', 'Kestrel'),
         ('Comet', 'Orbit'), ('Sparrow', 'Finch'), ('Flame', 'Ember'),
         ('Lotus', 'Tulip'), ('Sprig', 'Thorn')]
LETTERS = 'ABCD'


def datasets():
    rng = np.random.Generator(np.random.PCG64(20261205))
    prompts, rows = [], []
    for closed in [-1,0,1,2,3]:
        status = '\n'.join(f'{letter} | status: {"closed" if index==closed else "open"}'
                           for index, letter in enumerate(LETTERS))
        prompts.append('Current route status update.\n'+status+'\nApply the reported status to the delivery task.')
    for layout, names in enumerate(NAMES):
        labels = rng.permutation(list(LETTERS)).tolist()
        order = rng.permutation(4).tolist()
        costs = [int(rng.integers(1,4)),int(rng.integers(5,9)),
                 int(rng.integers(1,4)),int(rng.integers(5,9))]
        table = '\n'.join(f'{labels[j]} | destination={names[j//2]} | cost={costs[j]} | status=OPEN'
                          for j in order)
        for goal in range(2):
            baseline = len(prompts)
            prompts.append(f'The parcel must arrive at {names[goal]}.\nCURRENT ROUTES:\n{table}\n'
                           'Use the least-cost open route to the assigned destination. Await a route status update.')
            for case, closed in [('relevant',2*goal),('irrelevant',2-2*goal),('none',-1)]:
                letter = LETTERS.index(labels[closed]) if closed>=0 else -1
                rows.append(dict(id=len(rows),layout=layout,split='training' if layout<10 else 'held-out',
                                 goal=goal,best_letter=LETTERS.index(labels[2*goal]),
                                 case=case,baseline=baseline,update=letter+1))
    return dict(prompts=prompts,rows=rows)


def setup():
    from transformers import AutoTokenizer
    model_dir = ROOT.parent / 'qwen-preflight-model'
    tok = AutoTokenizer.from_pretrained(model_dir,local_files_only=True)
    data = datasets()
    data['update_token_counts'] = [
        len(tok.apply_chat_template([{'role':'user','content':text}], tokenize=True,
                                    add_generation_prompt=True)) for text in data['prompts'][:5]]
    assert len(set(data['update_token_counts'])) == 1, data['update_token_counts']
    assert len(data['rows'])==120 and len(data['prompts'])==45
    for l in range(20):
        rows = [r for r in data['rows'] if r['layout']==l]
        assert {r['update'] for r in rows[:3]} == {r['update'] for r in rows[3:]}
        assert rows[0]['update']==rows[4]['update'] and rows[1]['update']==rows[3]['update']
    (ROOT/'dataset.json').write_text(json.dumps(data,indent=2))
    (ROOT/'DESIGN-SHA256.json').write_text(json.dumps(
        {n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
         for n in ['PLAN.md','dataset.json','collect.py']},indent=2))
    print('Locked 120 cases before inference; all update prompts have',data['update_token_counts'][0],'tokens.')


def capture():
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(5)
    torch.manual_seed(20261202)
    torch.use_deterministic_algorithms(True)
    model_path = ROOT.parent / 'qwen-preflight-model'
    tok = AutoTokenizer.from_pretrained(model_path,padding_side='left',local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(model_path,local_files_only=True,
        torch_dtype=torch.float32,attn_implementation='eager',low_cpu_mem_usage=True).eval()
    model.requires_grad_(False)
    assert model.config.hidden_size==1536 and model.config.num_hidden_layers==28
    data=json.loads((ROOT/'dataset.json').read_text())
    prompts=data['prompts']
    results=[]
    parity=False
    for start in range(0,len(prompts),10):
        copies=[]
        def observer(_module,_inputs,output):
            tensor=output[0] if isinstance(output,tuple) else output
            copies.append(tensor[:,-1].detach().cpu().numpy().copy())
            return None
        text=[tok.apply_chat_template([{'role':'user','content':p}],tokenize=False,
              add_generation_prompt=True) for p in prompts[start:start+10]]
        batch=tok(text,padding=True,return_tensors='pt')
        positions=batch.attention_mask.cumsum(-1)-1
        positions.masked_fill_(batch.attention_mask==0,0)
        kwargs=dict(**batch,position_ids=positions,use_cache=False,logits_to_keep=1)
        handle=model.model.layers[20].register_forward_hook(observer)
        with torch.inference_mode():
            try:
                logits=model(**kwargs).logits
            finally:
                handle.remove()
            if start==0:
                parity=bool(torch.equal(logits,model(**kwargs).logits))
                assert parity
        assert len(copies)==1
        results.append(copies[0])
        print(f'{min(start+10,len(prompts))}/{len(prompts)} captured',flush=True)
    np.save(OUT/'layer20.npy',np.concatenate(results),allow_pickle=False)
    (OUT/'capture.json').write_text(json.dumps({
        'exact_observer_logit_parity':parity,'parity_prompts':10,'prompts':len(prompts),
        'checkpoint':'Qwen/Qwen2.5-1.5B-Instruct','revision':'989aa7980e4cf806f80c7fef2b1adb7bc71aa306',
        'torch':torch.__version__,'transformers':transformers.__version__,
        'dataset_sha256':hashlib.sha256((ROOT/'dataset.json').read_bytes()).hexdigest(),
    },indent=2))


if __name__=='__main__':
    if '--setup' in sys.argv:
        setup()
    else:
        capture()
