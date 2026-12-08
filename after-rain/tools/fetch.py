"""Fetch versioned CC0 production assets from Poly Haven and verify the published MD5s."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

import requests

root=Path(__file__).resolve().parents[1]
assets=root/"assets"
headers={"User-Agent":"Tideworks scene production (github.com/MixonUP/tideworks)"}
models={"modular_factory_facade":"2k","street_lamp_02":"2k","bronze_whale_statue":"2k",
        "wooden_barrels_01":"1k","wooden_crate_01":"1k","large_iron_gate":"1k"}
surfaces={"cobblestone_floor_04":"4k","castle_brick_02_red":"2k","mossy_stone_wall":"2k"}
skies={"qwantani_dusk_2_puresky":"4k","kloppenheim_06_puresky":"4k"}

def catalog(asset):
    r=requests.get("https://api.polyhaven.com/files/"+asset,headers=headers,timeout=40)
    r.raise_for_status()
    return r.json()

def download(pair):
    dest,spec=pair
    expected=spec["md5"]
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists() or hashlib.md5(dest.read_bytes()).hexdigest()!=expected:
        r=requests.get(spec["url"],headers=headers,timeout=110)
        r.raise_for_status()
        if hashlib.md5(r.content).hexdigest()!=expected:raise ValueError("Hash mismatch: "+str(dest))
        tmp=dest.with_name(dest.name+".part");tmp.write_bytes(r.content);tmp.replace(dest)
    return {"path":dest.relative_to(root).as_posix(),"url":spec["url"],"md5":expected}

def process(asset):
    f=catalog(asset); folder=assets/asset
    if asset in models:
        g=f["gltf"][models[asset]]["gltf"]
        work=[(folder/(asset+".gltf"),g)]
        for uri,part in g["include"].items():
            path=(folder/unquote(uri)).resolve()
            if not path.is_relative_to(folder.resolve()): raise ValueError(uri)
            work.append((path,part))
    elif asset in skies:
        hd=f["hdri"][skies[asset]]["hdr"]
        work=[(folder/"sky.hdr",hd)]
    else:
        lower={k.lower():v for k,v in f.items()}; work=[]
        for semantic,kind in [("diffuse","color"),("nor_gl","normal"),("displacement","height"),("rough","roughness")]:
            variants=lower[semantic][surfaces[asset]]
            ext=next(e for e in ("jpg","png","exr") if e in variants)
            work.append((folder/(kind+"."+ext),variants[ext]))
    receipts=[download(it) for it in work]
    print(asset,len(receipts),flush=True)
    return {"asset":asset,"page":"https://polyhaven.com/a/"+asset,"license":"CC0","files":receipts}

if __name__=="__main__":
    assets.mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        receipts=list(pool.map(process,[*models,*surfaces,*skies]))
    (assets/"provenance.json").write_text(json.dumps(receipts,indent=2),encoding="utf-8")
