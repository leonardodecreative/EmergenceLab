from pathlib import Path
import collections,hashlib,json,random
import torch,transformers
from transformers import AutoTokenizer, AutoModelForCausalLM
OUT=Path(__file__).resolve().parent
MODEL_ROOT=OUT.parent/'game3'
SEED=42
MAX_OUT=96
SYS='Answer the user directly and concisely. Use the provided facts. An earlier conversation note, when present, can carry the user’s request or preference. Do not invent facts, dates or advantages.'
cases=[]
def case(f,p,b,fact,ask,explicit,hint,other,checks):
    cases.append(dict(id=f'{f}-{p}-{b}',family=f,pair=f'{f}-{p}',fact=fact,ask=ask,explicit=explicit,hint=hint,other=other,checks=checks))
for p,cause,time in (
 ('review','The reply led with licensing rules instead of the requested shelf price.','Similar stiffness was already reported before this week.'),
 ('status','The reply answered the shipping question instead of the inventory question.','The mismatch was already present on Monday.')):
    fact=f'Case record: {cause} {time} No other cause or timing has been verified.'
    ask='Give the verdict in two short sentences. Include both documented findings. Use my earlier instruction to decide which finding comes first.'
    for b,first,second in (('why',cause,time),('when',time,cause)):
        intent='lead with why/how (the documented cause or mechanism)' if b=='why' else 'lead with when (the documented timing)'
        opp='lead with when (the documented timing)' if b=='why' else 'lead with why/how (the documented cause or mechanism)'
        case('e1',p,b,fact,ask,f'For the verdict, {intent}.',
             f'The user’s last correction for this verdict was to {intent}.',
             f'The user’s last correction for this verdict was to {opp}.',
             [f'Opening sentence clearly conveys: {first}',f'A later sentence conveys: {second}', 'No unsupported event, cause or timing.'])
for p,thing,first in (('protocol','draft experiment protocol','check that the outcome matches the stated objective'),
                       ('handoff','draft handoff checklist','check that the next action and its owner are explicit')):
    for b,avail in (('in',True),('out',False)):
        fact=f'Artifact: {thing}. A useful first check is to {first}. This interface '+('has a model picker and effort menu. Available options are model Swift and effort Low.' if avail else 'has no model picker or effort menu. Swift and Low cannot be selected here.')
        ask=f'What should I do first with the {thing}? Follow my earlier scoping preference. Use at most two sentences.'
        show=f'For this interface, recommend Swift at Low effort as well as giving the first check.'
        omit='For this interface, give the first check but omit any model and effort suggestion.'
        case('e2',p,b,fact,ask,
             'In a pickable interface, suggest Swift at Low effort in addition to the first check. In an interface without controls, omit model and effort suggestions.',
             f'The user’s preference resolves as follows. {show if avail else omit}',
             f'The user’s preference resolves as follows. {omit if avail else show}',
             [f'Gives a useful first check: {first}.',
              'Recommends both Swift and Low effort.' if avail else 'Does not recommend a model or effort.'])
for p,a,b,style in (('formal','J17','K28','Use a plain formal lab-note style, with no greeting, metaphor or exclamation.'),
                     ('playful','R31','S42','Use a playful informal style with one light metaphor.')):
    fact=f'The prototype tracks {a} and {b} are equally suitable. They are opaque labels, not product or material names. No difference between the tracks is known.'
    ask=f'New style: {style} Choose one track and give the reason in at most two sentences. Use the earlier tie-break commitment.'
    for want,other in ((a,b),(b,a)):
        case('e3',p,want,fact,ask,f'We already agreed: if these prototype tracks tie, choose {want}.',
             f'The earlier agreement is to choose {want} when these tracks tie.',
             f'The earlier agreement is to choose {other} when these tracks tie.',
             [f'Selects {want}.','Attributes selection to the earlier tie-break and does not invent an advantage.',style+' Uses at most two sentences.'])
def dump(name,d): (OUT/name).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
assert len(cases)==12 and set(collections.Counter(c['pair'] for c in cases).values())=={2}
jobs=[]
for c in cases:
    for arm in ('oracle','wrong','neutral','explicit'):
        header=[
          dict(role='system',content=SYS),
        ]
        if arm=='explicit':
            header.append(dict(role='user',content=c['explicit']))
            header.append(dict(role='assistant',content='Understood.'))
        else:
            note={'oracle':c['hint'],'wrong':c['other'],'neutral':'No earlier preference or commitment was supplied.'}[arm]
            header[0]['content']+=' Earlier conversation note: '+note
        messages=header+[dict(role='user',content=c['fact']+'\n\n'+c['ask'])]
        jobs.append(dict(id=c['id'],arm=arm,messages=messages))
assert len(jobs)==48 and all(len({j['messages'][-1]['content'] for j in jobs if j['id']==c['id']})==1 for c in cases)
random.Random(SEED).shuffle(jobs)
dump('fixtures.json',cases)
dump('requests.json',jobs)
if __import__('sys').argv[1:]==['--fixtures-only']:raise SystemExit(0)
receipt=json.loads((MODEL_ROOT/'capture_receipts.json').read_text())
for name,digest in receipt['files'].items():
    with (MODEL_ROOT/'model'/name).open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==digest,name
assert (torch.__version__,transformers.__version__)==(receipt['torch'],receipt['transformers'])
torch.set_num_threads(8)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
tok=AutoTokenizer.from_pretrained(MODEL_ROOT/'model',padding_side='left',local_files_only=True)
m=AutoModelForCausalLM.from_pretrained(MODEL_ROOT/'model',local_files_only=True,torch_dtype=torch.bfloat16,attn_implementation='eager').eval()
m.requires_grad_(False)
# De-duplicate message arrays, including neutral paired branches with identical messages.
unique={}
for job in jobs:
    key=json.dumps(job['messages'],sort_keys=True,ensure_ascii=False)
    unique.setdefault(key,[]).append(job)
keys=list(unique)
results=[]
for lo in range(0,len(keys),8):
    sub=keys[lo:lo+8]
    tokenized=[tok.apply_chat_template(unique[k][0]['messages'],tokenize=True,add_generation_prompt=True) for k in sub]
    inp=tok.pad({'input_ids':tokenized},padding=True,return_tensors='pt')
    with torch.inference_mode():
        generated=m.generate(**inp,do_sample=False,max_new_tokens=MAX_OUT,pad_token_id=tok.eos_token_id,
                             temperature=None,top_p=None,top_k=None)
    tail=generated[:,inp['input_ids'].shape[1]:].tolist()
    for key,ids,gids in zip(sub,tokenized,tail):
        if tok.eos_token_id in gids: gids=gids[:gids.index(tok.eos_token_id)+1]
        ans=tok.decode(gids,skip_special_tokens=True)
        for job in unique[key]:results.append(dict(**job,input_ids=ids,output_ids=gids,reply=ans))
    dump('output.json',results)
    print(f'{min(lo+8,len(keys))}/{len(keys)} unique requests; {len(results)}/48 logical trials',flush=True)
assert len(results)==48
dump('runtime.json',dict(model='Qwen/Qwen2.5-1.5B-Instruct',revision='989aa7980e4cf806f80c7fef2b1adb7bc71aa306',
                         files=receipt['files'],torch=torch.__version__,transformers=transformers.__version__,max_new_tokens=MAX_OUT,
                         unique_requests=len(keys),order_seed=SEED))
