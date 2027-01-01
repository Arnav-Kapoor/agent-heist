from dataclasses import dataclass,field
import random
from pydantic import BaseModel
from typing import Literal

ROOMS={'lobby':['west_gallery','east_gallery'],
       'west_gallery':['lobby','corridor'],
       'east_gallery':['lobby','security'],
       'corridor':['west_gallery','vault','security'],
       'security':['east_gallery','corridor'],
       'vault':['corridor']
       }

MAX_TURNS=30
NOISE_CHANCE=0.5
PICK_CHANCE=0.5




def check_move():
    for key,val in ROOMS.items():
        for room in val:
            if key in ROOMS.get(room,[]):
                continue
            else:
                print(key,'->',room,' is one way')

# check_move()

@dataclass
class Observation:
    thief:str
    doors_out:list
    guard_nearby:list
    vault_open:bool
    has_painting:bool
    turn:int


class Action(BaseModel):
    kind:Literal["move", "wait", "pick_lock", "take", "escape"]
    target:str=""
    reason:str=""


@dataclass
class Museum:
    seed:int
    thief:str='lobby'
    guard:str='security'
    vault_open:bool=False
    has_painting:bool=False
    alarm:str=""
    turn:int=0
    outcome:str="" #escaped,caught,timeout
    log:list=field(default_factory=list)

    def __post_init__(self):
        self.guard_rng=random.Random(self.seed)
        self.lock_rng=random.Random(self.seed)

    def can_move(self,start:str,end:str)->bool:
        """checks if its possible to move from `start` to `end` """
        return end in ROOMS[start]

    def observe(self)->dict:
        """only sees what the theif knows"""

        return Observation(turn=self.turn,thief=self.thief,doors_out=ROOMS.get(self.thief,[]),guard_nearby=[self.guard] if self.can_move(self.thief, self.guard) else [],
                vault_open=self.vault_open,has_painting=self.has_painting)

    def check(self,action,target='')->str:
        if self.outcome:
            return "night is over"

        if action=='wait':
            return ''
        if action=='move':
            if target not in ROOMS[self.thief]:
                return "rooms not connected"

            if target=='vault' and not self.vault_open:
                return "vault is locked"

            return ""

        if action=='pick_lock':
            return "" if self.thief=='corridor' and not self.vault_open else "no locked door here"

        if action=='take':
            return "" if self.thief=='vault' and not self.has_painting else "nothing to take"

        if action=='escape':
            return "" if self.thief=='lobby' and self.has_painting else "need the painting and the lobby"

        return "unkown action"


    def step(self,a:Action):
        action=a.kind
        target=a.target
        
        if self.outcome:
            raise RuntimeError('night is over')

        error=self.check(action,target)
        self.turn+=1

        if not error:
            if action=='move':
                self.thief=target
            elif action=='pick_lock':
                if self.lock_rng.random()<PICK_CHANCE:
                    self.vault_open=True
                elif self.lock_rng.random()<NOISE_CHANCE:
                    self.alarm='corridor'
            elif action=='take':
                self.has_painting=True
            elif action=='escape':
                self.outcome='escaped'
    
        
        if not self.outcome:
            if self.thief==self.guard:
                self.outcome='caught'
            else:
                self._move_guard()
                if self.thief==self.guard:
                    self.outcome='caught'

            if self.turn>=MAX_TURNS:
                self.outcome='timeout'

        
        self.log.append({"turn": self.turn, "action": a.model_dump(), "error": error,
                         "thief": self.thief, "guard": self.guard,
                         "alarm": self.alarm, "outcome": self.outcome})
        
        
        return error

    def _move_guard(self):
        if self.alarm:
            if self.guard!=self.alarm:
                self.guard=self._toward(self.alarm)
            if self.guard==self.alarm:
                self.alarm=""

            return

        options=[r for r in ROOMS[self.guard] if r!='vault']+[self.guard]

        self.guard=self.guard_rng.choice(options)

    def _toward(self,goal):
        queue,seen=[(n,n) for n in ROOMS[self.guard]],{self.guard}

        for room,first in queue:
            if room==goal:
                return first

            if room not in seen:
                seen.add(room)
                queue+=[(n,first) for n in ROOMS[room]]

        return self.guard


# for seed in range(100):
#     m = Museum(seed=seed)
#     before = m.guard
#     m.step("wait", "")
#     assert m.guard == before or m.can_move(before, m.guard), (seed, before, m.guard)
        





