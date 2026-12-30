from sim import Museum
from thief import scripted_thief,reckless_thief
from collections import Counter

def play(policy,seed):
    m=Museum(seed=seed)

    while not m.outcome:
        m.step(*policy(m.observe()))

    return m

outcome_counts=Counter(play(scripted_thief,seed).outcome for seed in range(2000))

print(outcome_counts)
    