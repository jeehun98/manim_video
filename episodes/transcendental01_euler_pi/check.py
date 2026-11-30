"""Check portrait bounds, captions, exact times and changed mathematical claims."""
import sympy as sym
from visuals import *
ENDS=[6,12,14,21,29,35,40,47,49,56,59,62,68,74,80,83,87,91,98,105,112,117,125,131,133,139,149,155,161,173]
def main():
 config.verbosity='ERROR';errors=[];events=0;caps=[]
 for scene in T['scenes']:
  for t,items in shots(scene['id']):
   events+=1
   for key,m in items.items():
    if isinstance(m,str):continue
    b=bounds(m)
    if not valid(b):errors.append(dict(scene=scene['id'],time=t,key=key,bounds=b))
 for r in T['lines']:
  try:caps.append(dict(start=r['start'],bounds=bounds(caption(r['text']))))
  except AssertionError as e:errors.append(dict(caption=r['start'],error=str(e)))
 assert [r['end'] for r in T['lines']]==ENDS
 for key in ['lines','scenes']:
  rows=T[key];assert rows[0]['start']==0 and rows[-1]['end']==173 and all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
 for angle in np.linspace(0,TAU,73):
  assert np.isclose(abs(np.exp(1j*angle)),1)
  assert valid(bounds(base.pointer(angle,-.15,2.2,1.9)))
 assert sym.simplify(sym.sqrt(2)*sym.sqrt(3)-sym.sqrt(6))==0
 assert sym.sqrt(6)**2-6==0 and sym.I**2+1==0
 assert sym.simplify(sym.exp(sym.I*sym.pi)+1)==0 and sym.exp(0)==1
 report=dict(events=events,errors=errors,sentence_ends=ENDS,caption_bounds=caps,unit_circle_samples=73,closure_example=True,zero_exception=True,contrapositive_nonzero_condition=True,history_reference='Milne Fields and Galois Theory: Hermite 1873, Lindemann 1882; Euler 18th century',silent=True)
 (R/'layout_preflight.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('EVENTS',events,'ERRORS',json.dumps(errors,ensure_ascii=False),flush=True);assert not errors
if __name__=='__main__':main()
