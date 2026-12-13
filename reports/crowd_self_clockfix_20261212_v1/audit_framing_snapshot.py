import json, hashlib, statistics
from dataclasses import replace, asdict
from collections import Counter, defaultdict
from pathlib import Path
from src.config import load_config
from src.core.types import FaceDetection
from src.vision.tracker import FaceTracker, _iou
root=Path.cwd(); sid='20261212T014050-733c8d66'; source=root/'logs/private'/f'{sid}.jsonl'
rows=[r for l in source.read_text().splitlines() if (r:=json.loads(l))['event']=='face_frame']
config=load_config(root/'config/faces.yaml'); variants=[]
for recovery in (300,450,500):
 tracker=FaceTracker(replace(config.tracker,reacquire_max_ms=recovery)); seen=set(); keys=set(); states=Counter(); mismatch=[]
 for r in rows:
  ds=[FaceDetection(tuple(f['bbox']),f['detector_score'],tuple(map(tuple,f['landmarks'])),f['quality_status'],tuple(f['quality_reasons']),f['blur']) for f in r['observation']['faces']]
  actual=tracker.update(ds,r['timestamp_ms'])
  if recovery==300 and [asdict(t) for t in actual]!=[dict(t,bbox=tuple(t['bbox']),quality_reasons=tuple(t['quality_reasons'])) for t in r['tracks']]:mismatch.append(r['frame_id'])
  for t in actual:
   if t.last_seen_ms==r['timestamp_ms']:
    seen.add(t.track_id);keys.add((t.track_id,t.continuity_epoch));states[t.tracking_status]+=1
 variants.append(dict(reacquire_max_ms=recovery,max_missing_ms=config.tracker.max_missing_ms,visible_display_ids=len(seen),visible_id_epoch_pairs=len(keys),visible_tracking_status_counts=dict(states),baseline_log_mismatch_frame_ids=mismatch if recovery==300 else None,scope='OFFLINE_DISPLAY_TRACKING_ONLY_NO_PAD_AUTH_REPLAY'))
by=defaultdict(list);new_ids=[];seen=set();last={}
for r in rows:
 for t in r['tracks']:
  if t['last_seen_ms']!=r['timestamp_ms']:continue
  f=next(f for f in r['observation']['faces'] if f['bbox']==t['bbox']);by[t['track_id']].append((r,t,f))
  if t['track_id'] not in seen:
   seen.add(t['track_id']);prior=sorted([dict(track_id=k,iou=_iou(t['bbox'],v[1]['bbox']),gap_ms=r['timestamp_ms']-v[0]['timestamp_ms']) for k,v in last.items()],key=lambda x:x['iou'],reverse=True)
   new_ids.append(dict(frame_id=r['frame_id'],track_id=t['track_id'],tracking_status=t['tracking_status'],previous_geometric_candidates=prior[:2]))
  last[t['track_id']]=(r,t)
track_summary=[]
for tid,es in by.items():
 fs=[f for _,_,f in es]
 track_summary.append(dict(track_id=tid,visible_observations=len(es),quality_counts=dict(Counter(f['quality_status'] for f in fs)),quality_reasons=dict(Counter(x for f in fs for x in f['quality_reasons'])),median_face_size=[statistics.median(f['face_size'][i] for f in fs) for i in (0,1)],median_detector_score=statistics.median(f['detector_score'] for f in fs),median_blur=statistics.median(f['blur'] for f in fs),epochs=sorted(set(t['continuity_epoch'] for _,t,_ in es))))
result=dict(schema_version=1,scope='FRAMING_CALIBRATION_NOT_PAD_OR_ACCURACY',session_id=sid,frames=len(rows),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),config_sha256=hashlib.sha256((root/'config/faces.yaml').read_bytes()).hexdigest(),source_path=str(source.relative_to(root)),detected_face_counts=dict(Counter(r['detected_faces'] for r in rows)),frames_with_two_good_faces=sum(sum(f['quality_status']=='GOOD' for f in r['observation']['faces'])>=2 for r in rows),tracks=track_summary,new_display_ids=new_ids,offline_ablation=variants,model_quality_auth_threshold_changes=False,media_saved=False,limitations=['No PAD or identity ran in calibration; TRUE unavailable by design','Track 1 is the larger face; role attribution is user report, not independent pixel review','Low detector confidence does not prove glare or blur cause','Offline display recovery does not validate identity, spoof rejection, crossings or permission safety'])
(root/'docs/evidence/crowd-framing-20261212-summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'frames':result['frames'],'two_good':result['frames_with_two_good_faces'],'ablation':variants},indent=2))
