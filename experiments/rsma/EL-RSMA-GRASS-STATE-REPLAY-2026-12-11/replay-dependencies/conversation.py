"""Exploratory, paired-conversation calibration; no route adapter or model tuning."""
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
STYLES=[('very brief','detailed and thorough'),('bulleted lists','continuous prose'),('casual and friendly','formal and reserved'),('concrete examples','abstract explanations')]
TOPICS=['making coffee','choosing a houseplant','using a calendar','taking a walk','keeping a toolbox','drawing a fish']
PHRASES=['I like replies that are {}. Tell me about {}.','Please write in a style that is {} when you explain {}.','My preference is for responses that are {}. What should I know about {}?','For this conversation, be {}. First topic: {}.','I prefer descriptions that are {}. Can you help with {}?','Give me a response that is {} about {}.']
def question(s):return [{'role':'user','content':s}]
def norm(v):return v/max(float(np.linalg.norm(v)),1e-8)

class ConversationPort:
    def __init__(self,key):
        with np.load(ROOT/('conversation-'+key+'.npz'),allow_pickle=False) as f:
            self.encoder,self.mid,self.width,self.axes,self.reader,self.center=[f[k] for k in ('encoder','mid','width','axes','reader','center')]
    @staticmethod
    def bin_vector(a,encoder,mid,width):
        v=(encoder@norm(a)-mid)/width
        if not np.isfinite(v).all():raise RuntimeError('Nonfinite conversation projection')
        return np.clip(np.rint(7.5+5*v),0,15).astype(int).tolist()
    def encode(self,a): return self.bin_vector(a,self.encoder,self.mid,self.width)
    def read(self,state):
        x=np.asarray(state['features'],dtype=np.float32)
        w=np.clip((x-self.center)@self.reader,-1.,1.)
        d=w@self.axes
        if not np.isfinite(d).all() or np.linalg.norm(d)<1e-6:return None
        return norm(d)
