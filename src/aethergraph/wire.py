"""Lossless JSON/browser representation for result integers beyond JS Number."""
from .errors import GraphError
SAFE=2**53-1
def escape(s):return str(s).replace("~","~0").replace("/","~1")
def encode_result(d):
    if "exact_integer_paths" in d:raise GraphError("reserved result field")
    paths=[]
    def visit(x,path):
        if type(x) is int and abs(x)>SAFE:
            paths.append(path);return str(x)
        if isinstance(x,list):return [visit(y,path+"/"+str(i)) for i,y in enumerate(x)]
        if isinstance(x,dict):return {k:visit(v,path+"/"+escape(k)) for k,v in x.items()}
        return x
    out=visit(d,"");out["exact_integer_paths"]=paths;return out
def decode_result(d):
    import copy
    out=copy.deepcopy(d);paths=out.pop("exact_integer_paths",[])
    if not isinstance(paths,list) or any(not isinstance(p,str) or not p.startswith("/") for p in paths) or len(set(paths))!=len(paths):raise GraphError("invalid exact integer paths")
    try:
        for path in paths:
            keys=[x.replace("~1","/").replace("~0","~") for x in path.split("/")[1:]]
            cur=out
            for key in keys[:-1]:cur=cur[int(key)] if isinstance(cur,list) else cur[key]
            key=int(keys[-1]) if isinstance(cur,list) else keys[-1];value=cur[key]
            if not isinstance(value,str) or str(int(value))!=value or abs(int(value))<=SAFE:raise GraphError("invalid encoded integer")
            cur[key]=int(value)
    except (KeyError,IndexError,TypeError,ValueError) as e:raise GraphError("invalid exact integer pointer") from e
    return out
