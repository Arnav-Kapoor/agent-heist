from sim import Observation,Action,ROOMS
from langchain_google_genai import ChatGoogleGenerativeAI
import time
from dotenv import load_dotenv

load_dotenv()

llm=ChatGoogleGenerativeAI(model='gemini-3.1-flash-lite')

# ============================ V0 =========================================
# IN={'lobby':'west_gallery','west_gallery':'corridor','corridor':'vault'}
# OUT={'vault':'corridor','corridor':'west_gallery','west_gallery':'lobby'}

# def scripted_thief(obs:Observation):
#     if obs.thief=='vault' and not obs.has_painting:
#         return Action("take","") 
#     if obs.thief=='lobby' and obs.has_painting:
#         return Action("escape","")
#     if obs.thief=='corridor' and not obs.vault_open and not obs.has_painting:
#         return Action("pick_lock","")

#     nxt=(OUT if obs.has_painting else IN)[obs.thief]

#     if nxt in obs.guard_nearby:
#         return Action("wait",'')
    
#     return Action("move",nxt)

# def reckless_thief(obs:Observation):
#     obs.guard_nearby=[]
#     return scripted_thief(obs)


# ============================ V1 =========================================

SYSTEM_PROMPT = """You are a thief robbing a museum. Steal the painting from the vault and escape through the lobby.

MAP (rooms joined by doors)
{ROOMS}

RULES
- You have 30 turns. Each action uses one turn, even an invalid one.
- One guard moves after you, at most one room per turn. If you are ever in the same room, you are caught.
- The guard never enters the vault.
- You can hear the guard only when they are one door away.
- pick_lock works 50% of the time. Half of failed attempts make noise, and the guard comes to the corridor.

ACTIONS
- move <room>: go through a door. The vault must be open to enter it.
- wait: stay where you are.
- pick_lock: from the corridor, while the vault is locked.
- take: in the vault, to take the painting.
- escape: in the lobby, while holding the painting.

Turn {turn} of 30
You are in: {thief}
Doors lead to: {doors_out}
Guard heard NOW: {guard_nearby}
Vault open: {vault_open}
You have the painting: {has_painting}
Earlier turns (the guard may have moved since then): {action_history}

Based on this information choose a legal action.
"""
history=[]

def llm_thief(obs:Observation):
    if obs.turn == 0:          # new night
        history.clear()

    past = "\n".join(history[-4:]) or "none"
    # build the prompt using past, then call the model -> response

    if obs.turn and obs.turn%10==0:
        print('MOVEMENT SLEPT TO AVOID RATE LIMIT')
        time.sleep(60)

    guard_now=", ".join(obs.guard_nearby) or "nowhere nearby",

    prompt=SYSTEM_PROMPT.format(ROOMS=ROOMS,turn=obs.turn+1,thief=obs.thief,doors_out=obs.doors_out,guard_nearby=guard_now,
                                       vault_open=obs.vault_open,has_painting=obs.has_painting,action_history=past)
    # print(prompt)
    response=llm.with_structured_output(Action).invoke(prompt)

    heard = f"heard guard in {obs.guard_nearby[0]}" if obs.guard_nearby else "heard no guard"
    did = f"{response.kind} {response.target}".strip()
    history.append(
            f"Turn {obs.turn + 1}: in {obs.thief}, {heard}, "
            f"chose {did} (reason: {response.reason})"
        )

    return response
    