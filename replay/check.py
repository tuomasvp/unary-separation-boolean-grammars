#!/usr/bin/env python3
"""Finite adversarial checks for the delayed-split proof. No third-party packages.

The reference table uses individual splits.  The replay uses integer products,
independent recomputation of earlier blocks and actual packed pending masks.
The reference table and the active stack are used as test oracles only.
"""
import argparse
import collections
import itertools
import random
import sys

stats = collections.Counter()

def direct(n, d, pairs, first, rule):
    x = [0, first]
    raw = [0, 0]
    width = {}
    for z in range(2, n+1):
        m = 0
        for i in range(1, z):
            j = z-i
            for p, (a, b) in enumerate(pairs):
                if (x[i] >> a) & (x[j] >> b) & 1:
                    m |= 1 << p
                    width[p, z] = max(width.get((p, z), 0), min(i, j))
        raw.append(m)
        x.append(rule[m])
    return x, raw, width

def encode(mask, size, q):
    # A flag for each group followed by q bits for each occupied group.
    assert 0 <= mask < 1<<size
    occupied = word = bits = 0
    for _ in range(0, size, q):
        val = mask & ((1<<q)-1)
        if val:
            word |= (1 | (val<<1)) << bits
            bits += q
            occupied += 1
        mask >>= q
        bits += 1
    assert bits <= (size+q-1)//q + q*occupied
    return (word, bits)

def decode(packed, size, q):
    word, bits = packed
    out = 0
    for i in range(0, size, q):
        yes = word & 1
        word >>= 1
        bits -= 1
        if yes:
            out |= (word & ((1<<q)-1)) << i
            bits -= q
            word >>= q
    assert bits == 0 and word == 0 and out < 1<<size
    return out

def conv(a, b):
    # Ordinary bit convolution with Boolean threshold and a strict carry guard.
    bits = min(len(a),len(b)).bit_length()
    mul = sum(x << (bits*i) for i,x in enumerate(a))*sum(y << (bits*j) for j,y in enumerate(b))
    return [(mul >> (bits*i)) & ((1<<bits)-1) != 0 for i in range(len(a)+len(b)-1)]

def pair_product(a, b, pairs):
    out = [0]*(len(a)+len(b)-1)
    for p,(i,j) in enumerate(pairs):
        c = conv([(x>>i)&1 for x in a], [(y>>j)&1 for y in b])
        for k,bit in enumerate(c):
            out[k] |= int(bit)<<p
    return out

def add_segment(dest, product, offset):
    for i in range(max(-offset,0),min(len(product), len(dest)-offset)):
        dest[i+offset] |= product[i]

def solve(x, base, left, right, answers, prior, pairs, first, rule):
    # Local divide and conquer in a block outside the global prefix.
    if right-left == 1:
        z = base + left
        x[left] = 0 if z == 0 else first if z == 1 else rule[answers[left]]
        return
    mid = (left+right)//2
    solve(x, base, left, mid, answers, prior, pairs, first, rule)
    # A summand in the completed left half and its partner in the known prefix.
    lag = prior[:right-left]
    f = pair_product(x[left:mid], lag, pairs)
    g = pair_product(lag, x[left:mid], pairs)
    for i in range(mid,right):
        answers[i] |= f[i-left] | g[i-left]
    solve(x, base, mid, right, answers, prior, pairs, first, rule)

def prefix(n,pairs,first,rule):
    values, raw = [0,first], [0,0]
    while len(values)<n:
        h = len(values)
        m = min(h,n-h)
        answers, x = [0]*m,[0]*m
        add_segment(answers,pair_product(values,values,pairs),-h)
        solve(x,h,0,m,answers,values,pairs,first,rule)
        values.extend(x)
        raw.extend(answers)
    return values,raw

