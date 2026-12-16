"""Train actual noise regression, freeze it, generate using only network + new Gaussian noise."""
from pathlib import Path
import json,time,hashlib,copy
import numpy as np
import torch
from torch import nn
HERE=Path(__file__).resolve().parent
class NoisePredictor(nn.Module):
 def __init__(self):
  super().__init__();self.net=nn.Sequential(nn.Linear(3,64),nn.SiLU(),nn.Linear(64,64),nn.SiLU(),nn.Linear(64,64),nn.SiLU(),nn.Linear(64,2))
 def forward(self,x,r):return torch.sqrt(r)*x+torch.sqrt(1-r)*self.net(torch.cat([x,r],dim=1))
def statistics(x):
 left=x[:,0]<0
 return dict(n=len(x),left=float(left.mean()),mean=x.mean(0).tolist(),variance=x.var(0).tolist(),clusters=[dict(n=int(mask.sum()),mean=x[mask].mean(0).tolist(),std=x[mask].std(0).tolist()) for mask in [left,~left]])
def generate(model,initial,steps=500):
 # No original samples, mixture density, or analytic score are accessible here.
 x=initial.clone();h=(5-.005)/steps;trajectory=[x[:320].cpu().numpy().copy()]
 for i in range(steps):
  t=5-i*h
  def velocity(z,t):
   r=torch.full((len(z),1),1-np.exp(-2*t),device=z.device)
   return z-model(z,r)/torch.sqrt(r)
  v=velocity(x,t);mid=x+.5*h*v;x=x+h*velocity(mid,t-.5*h)
  trajectory.append(x[:320].cpu().numpy().copy())
 return x.cpu().numpy(),np.array(trajectory)
def main():
 started=time.time();torch.set_num_threads(4);torch.manual_seed(1010);np.random.seed(1010)
 device='cuda' if torch.cuda.is_available() else 'cpu';print('Training device',device,flush=True)
 rng=np.random.default_rng(1010);original=rng.normal(size=(24000,2)).astype('float32')*.6;original[:,0]+=np.where(rng.random(24000)<.3,-2.2,2.2)
 data=torch.tensor(original,device=device);model=NoisePredictor().to(device);ema=copy.deepcopy(model)
 optimizer=torch.optim.Adam(model.parameters(),lr=.001)
 scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(optimizer,10000,eta_min=.0001)
 logs=[]
 for step in range(10000):
  clean=data[torch.randint(len(data),(512,),device=device)]
  r=torch.rand((512,1),device=device)*.9998+.0001;epsilon=torch.randn_like(clean)
  noisy=torch.sqrt(1-r)*clean+torch.sqrt(r)*epsilon
  loss=(model(noisy,r)-epsilon).square().mean();optimizer.zero_grad(set_to_none=True);loss.backward();optimizer.step();scheduler.step()
  with torch.no_grad():
   for e,w in zip(ema.parameters(),model.parameters()):e.lerp_(w,.001 if step>1000 else .01)
  if (step+1)%1000==0:
   logs.append(dict(step=step+1,loss=float(loss.item())));print('update',step+1,'loss',round(loss.item(),5),flush=True)
 model=ema.eval()
 for parameter in model.parameters():parameter.requires_grad_(False)
 torch.save(model.cpu().state_dict(),HERE/'noise_predictor.pt');model=model.to(device)
 weights={}
 for i,layer in enumerate([layer for layer in model.net if isinstance(layer,nn.Linear)]):
  weights['w'+str(i)]=layer.weight.cpu().numpy();weights['b'+str(i)]=layer.bias.cpu().numpy()
 np.savez_compressed(HERE/'weights.npz',**weights)
 with torch.no_grad():
  initial=torch.tensor(np.random.default_rng(1011).normal(size=(6000,2)).astype('float32'),device=device)
  generated,trajectory=generate(model,initial)
  independent=torch.tensor(np.random.default_rng(1012).normal(size=(6000,2)).astype('float32'),device=device)
  second,_=generate(model,independent)
  valclean=data[torch.randint(len(data),(8192,),device=device)];r=torch.rand((8192,1),device=device)*.9998+.0001;eps=torch.randn_like(valclean);noisy=torch.sqrt(1-r)*valclean+torch.sqrt(r)*eps
  mse=float((model(noisy,r)-eps).square().mean().item())
  checkx=noisy[:100].cpu().numpy();checkr=r[:100].cpu().numpy();checkprediction=model(noisy[:100],r[:100]).cpu().numpy()
 np.savez_compressed(HERE/'generation.npz',original=original,initial=initial.cpu().numpy(),generated=generated,trajectory=trajectory,times=np.linspace(5,.005,501),second=second,checkx=checkx,checkr=checkr,checkprediction=checkprediction)
 report=dict(seed_training=1010,seed_generation=1011,seed_second=1012,device=device,updates=10000,batch=512,architecture=[3,64,64,64,2],activation='SiLU',parameter_count=sum(p.numel() for p in model.parameters()),residual='sqrt(r)*x + sqrt(1-r)*F(x,r)',ema=True,validation_noise_mse=mse,optimizer='Adam with cosine learning rate',source=statistics(original),generated=statistics(generated),second=statistics(second),T=5,t_min=.005,steps=500,solver='explicit midpoint',generation_inputs='fresh N(0,I) and frozen learned network only',elapsed_seconds=time.time()-started,training_log=logs)
 (HERE/'training_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
