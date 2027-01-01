from sim import Museum
from thief import llm_thief,scripted_thief
from collections import Counter
import time

def play(policy,seed):
    m=Museum(seed=seed)

    i=1
    while not m.outcome:
        if i%10==0:
            print("SLEPT TO AVOID RATE LIMIT")
            time.sleep(30)
        i+=1
        m.step(policy(m.observe()))

    # print(m.log)
    return m

outcome_counts=Counter(play(llm_thief,seed).outcome for seed in range(18))

print(outcome_counts)
    