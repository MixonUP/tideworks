"""Layer Unreal's native water replacements over the USD without altering the exchange stage."""
from pathlib import Path
import json
from pxr import Sdf, Usd, UsdGeom, UsdUtils, UsdShade, UsdLux
p=Path(__file__).resolve().parents[1]/'Unreal/Content/AfterRainSource'
layer=Sdf.Layer.CreateAnonymous('AfterRain.usda')
layer.subLayerPaths=['AfterRain.usdc']
file=p/'AfterRain.usda'
layer.Export(str(file))
s=Usd.Stage.Open(str(file))
UsdGeom.SetStageUpAxis(s,'Z');UsdGeom.SetStageMetersPerUnit(s,1.0)
s.SetStartTimeCode(1);s.SetEndTimeCode(1440);s.SetFramesPerSecond(24);s.SetTimeCodesPerSecond(24)
s.SetDefaultPrim(s.GetPrimAtPath('/Meridian'))
found=[]
for prim in s.Traverse():
    if prim.GetName().startswith(('Canal___free_surface','Rain___continuous_standing_level')) and prim.GetParent().GetPath().pathString=='/Meridian':
        UsdGeom.Imageable(prim).MakeInvisible();found.append(str(prim.GetPath()))
assert len(found)==2,found
lights=[]
for prim in list(s.Traverse()):
    if prim.HasAPI(UsdLux.LightAPI):
        if prim.IsA(UsdLux.SphereLight):
            p3=UsdGeom.XformCache(1).GetLocalToWorldTransform(prim).ExtractTranslation()
            lights.append({'name':prim.GetName(),'position':list(p3)})
        prim.SetActive(False)
(p/'practicals.json').write_text(json.dumps(lights,indent=2))
s.GetRootLayer().Save()
_,deps,missing=UsdUtils.ComputeAllDependencies(str(file));assert not missing,missing
meta=json.loads((p/'stage_check.json').read_text())
for path,key in [(meta['cameras'][0],1),(meta['cameras'][1],457),(meta['cameras'][2],937)]:
    prim=s.GetPrimAtPath(path)
    a=UsdGeom.XformCache(key).GetLocalToWorldTransform(prim).ExtractTranslation()
    b=UsdGeom.XformCache(key+100).GetLocalToWorldTransform(prim).ExtractTranslation()
    assert (b-a).GetLength()>.10,(path,a,b)
meta['native_water_replacements']=found;meta['camera_motion_sampled']=True
(p/'stage_check.json').write_text(json.dumps(meta,indent=2))
print('Editor composition',found,'resolved',len(deps))
