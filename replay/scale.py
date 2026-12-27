#!/usr/bin/env python3
"""Independent finite tests of the counting and dependency inequalities."""
from itertools import product

def main():
    if not __debug__:
        raise SystemExit('Python assertions must be enabled')
    all_widths = 0
    scales = 0
    targets = 0
    too_close = 0
    # Exhaust every possible witness width, including zero, in rounded toy grids.
    # This check uses arbitrary J and K satisfying the disjoint-band argument.
    for K,J in product(range(2,7),range(1,4)):
        B=[K*K*(4*K)**j for j in range(J)]
        for n in (2*B[-1], 2*B[-1]+1,3*B[-1]-1,5*B[-1]+3):
            bands=[(n//b,2*K*(n//b)) for b in B]
            assert all(i>0 and i<j<=n for i,j in bands)
            for w in range(n+1):
                assert sum(i<=w<j for i,j in bands)<=1
                all_widths+=1
            scales+=1
    # Enumerate target carries explicitly, not via a convolution.
    for K,L in product(range(2,8),range(1,10)):
        H=K*L
        for b in range(1,5*K+2):
            for i,j in product(range(b*L,(b+1)*L),range(L,H)):
                z=i+j
                c=z//L
                assert b+1<=c<=b+K
                assert b+j//L in (c-1,c)
                # Largest possible source in the suppressor and the target.
                assert (z-2*H)//L<=b-K
                assert (z-H)//L<=c-K
                if z>=2*H and (z-H)//L>b-K:
                    too_close+=1
                targets+=1
    assert too_close
    # Explicit non-decreasing dependency if the suppressor uses just H.
    K,L=2,3
    H=K*L
    b,i,j=3,11,5
    z=i+j
    assert (z-H)//L==b and z-H>=H
    assert z-2*H<2*H
    print('PASS   rounded scales, carries and negative control')
    print('rounded grids',scales)
    print('width checks',all_widths)
    print('source and lag pairs',targets)
    print('pairs losing the K-block retreat with threshold H',too_close)
    print('self-dependency example at H: source 11 + 5 = target 16, far 10 + 6 = 16, both 11 and 10 in block 3')
if __name__=='__main__':
    main()
