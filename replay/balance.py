#!/usr/bin/env python3
"""Check the deterministic sign balancing and dyadic restart proof, exactly.

The finite list grows in an accelerated schedule. This is a test of the
prediction lemma, not output of the asymptotic interpreter in the paper.
"""
import collections
import itertools
import math
import random

def transition(spec, state, inputs, sign=0):
    # A two-stage Mealy predictor. State updates see the realized bit.
    signals, table, count = spec
    key = 0
    for i in signals:
        key = 2*key + inputs[i]
    triple = table[state*(1<<len(signals))+key]
    return triple[0] if not sign else triple[1 if sign==-1 else 2]

def fixtures():
    randomizer = random.Random(20261226)
    machines = []
    machines.append(((),[(1,0,0)],1))
    for j in range(5):
        machines.append(((j,),[(-1,0,0),(1,0,0)],1))
    machines.append(((),[(-1,0,1),(1,0,1)],2)) # predicts previous sign
    for count in (2,3,4,5,7,8):
        probes = randomizer.sample(range(5), 3)
        table = [(randomizer.choice([-1,0,1]),randomizer.randrange(count),
                 randomizer.randrange(count)) for i in range(count*8)]
        machines.append((probes,table,count))
    return machines

def input_vector(i):
    # constant, period, binary digit, square, and shifted period fixtures
    return (1, int(i%7==3), i.bit_count()%2, int(math.isqrt(i)**2==i), int((5*i+3)%11<4))

def check():
    if not __debug__:
        raise SystemExit('Python assertions must be enabled')
    machines = fixtures()
    continuous = [0 for _ in machines]
    codes = [(j,s) for j,m in enumerate(machines) for s in range(m[2])]
    pos = {code:i for i,code in enumerate(codes)}
    checked = 0
    signs=[]
    prefixes=0
    rebases=0
    for exponent in range(16):
        N = 1<<exponent
        k = min(len(codes), 4+4*exponent)
        weights = [1<<(k-j-1) for j in range(k)]
        states = [s for _,s in codes[:k]]
        score = [0]*k
        phi = 0
        active = [pos[j,s] for j,s in enumerate(continuous)]
        rebases += sum(s!=0 and active[j]<k for j,s in enumerate(continuous))
        continuous_score = [0]*len(machines)
        for t in range(1,N+1):
            n=N+t-1
            v=input_vector(n)
            guesses=[transition(machines[j],states[i],v) for i,(j,_) in enumerate(codes[:k])]
            field=sum(w*c*p for w,c,p in zip(weights,score,guesses))
            s=1 if field<=0 else -1
            signs.append(s)
            for i,(j,_) in enumerate(codes[:k]):
                score[i] += s*guesses[i]
                states[i] = transition(machines[j],states[i],v,s)
            current = sum(w*c*c for w,c in zip(weights,score))
            assert current-phi == 2*s*field+sum(w*p*p for w,p in zip(weights,guesses))
            assert current <= t*((1<<k)-1)
            assert all(c*c<= t*(1<<(j+1)) for j,c in enumerate(score))
            phi = current
            for j,m in enumerate(machines):
                p=transition(m,continuous[j],v)
                continuous_score[j]+=p*s
                continuous[j]=transition(m,continuous[j],v,s)
                if active[j]<k:
                    assert p==guesses[active[j]]
                    assert continuous_score[j]==score[active[j]]
                    assert continuous[j]==states[active[j]]
                    checked += 1
            prefixes+=1
    # Check successor-count recursion on several selections, including a causal one.
    def used(i):
        return i==0 or signs[i-1]>0
    selections = (signs,signs[3::7],[v for i,v in enumerate(signs) if used(i)])
    checks=0
    for word in selections:
        for j in range(1,8):
            hist = collections.Counter(zip(*(word[i:] for i in range(j))))
            for v in itertools.product((-1,1), repeat=j):
                tails = hist[v] - (tuple(word[-j:])==v)
                a = sum(1 for i in range(j,len(word)) if tuple(word[i-j:i])==v and word[i]==1)
                b = sum(1 for i in range(j,len(word)) if tuple(word[i-j:i])==v and word[i]==-1)
                assert a+b==tails
                checks+=1
    print('PASS   exact dyadic balance and finite-state restart tests')
    print('predictor codes including all initial states',len(codes))
    print('prefix energy inequalities checked',prefixes)
    print('matched continuous and restarted scores',checked)
    print('nonzero incoming states at matched restarts',rebases)
    print('word extension identities checked',checks)

if __name__=='__main__':
    check()
