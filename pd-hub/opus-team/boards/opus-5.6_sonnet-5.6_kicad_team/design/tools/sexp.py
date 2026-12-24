"""Tiny s-expression reader/writer for KiCad files. Quoted strings become Q (str subclass)."""
import re
class Q(str): pass
_t=re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))',re.S)
def parse(s):
    st=[[]]; p=0; n=len(s)
    while p<n:
        m=_t.match(s,p)
        if not m: break
        p=m.end()
        if m[1]: st.append([])
        elif m[2]: x=st.pop(); st[-1].append(x)
        elif m[3] is not None: st[-1].append(Q(re.sub(r'\\(.)',lambda k:{'n':'\n','t':'\t'}.get(k[1],k[1]),m[3])))
        else: st[-1].append(m[4])
    return st[0][0]
def q(s): return '"'+str(s).replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def dump(x,ind=0):
    if isinstance(x,Q): return q(x)
    if not isinstance(x,list): return str(x)
    flat=all(not isinstance(i,list) for i in x)
    if flat: return '('+' '.join(dump(i) for i in x)+')'
    out='('; first=True; pad='\t'*(ind+1)
    for i in x:
        if isinstance(i,list): out+='\n'+pad+dump(i,ind+1)
        else: out+=('' if first else ' ')+dump(i)
        first=False
    return out+'\n'+'\t'*ind+')'
def find(x,k): 
    for i in x:
        if isinstance(i,list) and i and i[0]==k: return i
def findall(x,k): return [i for i in x if isinstance(i,list) and i and i[0]==k]
