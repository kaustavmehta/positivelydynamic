"""Walk the call graph of each k_* kernel in an objdump listing and classify every reachable
instruction: FP-hardware (SSE/x87/FMA), integer bit-manipulation, branches. Answers: does the
emulated posit arithmetic touch floating-point hardware anywhere (it should not, except where the
engine deliberately evaluates sqrt/exp in double), and is any FMA contraction present (must not be)."""
import re, sys, collections, json
txt = open(sys.argv[1]).read()
funcs = {}
for block in re.split(r'\n\n', txt):
    m = re.search(r'^[0-9a-f]+ <(.+)>:\n', block, re.M)
    if not m: continue
    lines = [l.split('\t', 2) for l in block.split('\n') if re.match(r'\s+[0-9a-f]+:\t', l)]
    funcs[m.group(1)] = [l[1].strip() if len(l) > 1 else '' for l in lines]
FP = re.compile(r'^(v?(add|sub|mul|div|sqrt|min|max|ucomi|comi)[sp][sd]|v?fn?m(add|sub)\d+[sp][sd]|cvt\w+|f(ld|st|mul|add|sub|div|sqrt|rndint|ist|ild|xch|ucom|comi|chs|abs)\w*)\b')
FMA = re.compile(r'^v?fn?m(add|sub)')
BIT = re.compile(r'^(lzcnt|bsr|tzcnt|bsf|popcnt|shl|shr|sar|shld|shrd|rol|ror|bt\w*)\b')
MUL = re.compile(r'^(imul|mul)\b')
BR = re.compile(r'^j[a-z]+\b')
CALL = re.compile(r'(?:call|jmp)\s+[0-9a-f]+\s+<(.+)>\s*$')
def reach(root):
    seen, st = set(), [root]
    while st:
        f = st.pop()
        if f in seen or f not in funcs: continue
        seen.add(f)
        for ins in funcs[f]:
            c = CALL.search(ins)
            if c: st.append(re.sub(r'(@plt|\+0x[0-9a-f]+)$', '', c.group(1)))
    return seen
out = {}
for k in sorted(f for f in funcs if f.startswith('k_')):
    R = reach(k); cnt = collections.Counter(); fpops = collections.Counter(); ext = set()
    for f in R:
        for ins in funcs[f]:
            op = ins.split()[0] if ins else ''
            cnt['insns'] += 1
            if FP.match(op): cnt['fp'] += 1; fpops[op] += 1
            if FMA.match(op): cnt['fma'] += 1
            if BIT.match(op): cnt['bitops'] += 1
            if MUL.match(op): cnt['intmul'] += 1
            if BR.match(op): cnt['branches'] += 1
            c = CALL.search(ins)
            if c:
                nm = re.sub(r'(@plt|\+0x[0-9a-f]+)$', '', c.group(1))
                if nm not in funcs: ext.add(nm.split('(')[0][:40])
    out[k] = dict(functions=len(R), **cnt, fp_ops=dict(fpops), external_calls=sorted(ext))
    print(f"{k:20s} fns={len(R):3d} insns={cnt['insns']:5d} fp={cnt['fp']:3d} fma={cnt['fma']} bitops={cnt['bitops']:4d} imul={cnt['intmul']:3d} br={cnt['branches']:4d} fp_ops={dict(fpops)} ext={sorted(ext)}")
json.dump(out, open('callgraph_summary.json', 'w'), indent=1)
