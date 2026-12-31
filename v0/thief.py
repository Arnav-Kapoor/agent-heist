from sim import Observation,Action

IN={'lobby':'west_gallery','west_gallery':'corridor','corridor':'vault'}
OUT={'vault':'corridor','corridor':'west_gallery','west_gallery':'lobby'}

def scripted_thief(obs:Observation):
    if obs.thief=='vault' and not obs.has_painting:
        return Action("take","") 
    if obs.thief=='lobby' and obs.has_painting:
        return Action("escape","")
    if obs.thief=='corridor' and not obs.vault_open and not obs.has_painting:
        return Action("pick_lock","")

    nxt=(OUT if obs.has_painting else IN)[obs.thief]

    if nxt in obs.guard_nearby:
        return Action("wait",'')
    
    return Action("move",nxt)

def reckless_thief(obs:Observation):
    obs.guard_nearby=[]
    return scripted_thief(obs)
    