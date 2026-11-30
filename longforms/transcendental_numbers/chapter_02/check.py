"""Check event targets, subtitle bounds and the finite mathematical examples."""
import itertools,json,textwrap
from fractions import Fraction
from visuals import *
def main():
 config.verbosity='ERROR';errors=[];events=0
 for scene in T['scenes']:
  for t,items in shots(scene['id']):
   events+=1
   for key,mob in items.items():
    if isinstance(mob,str):continue
    b=[float(mob.get_left()[0]),float(mob.get_right()[0]),float(mob.get_bottom()[1]),float(mob.get_top()[1])]
    if not(b[0]>=-7.5 and b[1]<=7.5 and b[2]>=-2.65 and b[3]<=3.48):errors.append(dict(scene=scene['id'],time=t,key=key,bounds=b))
 for line in T['lines']:
  rows=textwrap.wrap(line['text'],width=56,break_long_words=False,break_on_hyphens=False)
  cap=VGroup(*(tx(x,size=23,w=13.8) for x in rows)).arrange(DOWN,buff=.11)
  if cap.height>1.2:errors.append(dict(caption=line['start'],height=float(cap.height)))
 assert len(T['lines'])==46 and T['lines'][0]['start']==0 and T['lines'][-1]['end']==268
 assert all(a['end']==b['start'] for a,b in zip(T['lines'],T['lines'][1:]))
 for n in [1,2,3]:
  tuples=set(itertools.product(range(-n,n+1),repeat=n+1));tuples.remove((0,)*(n+1));assert len(tuples)==(2*n+1)**(n+1)-1
  if n>1:assert {x+(0,) for x in previous}<=tuples
  previous=tuples
 assert DIAGONAL=='371057' and NEW=='112111'
 assert all(a!=b and b in '12' for a,b in zip(DIAGONAL,NEW))
 assert sum(Fraction(1,2**n) for n in range(1,21))==1-Fraction(1,2**20)
 assert Fraction(1,2)*12==6 and Fraction(1,3)*12==4 and Fraction(-1,4)*12==-3
 print('EVENTS',events,'ERRORS',json.dumps(errors,ensure_ascii=False),flush=True)
 (R/'layout_preflight.json').write_text(json.dumps(dict(events=events,errors=errors,finite_polynomial_counts=True,nested_stages=True,diagonal_digits=DIAGONAL,new_digits=NEW,geometric_series=True,sentence_end_times=[r['end'] for r in T['lines']]),ensure_ascii=False,indent=2),encoding='utf-8')
 assert not errors,errors
if __name__=='__main__':main()
