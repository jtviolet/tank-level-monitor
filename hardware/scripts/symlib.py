import sys,copy; sys.path.insert(0,'/home/claude/tools')
from sexpr import *
S='/usr/share/kicad/symbols/'
_cache={}
def lib(name):
    if name not in _cache: _cache[name]=loads(open(S+name+'.kicad_sym').read())
    return _cache[name]
def get_symbol(libname,sym):
    L=lib(libname)
    for s in find(L,'symbol'):
        if s[1]==sym:
            ext=find1(s,'extends')
            if ext:
                base=copy.deepcopy(get_symbol(libname,ext[1]))
                # rename base + units, override properties
                old=base[1]; base[1]=sym
                for u in find(base,'symbol'): u[1]=u[1].replace(old,sym,1)
                props={p[1]:p for p in find(s,'property')}
                for i,it in enumerate(base):
                    if isinstance(it,list) and it[0]=='property' and it[1] in props: base[i]=props[it[1]]
                return base
            return copy.deepcopy(s)
    raise KeyError(sym)
def pins(symdef):
    out=[]
    for u in find(symdef,'symbol'):
        unit=int(u[1].rsplit('_',2)[1])
        for p in find(u,'pin'):
            at=find1(p,'at'); out.append(dict(num=find1(p,'number')[1],name=find1(p,'name')[1],type=str(p[1]),x=float(at[1]),y=float(at[2]),ang=int(float(at[3])),len=float(find1(p,'length')[1]),unit=unit))
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        l,s=a.split(':'); d=get_symbol(l,s)
        print('##',a, 'fp=',[p[2] for p in find(d,'property') if p[1]=='Footprint'])
        print('  '+' | '.join('%s:%s(%g,%g,%d)%s'%(p['num'],p['name'],p['x'],p['y'],p['ang'],'' if p['unit']<2 else 'u%d'%p['unit']) for p in pins(d)))
