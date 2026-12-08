"""Verify every baked camera matrix against the master before native editor conversion."""
from pathlib import Path
import math
import json
from pxr import Usd, UsdGeom, Gf
from mathutils import Euler, Vector

root=Path(__file__).resolve().parents[1]
folder=root/'Unreal/Content/AfterRainSource'
stage=Usd.Stage.Open(str(folder/'AfterRain.usda'))
source=json.loads((folder/'camera.json').read_text())
meta=json.loads((folder/'stage_check.json').read_text())
prims=[stage.GetPrimAtPath(path) for path in meta['cameras']]
assert UsdGeom.GetStageUpAxis(stage)=='Z' and UsdGeom.GetStageMetersPerUnit(stage)==1.
offsets=[]; angles=[]; focal_offsets=[]
for row in source:
    frame=row['frame']
    prim=prims[0 if frame<=456 else 1 if frame<=936 else 2]
    cache=UsdGeom.XformCache(frame)
    mat=cache.GetLocalToWorldTransform(prim)
    observed=mat.ExtractTranslation()
    offsets.append(math.dist(observed, row['position']))
    forward=mat.TransformDir(Gf.Vec3d(0,0,-1)).GetNormalized()
    target=Euler(row['euler_xyz']).to_matrix() @ Vector((0,0,-1))
    # Blender's mathutils uses float32, so use normalized double precision during comparison.
    target=[n/math.sqrt(sum(x*x for x in target)) for n in target]
    angles.append(math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(forward,target)))))))
    camera=UsdGeom.Camera(prim)
    # USD lens lengths are tenths of a scene unit. The Blender camera uses mm.
    aperture=camera.GetHorizontalApertureAttr().Get()
    focal=camera.GetFocalLengthAttr().Get()
    focal_offsets.append(abs(focal/aperture-row['lens']/36))
report={'sampled_poses':len(offsets),'max_position_error_m':max(offsets),'max_optical_axis_error_degrees':max(angles),'max_lens_to_sensor_ratio_error':max(focal_offsets),'stage_up':'Z','stage_m_per_unit':1.0}
print(json.dumps(report),flush=True)
assert max(offsets)<0.001 and max(angles)<0.02 and max(focal_offsets)<0.001
(root/'review'/'usd_optics.json').write_text(json.dumps(report,indent=2))
