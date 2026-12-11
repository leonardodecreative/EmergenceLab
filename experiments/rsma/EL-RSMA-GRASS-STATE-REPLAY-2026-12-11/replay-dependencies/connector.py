"""Host port. Capture and bounded write-back happen at a real decoder block."""
from typing import Protocol
from pathlib import Path
import gc, json, time
import mlx.core as mx
import mlx.nn as nn
import numpy as np
from mlx_lm import load, stream_generate
from mlx_lm.models.cache import make_prompt_cache

ROOT=Path(__file__).resolve().parent
CATALOG=json.loads((ROOT/'models.json').read_text())
NAMES={'qwen':'Qwen 2.5 · 1.5B','smol':'SmolLM2 · 1.7B'}
SYSTEM='You are a helpful conversational assistant. Respond directly and naturally.'

class HostConnector(Protocol):
    def tokens(self, messages): ...
    def forward(self, tokens, direction=None, gain=0.): ...
    def stream(self, tokens, max_tokens, capture=False, direction=None, gain=0.): ...

class Tap(nn.Module):
    def __init__(self, block, state): 
        super().__init__(); self.block=block; self._tap=state
    @property
    def use_sliding(self): return getattr(self.block,"use_sliding",False)
    def __call__(self,*args,**kwargs):
        out=self.block(*args,**kwargs); s=self._tap
        if not s.get('armed'):return out
        # Ignore prefill chunks and decode positions, fire once on the prompt boundary.
        length=out.shape[1]; s['left']-=length
        if s['left']!=0:
            if s['left']<0:raise RuntimeError('Prompt boundary was skipped')
            return out
        s['armed']=False
        h=out[:,-1:,:]; s['before']=h
        if s['direction'] is None or not s['gain']: return out
        direction=mx.array(s['direction'],dtype=mx.float32)[None,None,:]
        base=h.astype(mx.float32); budget=mx.linalg.norm(base,axis=-1,keepdims=True)*s['gain']
        landed=(base+direction*budget*.995).astype(out.dtype)
        s['after']=landed; s['budget']=budget
        return mx.concatenate((out[:,:-1,:],landed),axis=1)

class MLXHost:
    def __init__(self,key):
        self.key=key; row=CATALOG[key]; self.info=row
        self.model,self.tok=load(row['path'],lazy=False)
        self.layers=self.model.model.layers
        self.layer=int(len(self.layers)*.72); self.tap={}
        self.layers[self.layer]=Tap(self.layers[self.layer],self.tap)
    def tokens(self,messages):
        if not messages or messages[0]['role']!='system':
            messages=[{'role':'system','content':SYSTEM}]+messages
        ids=self.tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True)
        if hasattr(ids,'input_ids'): ids=ids.input_ids
        return list(ids)
    def arm(self,ids,capture,direction,gain):
        self.tap.clear()
        if capture:
            if direction is not None:
                direction=np.asarray(direction,dtype=np.float32)
                n=np.linalg.norm(direction)
                if not np.isfinite(n) or n<=0 or not 0<=gain<=.12: raise ValueError('Invalid write-back direction or gain')
                direction=direction/n
            self.tap.update(armed=True,left=len(ids),direction=direction,gain=gain)
    def capture(self):
        if 'before' not in self.tap:raise RuntimeError('Missing decoder block capture')
        a=np.asarray(self.tap['before'].astype(mx.float32)).reshape(-1)
        if not np.isfinite(a).all():raise RuntimeError('Nonfinite activation')
        meta={'landed':0.,'budget':0.}
        if 'after' in self.tap:
            b=np.asarray(self.tap['after'].astype(mx.float32)).reshape(-1)
            landed=float(np.linalg.norm(b-a)); budget=float(np.asarray(self.tap['budget']).reshape(-1)[0])
            if not 0 < landed <= budget:raise RuntimeError('Write-back exceeded the bounded residual budget')
            meta.update(landed=landed,budget=budget)
        return a,meta
    def forward(self,tokens,direction=None,gain=0.):
        self.arm(tokens,True,direction,gain)
        try:
            logits=self.model(mx.array([tokens]))[0,-1].astype(mx.float32)
            mx.eval(logits); return np.asarray(logits),*self.capture()
        finally: self.tap.clear()
    def stream(self,tokens,max_tokens,capture=False,direction=None,gain=0.):
        self.arm(tokens,capture,direction,gain)
        g=stream_generate(self.model,self.tok,prompt=tokens,max_tokens=max_tokens,prompt_cache=make_prompt_cache(self.model))
        try:
            for response in g:yield response
        finally:
            g.close();self.tap.pop('armed',None)

def release(host):
    del host; gc.collect(); mx.clear_cache()
