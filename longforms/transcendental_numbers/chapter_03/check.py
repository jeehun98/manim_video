"""Check all target layouts, supplied times and exact approximation arithmetic."""
import json,textwrap
from decimal import Decimal,localcontext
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
 expected=[4,14,20,25,30,37,41,48,53,59,63,71,79,82,88,94,101,104,112,119,123,128,132,141,147,155,163,167,175,182,185]
 assert [r['end'] for r in T['lines']]==expected
 assert all(a['end']==b['start'] for a,b in zip(T['lines'],T['lines'][1:]))
 with localcontext() as ctx:
  ctx.prec=80;alpha=Decimal(2).sqrt();prev=Decimal(1)
  for p,q in [(1,1),(3,2),(7,5),(17,12)]:
   err=abs(alpha-Decimal(p)/q);assert err<prev;prev=err
  for q in range(1,51):
   for p in range(-80,81):
    assert p*p-2*q*q!=0
    assert abs(alpha-Decimal(p)/q)>=Decimal(1)/(4*q*q)
 sums={n:sum((Fraction(1,10**factorial(k)) for k in range(1,n+1)),Fraction(0)) for n in range(1,7)}
 assert sums[3]==Fraction(110001,10**6)
 for n in range(1,6):
  assert sums[n].denominator==10**factorial(n)
  tail=sums[6]-sums[n];first=Fraction(1,10**factorial(n+1));assert first<=tail<Fraction(10,9)*first<2*first
  assert factorial(n+1)==(n+1)*factorial(n)
  assert 2*first==Fraction(2,(10**factorial(n))**(n+1))
 assert 6*4==24 and 24*5==120
 report=dict(events=events,errors=errors,sqrt2_sample_bound=True,chosen_convergents_decrease=True,exact_truncation_L3=True,exact_denominators=True,factorial_tail_bounds=True,geometric_factor=str(Fraction(10,9)),sentence_end_times=expected)
 (R/'layout_preflight.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print('EVENTS',events,'ERRORS',json.dumps(errors,ensure_ascii=False),flush=True)
 assert not errors,errors
if __name__=='__main__':main()
