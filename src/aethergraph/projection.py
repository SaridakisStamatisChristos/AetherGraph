"""Explicit, auditable simple projections. Never silently combine unlike roles."""
from .model import GraphSpec,numeric,digest
from .errors import GraphError

def project_simple(graph,field,reducer,drop_loops=False):
    if not graph.multi:raise GraphError("projection requires multigraph")
    role={"min_cost":"cost","sum_capacity":"capacity","sum_strength":"strength"}.get(reducer)
    if role is None:raise GraphError("explicit supported reducer required")
    values=numeric(graph,field,role)
    if reducer!="min_cost" and any(v<0 for v in values.values()):raise GraphError("nonnegative aggregation required")
    d=graph.to_dict();groups={};dropped=[]
    for e in d["edges"]:
        u,v=e["source"],e["target"]
        if u==v:
            if not drop_loops:raise GraphError("loop removal must be authorized")
            dropped.append(e["id"]);continue
        groups.setdefault((u,v),[]).append(e["id"])
    edges=[];mapping={}
    for (u,v),ids in sorted(groups.items()):
        selected=min(ids,key=lambda i:(values[i],i))
        i=selected if reducer=="min_cost" else "projection-"+digest([u,v,ids])[:32]
        value=values[selected] if reducer=="min_cost" else sum(values[x] for x in ids)
        edges.append(dict(id=i,source=u,target=v,attributes={field:value}))
        mapping[i]={"original_edges":ids,"selected_original":selected if reducer=="min_cost" else None}
    # Preserve node attributes, but drop edge attributes other than the chosen field.
    d["kind"]=d["kind"].replace("_multi","_simple")
    d["edges"]=edges
    d["provenance"]={"origin":"derived_projection","original_graph_hash":graph.hash,"reducer":reducer,"field":field,"dropped_loops":dropped,"discarded_edge_fields":sorted(set(d["attribute_schema"])-{field}),"mapping_hash":digest(mapping)}
    projected=GraphSpec(d)
    return projected,dict(original_hash=graph.hash,view_hash=projected.hash,mapping=mapping,dropped_loops=dropped,reducer=reducer,field=field)
