"""Bounded US-03 path models and DART-style concrete prefix reversal.

Adapted from the reference mini_concolic.py design. A local LINE watcher
observes the real continue edges without replacing coverage.py tracing.
"""
from collections import deque
import inspect
import sys
import z3
from terminal.asset_manager import all_assets,page_size
from wkpk1.test.discovery import A,B,C,ALL,service


def partition(case,name,variables,domain,paths,observe,concolic):
    """Prove a finite guard partition, then enumerate or negate observed paths."""
    def solve(constraints):
        solver=z3.Solver()
        solver.add(*domain,*constraints)
        result=solver.check()
        case.assertNotEqual(result,z3.unknown)
        if result==z3.unsat:
            return "unsat",None
        model=solver.model()
        return "sat",[model.eval(v,model_completion=True).as_long() for v in variables]

    guards=[z3.And(*path) for path in paths]
    status,_=solve([z3.Not(z3.PbEq([(g,1) for g in guards],1))])
    case.assertEqual(status,"unsat")
    case.trace.append(dict(model=name,check="outside or overlapping model leaves",result=status))
    work=deque()
    if concolic:
        work.append(([0]*len(variables),"seed"))
    else:
        for index,path in enumerate(paths):
            result,values=solve(path)
            case.assertEqual(result,"sat")
            work.append((values,f"leaf {index+1}"))
    seen=set()
    while work:
        values,origin=work.popleft()
        actual,expected,observed=observe(*values)
        case.assertEqual(observed,expected)
        frozen=[var==value for var,value in zip(variables,values)]
        case.assertEqual(solve(frozen+actual)[0],"sat")
        signature=tuple(map(str,actual))
        if signature in seen:
            continue
        seen.add(signature)
        entry=dict(model=name,iteration=len(seen),origin=origin,inputs=dict(zip(map(str,variables),values)),
                   conditions=signature,result="sat",expected=expected,observed=observed,flips=[])
        case.trace.append(entry)
        if concolic:
            for i in reversed(range(len(actual))):
                prefix=actual[:i]+[z3.Not(actual[i])]
                status,next_values=solve(prefix)
                entry["flips"].append(dict(negated=str(actual[i]),prefix=list(map(str,prefix)),
                                             status=status,solution=next_values))
                if next_values is not None:
                    work.append((next_values,f"{len(seen)} flip {i+1}"))
    case.assertEqual(seen,{tuple(map(str,p)) for p in paths})


def filter_paths(case,concolic):
    choices=dict(asset_id=(A,B),category=("Hardware","Software"),status=("AVAILABLE","Lost"),
                 location=("north","south"),manufacturer=("Dell","HP"),model=("lat","pro"),
                 search=("N-10","zzz"))
    variables=z3.Ints(" ".join(choices))
    match=[v==0 for v in variables]
    paths=[match[:i]+[z3.Not(predicate)] for i,predicate in enumerate(match)]+[match]
    source,start=inspect.getsourcelines(service.search_assets)
    reject=[start+i for i,line in enumerate(source) if line.strip()=="continue"]
    append=next(start+i for i,line in enumerate(source) if "matches.append(" in line)
    case.assertEqual(len(reject),len(variables))
    def observe(*values):
        params={name:pair[value] for (name,pair),value in zip(choices.items(),values)}
        lines=[]
        mon=sys.monitoring
        tool=next(t for t in range(5,0,-1) if mon.get_tool(t) is None)
        code=service.search_assets.__code__
        mon.use_tool_id(tool,"US03 search")
        try:
            mon.register_callback(tool,mon.events.LINE,lambda _,line:lines.append(line))
            mon.set_local_events(tool,code,mon.events.LINE)
            found,total=service.search_assets(**params)
        finally:
            mon.set_local_events(tool,code,0)
            mon.register_callback(tool,mon.events.LINE,None)
            mon.free_tool_id(tool)
        edge,=[line for line in lines if line in reject or line==append]
        actual=match if edge==append else match[:reject.index(edge)]+[z3.Not(match[reject.index(edge)])]
        expected=[] if any(values) else [A]
        case.assertEqual(total,len(expected))
        case.query(params,expected)
        case.trace.append(dict(model="filters",params=params,executed_lines=lines,exit_line=edge))
        return actual,expected,[row["asset_id"] for row in found]
    partition(case,"filters",variables,[z3.Or(v==0,v==1) for v in variables],paths,observe,concolic)


def inventory_paths(case,concolic):
    selector=z3.Int("selector")
    choices=[(A,"Atlas"),("HW-MISSING",None),(C,"Code"),("SW-MISSING",None),("BAD",None)]
    hw=selector<2
    sw=selector<4
    exists=z3.Or(selector==0,selector==2)
    lookup=[[hw,exists],[hw,z3.Not(exists)],[z3.Not(hw),sw,exists],
            [z3.Not(hw),sw,z3.Not(exists)],[z3.Not(hw),z3.Not(sw)]]
    def detail(index):
        key,title=choices[index]
        record=service.get_asset(key)
        case.detail(key,title)
        prefix=[hw] if key.startswith("HW-") else [z3.Not(hw),sw if key.startswith("SW-") else z3.Not(sw)]
        if key.startswith(("HW-","SW-")):
            prefix.append(exists if record else z3.Not(exists))
        return prefix,title,record["title"] if record else None
    partition(case,"lookup",[selector],[selector>=0,selector<5],lookup,detail,concolic)

    hardware=selector==0
    software=selector==1
    paths=[[hardware],[z3.Not(hardware),software],[z3.Not(hardware),z3.Not(software)]]
    def listing(index):
        category=["Hardware","Software",None][index]
        expected=[[A,B],[C],ALL][index]
        found=sorted(r["asset_id"] for r in service.list_assets(category))
        if found==ALL:
            case.assertEqual([r["asset_id"] for r in all_assets()],ALL)
            case.assertIn("3 record(s)",case.terminal("3"))
        case.query({"category":category} if category else {},expected)
        guard=[hardware] if C not in found else [z3.Not(hardware),software if A not in found else z3.Not(software)]
        return guard,expected,found
    partition(case,"listing",[selector],[selector>=0,selector<3],paths,listing,concolic)

    limit,offset=z3.Ints("limit offset")
    low,high,inside=limit>=1,limit<=100,offset<3
    guards=[[z3.Not(low)],[low,z3.Not(high)],[low,high,inside],[low,high,z3.Not(inside)]]
    def page(size,start):
        params=dict(limit=size,offset=start)
        try:
            page_size(str(size))
        except ValueError:
            case.query(params,[],422)
            return ([z3.Not(low)] if size<1 else [low,z3.Not(high)]),422,422
        case.query(params,ALL)
        found,total=service.search_assets(**params)
        case.assertEqual(total,3)
        return [low,high,inside if found else z3.Not(inside)],ALL[start:start+size],[r["asset_id"] for r in found]
    partition(case,"pagination",[limit,offset],[limit>=0,limit<=101,offset>=0,offset<=4],guards,page,concolic)
