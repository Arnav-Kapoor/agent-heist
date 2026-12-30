
IN={'lobby':'west_gallery','west_gallery':'corridor','corridor':'vault'}
OUT={'vault':'corridor','corridor':'west_gallery','west_gallery':'lobby'}

def scripted_thief(obs:dict):
    if obs['thief']=='vault' and not obs['has_painting']:
        return ("take","")
    if obs['thief']=='lobby' and obs['has_painting']:
        return ("escape","")
    if obs['thief']=='corridor' and not obs['vault_open'] and not obs['has_painting']:
        return ("pick_lock","")

    nxt=(OUT if obs['has_painting'] else IN)[obs['thief']]

    if nxt in obs['guard_nearby']:
        return ("wait",'')
    
    return ("move",nxt)

def reckless_thief(obs):
    return scripted_thief({**obs, "guard_nearby": []})
    