def test_case(n,L,K,q,d,pairs,first,rule):
    assert L>=1 and K>=2 and n>=K*L
    last = n//L
    H = K*L
    end = (last+1)*L-1
    ref, truth, width = direct(end,d,pairs,first,rule)
    pref, prefraw = prefix(H,pairs,first,rule)
    assert pref==ref[:H] and prefraw==truth[:H]
    r = len(pairs)
    group = L*r
    full = (1<<group)-1
    band = {(p,z) for (p,z),h in width.items() if L<=h<2*H}
    active = []
    def block(b):
        stats['block calls'] += 1
        if b<K:
            return pref[b*L:(b+1)*L]
        def long(c,D):
            # All earlier blocks must be obtained by real recursive calls.
            answer = [0]*L
            for carry in (0,1):
                for i in range(D,c-carry-D+1):
                    j = c-carry-i
                    assert D<=min(i,j) and max(i,j)<=current-K
                    u = block(i)
                    v = block(j)
                    add_segment(answer,pair_product(u,v,pairs),-carry*L)
            for k,mask in enumerate(answer):
                z = c*L+k
                assert mask == sum((width.get((p,z),0)>=D*L)<<p for p in range(r))
            return answer
        queue = {c:encode(0,group,q) for c in range(1,min(K,b)+1)}
        prev = None
        active.append((0,queue))
        stats['max stack depth'] = max(stats['max stack depth'],len(active))
        for current in range(b+1):
            active[-1] = (current,queue)
            assert all(active[j][0]-active[j+1][0]>=K for j in range(len(active)-1))
            now = decode(queue.pop(current,encode(0,group,q)),group,q) if current else 0
            if current<K:
                x = pref[current*L:(current+1)*L]
            else:
                answers = long(current,K)
                for k in range(L):
                    answers[k] |= (now>>(r*k)) & ((1<<r)-1)
                # Cross the left edge with the immediately preceding block.
                add_segment(answers,pair_product(prev,pref[:L],pairs),-L)
                add_segment(answers,pair_product(pref[:L],prev,pairs),-L)
                x = [0]*L
                solve(x,current*L,0,L,answers,pref,pairs,first,rule)
                assert answers==truth[current*L:(current+1)*L]
                assert x==ref[current*L:(current+1)*L]
                stats['checked raw columns'] += L
            if current==b:
                break
            if current:
                for c in range(current+1,min(b,current+K)+1):
                    a = [0]*L
                    for carry in (0,1):
                        j = c-current-carry
                        if 1<=j<K:
                            v = pref[j*L:(j+1)*L]
                            add_segment(a,pair_product(x,v,pairs),-carry*L)
                            add_segment(a,pair_product(v,x,pairs),-carry*L)
                    if not any(a):
                        continue
                    mask = long(c,2*K)
                    m = decode(queue.get(c,encode(0,group,q)),group,q)
                    for k,u in enumerate(a):
                        stats['suppressed hits'] += (u & mask[k]).bit_count()
                        stats['unmasked hits before deduplication'] += (u & ~mask[k]).bit_count()
                        m |= (u & ~mask[k])<<(k*r)
                    assert 0<=m<=full
                    queue[c]=encode(m,group,q)
                    assert decode(queue[c],group,q)==m
            seen = collections.Counter()
            totalbits = 0
            for t,queued in active:
                for c,code in queued.items():
                    assert t<=c<=t+K
                    totalbits += code[1]
                    m = decode(code,group,q)
                    while m:
                        bit = (m & -m).bit_length()-1
                        cell = bit%r,c*L+bit//r
                        assert cell in band
                        seen[cell] += 1
                        assert seen[cell] <= 2
                        m &= m-1
            assert totalbits<=len(active)*(K+1)*((group+q-1)//q)+2*q*len(band)
            stats['peak simultaneous copies of one entry'] = max(stats['peak simultaneous copies of one entry'],max(seen.values(), default=0))
            prev = x
        active.pop()
        return x
    assert block(last)==ref[last*L:(last+1)*L]
    stats['complete engine runs']+=1

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--trials',type=int,default=300)
    parser.add_argument('--seed',type=int,default=20261226)
    args=parser.parse_args()
    if not __debug__:
        sys.exit('Python assertions must be enabled')
    rng=random.Random(args.seed)
    for size in range(1,13):
        for q in (1,2,3,7,13):
            for m in range(1<<size):
                assert decode(encode(m,size,q),size,q)==m
                stats['mask round trips']+=1
    for length in range(1,8):
        for a,b in itertools.product(itertools.product([0,1],repeat=length),repeat=2):
            assert conv(a,b)==[any(a[i]*b[s-i] for i in range(length) if 0<=s-i<length) for s in range(2*length-1)]
            stats['convolution pairs']+=1
    for first in range(4):
        for table in itertools.product(range(4),repeat=4):
            test_case(16, 2, 2, 3, 2, [(0,1),(1,1)], first, table)
    for t in range(args.trials):
        d = rng.randint(1,5)
        pairs = rng.sample(list(itertools.product(range(d),repeat=2)), min(d*d,rng.randint(1,8)))
        table = [rng.randrange(1<<d) for _ in range(1<<len(pairs))]
        K = rng.randint(2,5)
        L = rng.randint(1,13)
        n = L*rng.randint(2*K+1, 3*K+2)+rng.randrange(L)
        test_case(n,L,K,rng.randint(1,13),d,pairs,rng.randrange(1<<d),table)
    # Deliberately dense and periodic examples.
    for u in range(2,6):
        test_case(13*u+1,u,3,3,2,[(0,1),(0,0)],3,[3]*4)
    for i in range(1,21):
        test_case(29,3,2,4,3,[(0,0),(0,2),(1,2)],i%8,[(x+i)%8 for x in range(8)])
    print('PASS   seed',args.seed,' random trials',args.trials)
    for key in sorted(stats):
        print(f'{key:<44}{stats[key]:12,d}')
if __name__=='__main__':
    main()
