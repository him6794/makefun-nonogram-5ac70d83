import os, sys
sys.setrecursionlimit(10000)
I=os.getenv('MAKEFUN_INPUT_DIR') or os.getenv('INPUT_DIR') or '/input'
O=os.getenv('MAKEFUN_OUTPUT_DIR') or os.getenv('OUTPUT_DIR') or '/output'
def placements(n, clues):
    if clues==[0]: return [0]
    # min_rest[ci] = cells needed after placing run ci (remaining runs + 1 gap each)
    suff=[0]*(len(clues)+1)
    for i in range(len(clues)-1,-1,-1): suff[i]=suff[i+1]+clues[i]
    res=[]
    def rec(pos, ci, mask):
        if ci==len(clues):
            res.append(mask); return
        run=clues[ci]
        min_rest=suff[ci+1]+(len(clues)-ci-1)
        for start in range(pos, n-run-min_rest+1):
            rec(start+run+1, ci+1, mask | (((1<<run)-1)<<start))
    rec(0,0,0)
    return res
_PL_CACHE={}
def _placements_cached(n, clues):
    key=(n, tuple(clues))
    v=_PL_CACHE.get(key)
    if v is None:
        v=placements(n, clues); _PL_CACHE[key]=v
    return v
def solve(R, C, row_clues, col_clues):
    row_pl=[_placements_cached(C, rc) for rc in row_clues]
    col_pl=[_placements_cached(R, cc) for cc in col_clues]
    FULL_R=(1<<C)-1; FULL_C=(1<<R)-1
    # grid[row] bitmask of filled cells; -1 unknown handled via separate masks
    filled=[0]*R; empty=[0]*R  # bit=1 known filled / known empty
    col_kf=[0]*C; col_ke=[0]*C  # incremental column known masks
    _row_am={}; _col_am={}  # (line, known-mask) -> (allbits,maybits) or None, persistent across search nodes
    _RK=1<<(2*C); _CK=1<<(2*R)
    def line_ok(pl, known_f, known_e):
        return (pl & known_f)==known_f and (pl & known_e)==0
    def propagate():
        row_seen=[None]*R
        # Only rebuild columns whose known bits actually changed since the
        # last column pass (tracked via the row-change bits), instead of
        # scanning all C columns every iteration.
        pending=set(range(C))
        pending_rows=set(range(R))
        changed=True
        while changed:
            changed=False
            for r in list(pending_rows):
                pending_rows.discard(r)
                fr=filled[r]; er=empty[r]
                _k=fr<<C|er
                if row_seen[r]==_k: continue
                row_seen[r]=_k
                _k2=r*_RK+_k
                if _k2 in _row_am:
                    _v=_row_am[_k2]
                    if _v is None: return False
                    allbits, maybits = _v; nfound=2
                else:
                  allbits=None; maybits=0; nfound=0; rp=row_pl[r]
                  for p in rp:
                      if (p & fr)==fr and (p & er)==0:
                          nfound+=1
                          if allbits is None: allbits=p; maybits=p
                          else:
                              allbits&=p; maybits|=p
                              if allbits==0 and maybits==FULL_R: break
                              if (allbits & ~fr)==0 and ((~maybits & FULL_R) & ~er)==0: break
                  _row_am[_k2]=(allbits, maybits) if nfound else None
                if not nfound: return False
                if nfound==1: maybits=allbits
                new_f=allbits & ~fr; new_e=(~maybits & FULL_R) & ~er
                if new_f or new_e:
                    filled[r]|=new_f; empty[r]|=new_e; changed=True
                    m=new_f|new_e
                    while m:
                        b=m & -m; c=b.bit_length()-1; pending.add(c); m^=b
                        if new_f & b: col_kf[c]|=1<<r
                        if new_e & b: col_ke[c]|=1<<r
            while pending:
                c=pending.pop()
                kf=col_kf[c]; ke=col_ke[c]; cp=col_pl[c]
                _ck=kf<<R|ke
                _ck2=c*_CK+_ck
                if _ck2 in _col_am:
                    _v=_col_am[_ck2]
                    if _v is None: return False
                    allbits, maybits = _v; nfound=2
                else:
                  allbits=None; maybits=0; nfound=0
                  for p in cp:
                      if (p & kf)==kf and (p & ke)==0:
                          nfound+=1
                          if allbits is None: allbits=p; maybits=p
                          else:
                              allbits&=p; maybits|=p
                              if allbits==0 and maybits==FULL_C: break
                              if (allbits & ~kf)==0 and ((~maybits & FULL_C) & ~ke)==0: break
                  _col_am[_ck2]=(allbits, maybits) if nfound else None
                if not nfound: return False
                if nfound==1: maybits=allbits
                nf=allbits & ~col_kf[c]; ne=(~maybits & FULL_C) & ~col_ke[c]
                if nf or ne:
                    col_kf[c]|=nf; col_ke[c]|=ne; changed=True; pending.add(c)
                    m=nf|ne
                    while m:
                        b=m & -m; r=b.bit_length()-1; m^=b
                        if nf & b: filled[r]|=1<<c
                        else: empty[r]|=1<<c
                        pending_rows.add(r)
        return True
    def search():
        if not propagate(): return False
        # pick line with fewest candidates
        best=None; best_cands=None
        for r in range(R):
            lim=len(best_cands) if best_cands is not None else 1<<30
            cnt=0; rp=row_pl[r]; fr=filled[r]; er=empty[r]
            for p in rp:
                if (p & fr)==fr and (p & er)==0:
                    cnt+=1
                    if cnt>=lim: break
            if cnt>1 and cnt<lim:
                best=('r',r)
                best_cands=[p for p in rp if (p & fr)==fr and (p & er)==0]
                if len(best_cands)==2: break  # fewest possible >1; no better line exists
        if best is None:
            for c in range(C):
                lim=len(best_cands) if best_cands is not None else 1<<30
                cnt=0
                for p in col_pl[c]:
                    if (p & col_kf[c])==col_kf[c] and (p & col_ke[c])==0:
                        cnt+=1
                        if cnt>=lim: break
                if cnt>1 and cnt<lim:
                    best=('c',c)
                    best_cands=[p for p in col_pl[c] if (p & col_kf[c])==col_kf[c] and (p & col_ke[c])==0]
                    if len(best_cands)==2: break
        if best is None: return True  # fully determined
        sf=filled[:]; se=empty[:]; scf=col_kf[:]; sce=col_ke[:]
        for p in best_cands:
            filled[:]=sf; empty[:]=se; col_kf[:]=scf; col_ke[:]=sce
            if best[0]=='r':
                r=best[1]
                filled[r]=p; empty[r]=FULL_R & ~p
                m=p
                while m:
                    b=m & -m; col_kf[b.bit_length()-1]|=1<<r; m^=b
                m=FULL_R & ~p
                while m:
                    b=m & -m; col_ke[b.bit_length()-1]|=1<<r; m^=b
            else:
                c=best[1]
                m=p
                while m:
                    b=m & -m; r=b.bit_length()-1; filled[r]|=1<<c; col_kf[c]|=1<<r; m^=b
                m=FULL_C & ~p
                while m:
                    b=m & -m; r=b.bit_length()-1; empty[r]|=1<<c; col_ke[c]|=1<<r; m^=b
            if search(): return True
        filled[:]=sf; empty[:]=se; col_kf[:]=scf; col_ke[:]=sce
        return False
    search()
    return [''.join('#' if (filled[r]>>c)&1 else '.' for c in range(C)) for r in range(R)]
os.makedirs(O,exist_ok=True)
for f in sorted(os.listdir(I)):
    if not f.endswith('.in'): continue
    lines=open(I+'/'+f).read().splitlines()
    R,C=map(int,lines[0].split())
    row_clues=[]
    for ln in lines[1:1+R]:
        row_clues.append([int(x) for x in ln.split()] if ln.strip()!='0' else [0])
    col_clues=[]
    for ln in lines[1+R:1+R+C]:
        col_clues.append([int(x) for x in ln.split()] if ln.strip()!='0' else [0])
    out=solve(R,C,row_clues,col_clues)
    open(O+'/'+f[:-3]+'.out','w').write('\n'.join(out)+'\n')
