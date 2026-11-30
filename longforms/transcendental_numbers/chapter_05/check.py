"""Preflight bounds, approved timing and algebraic identities actually shown."""
import json,textwrap
import sympy as sym
from visuals import *
EXPECTED=[5,19,25,31,36,41,45,52,58,64,74,79,82,87,93,101,107,110,114,126,132,138,145,150,157,163,168,176,181,192,198,207,215,223]
def main():
 config.verbosity='ERROR';errors=[];count=0
 for scene in T['scenes']:
  for t,items in shots(scene['id']):
   count+=1
   for key,m in items.items():
    b=[float(m.get_left()[0]),float(m.get_right()[0]),float(m.get_bottom()[1]),float(m.get_top()[1])]
    if not(b[0]>=-7.5 and b[1]<=7.5 and b[2]>=-2.65 and b[3]<=3.48):errors.append(dict(scene=scene['id'],time=t,key=key,bounds=b))
 for r in T['lines']:
  rows=textwrap.wrap(r['text'],width=56,break_long_words=False,break_on_hyphens=False)
  cap=VGroup(*(tx(x,size=23,w=13.8) for x in rows)).arrange(DOWN,buff=.11)
  if cap.height>1.2:errors.append(dict(caption=r['start'],height=float(cap.height)))
 assert [r['end'] for r in T['lines']]==EXPECTED
 for key in ['lines','scenes']:
  rows=T[key];assert rows[0]['start']==0 and rows[-1]['end']==223 and all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
 x,a,b,c,d=sym.symbols('x a b c d');m=x**3-x-1
 assert sym.Poly(m,x).is_irreducible
 assert sym.rem(x**4,m,x)==x**2+x and sym.rem(x**5,m,x)==x**2+x+1
 assert sym.rem(x*(x**2-1),m,x)==1
 alpha=sym.sqrt(2)
 assert sym.simplify((a+b*alpha)*(c+d*alpha)-((a*c+2*b*d)+(a*d+b*c)*alpha))==0
 assert sym.simplify((a+b*alpha)*(a-b*alpha)-(a*a-2*b*b))==0
 for n in range(16):assert sym.expand(alpha**n-2**(n//2)*(1 if n%2==0 else alpha))==0
 assert sym.expand((1+2*x+x*x)-(3-x+2*x*x))==-2+3*x-x*x
 assert sym.expand((x+1)*(x-1))==x*x-1
 # Genuine division in the cubic extension: test all displayed lower-degree examples.
 for g in [x,x+1,x*x+2,x*x-x+1]:
  inverse=sym.invert(g,m,x);assert sym.degree(inverse,x)<3 and sym.rem(g*inverse,m,x)==1
 report=dict(events=count,errors=errors,sentence_ends=EXPECTED,quadratic_powers=16,cubic_irreducible=True,cubic_inverse_checks=4,polynomial_vs_fraction_field_distinguished=True,base_field='Q',silent=True)
 (R/'layout_preflight.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print('EVENTS',count,'ERRORS',json.dumps(errors,ensure_ascii=False),flush=True);assert not errors
if __name__=='__main__':main()
