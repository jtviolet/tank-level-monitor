import re
class Sym(str): pass
class Raw(str): pass
_tok = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))')
def loads(text):
    stack=[[]]; pos=0; n=len(text)
    while pos<n:
        m=_tok.match(text,pos)
        if not m: break
        pos=m.end()
        if m.group(1): stack.append([])
        elif m.group(2):
            l=stack.pop(); stack[-1].append(l)
        elif m.group(3) is not None: stack[-1].append(m.group(3).replace('\\"','"').replace('\\\\','\\'))
        else: stack[-1].append(Sym(m.group(4)))
    return stack[0][0]
def q(s): return '"'+str(s).replace('\\','\\\\').replace('"','\\"')+'"'
def dumps(x,ind=0):
    if isinstance(x,list):
        if all(not isinstance(i,list) for i in x): return '('+' '.join(dumps(i) for i in x)+')'
        out='('+dumps(x[0])
        for i in x[1:]:
            if isinstance(i,list): out+='\n'+'  '*(ind+1)+dumps(i,ind+1)
            else: out+=' '+dumps(i)
        return out+'\n'+'  '*ind+')'
    if isinstance(x,Raw): return '"'+str(x)+'"'
    if isinstance(x,Sym): return str(x)
    if isinstance(x,str): return q(x)
    if isinstance(x,float): return ('%.4f'%x).rstrip('0').rstrip('.')
    return str(x)
def find(x,name): return [i for i in x if isinstance(i,list) and i and i[0]==name]
def find1(x,name):
    r=find(x,name); return r[0] if r else None
