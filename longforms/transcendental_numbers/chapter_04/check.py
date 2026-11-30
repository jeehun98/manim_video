"""Layout, exact sentence times, rotation coordinates and equal-area scale."""
import json,textwrap
import sympy as sym
from visuals import *
def main():
 config.verbosity='ERROR';errors=[];events=0
 def audit(mob,scene,time,key):
  b=[float(mob.get_left()[0]),float(mob.get_right()[0]),float(mob.get_bottom()[1]),float(mob.get_top()[1])]
  if not(b[0]>=-7.5 and b[1]<=7.5 and b[2]>=-2.65 and b[3]<=3.48):errors.append(dict(scene=scene,time=time,key=key,bounds=b))
 for scene in T['scenes']:
  for t,items in shots(scene['id']):
   events+=1
   for key,mob in items.items():
    if not isinstance(mob,str):audit(mob,scene['id'],t,key)
 for line in T['lines']:
  rows=textwrap.wrap(line['text'],width=56,break_long_words=False,break_on_hyphens=False)
  cap=VGroup(*(tx(x,size=23,w=13.8) for x in rows)).arrange(DOWN,buff=.11)
  if cap.height>1.2:errors.append(dict(caption=line['start'],height=float(cap.height)))
 for theta in np.linspace(0,TAU,73):
  p=pointer(theta);audit(p,4,'rotation','pointer')
  z=np.exp(1j*theta);assert abs(z-(np.cos(theta)+1j*np.sin(theta)))<1e-12
  assert abs(abs(z)-1)<1e-12
 assert sym.simplify(sym.exp(sym.I*sym.pi)+1)==0 and sym.I**2+1==0
 assert sym.exp(0)==1
 shapes=area_pair();r=shapes[0].width/2;side=shapes[3].width;assert abs(np.pi*r*r-side*side)<1e-12
 a=np.array([-5.4,-.6]);c=a+[3.75,0];p=a+[1.25,1.25*np.sqrt(2)];assert abs(np.dot(a-p,c-p))<1e-12
 assert abs(1.772**2-np.pi)>.0016
 expected=[6,12,16,22,27,32,34,42,46,50,61,69,73,76,80,88,94,99,103,108,114,121,126,136,142,148,157,164,170]
 assert [r['end'] for r in T['lines']]==expected
 assert all(a['end']==b['start'] for a,b in zip(T['lines'],T['lines'][1:]))
 report=dict(events=events,errors=errors,unit_circle_samples=73,euler_identity=True,hermite_lindemann_used_as_known_theorem=True,zero_exception=True,equal_area_scale=True,semicircle_right_angle=True,approximation_not_exact=True,sentence_end_times=expected)
 (R/'layout_preflight.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print('EVENTS',events,'ERRORS',json.dumps(errors,ensure_ascii=False),flush=True)
 assert not errors,errors
if __name__=='__main__':main()
