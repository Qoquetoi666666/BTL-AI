from collections import Counter
from datetime import datetime, timezone
import csv
import hashlib
import io
import json
import os
from pathlib import Path

from evaluation.pad_metrics import DECISIONS, compute_metrics, load_trials
from evaluation.pad_protocol import ALL_TRIAL_COLUMNS, check_run, file_hash
from evaluation.pad_report import _distribution, _frames, _timing, report_run
from tools.member_files import private_json

ROOT = Path.cwd()
active = json.loads((ROOT / 'outputs/pad_single_member_test_active.json').read_text())
run, packet = Path(active['run_dir']), Path(active['packet'])
config, manifest = check_run(run)
names = ('trials.csv', 'frame_predictions.csv', 'config.json', 'manifest.json')
hashes = {n: file_hash(run / n) for n in names}
raw = report_run(run, plots=False)
trials = load_trials(run / 'trials.csv')
frames = _frames(run / 'frame_predictions.csv', trials, config['run_id'], config['fingerprint'])
assert len(trials) == 80 and len(manifest) == 80
assert {t['trial_id'] for t in trials} == {t['trial_id'] for t in manifest}
assert raw['completion']['retry_attempts'] == 0
assert len(frames) == sum(int(t['frames_processed']) for t in trials)
assert not (run / 'pending_trial.json').exists()

by_trial = {t['trial_id']: [] for t in trials}
for frame in frames:
    by_trial[frame['trial_id']].append(frame)
details = []
for trial in trials:
    rows = by_trial[trial['trial_id']]
    good = [r for r in rows if r['_temporal_input']['quality_good']]
    binary = [r for r in rows if r['decision_label'] in ('LIVE', 'SPOOF')]
    first = binary[0] if binary else None
    quality = Counter()
    for row in rows:
        check = (row['_diagnostics'].get('quality') or {}).get('check') or {}
        quality.update(check.get('quality_reasons', []))
    details.append(dict(
        trial_id=trial['trial_id'], ground_truth=trial['ground_truth'], attack_type=trial['attack_type'],
        final_decision=trial['final_decision'], frames=len(rows), scored_frames=sum(r['pad_score'] is not None for r in rows),
        raw_labels=dict(Counter(r['pad_label'] for r in rows)), raw_reasons=dict(Counter(r['reason'] for r in rows)),
        quality_reasons=dict(quality), face_counts=dict(Counter(r['face_count'] for r in rows)),
        temporal_labels=dict(Counter(r['decision_label'] for r in rows)),
        ever_passive_live=any(r['pad_label'] == 'LIVE' for r in rows), ever_temporal_live=trial['ever_accepted_live'],
        first_binary_label=first['decision_label'] if first else None,
        first_binary_from_first_quality_arrival_ms=first['decision_timestamp_ms']-good[0]['timestamp_ms'] if first and good else None,
        first_binary_from_first_frame_arrival_ms=first['decision_timestamp_ms']-rows[0]['timestamp_ms'] if first else None,
        first_quality_from_first_frame_arrival_ms=good[0]['timestamp_ms']-rows[0]['timestamp_ms'] if good else None,
        decision_window_ms=trial['decision_latency_ms'], final_temporal=json.loads(trial['camera_metadata_json'])['temporal_final']))

ids = {f'T04_P01_{i:03}' for i in range(17, 21)}
block = [t for t in trials if t['trial_id'] in ids]
samples = [r for r in frames if r['trial_id'] in ids]
replays = [t for t in trials if t['attack_type'] == 'REPLAY_VIDEO']
block_five = dict(
    recorded_at_utc=datetime.now(timezone.utc).isoformat(), scope='COMPLETED_PLANNED_IDS_NOT_ACCURACY_PASS',
    condition=dict(lighting='normal', distance_cm=80, angle_deg=15),
    block_metrics=compute_metrics(block), block_timing=_timing(block, samples),
    cumulative_replay_metrics=compute_metrics(replays), cumulative_counts=raw['counts'], cumulative_timing=raw['timing'],
    per_trial=[r for r in details if r['trial_id'] in ids], input_sha256=hashes,
    integrity_checks=dict(full_causal_temporal_replay=True, frame_coverage=True, fingerprint_matches=True, raw_inputs_unchanged=True),
    protocol_review='All20 replay trials operator-confirmed after each block, including the final block; no independent raw recording. T03_P01_018 remains protocol-unverified.')
if not (run / 'replay_block_05_results.json').exists():
    private_json(run / 'replay_block_05_results.json', block_five)
else:
    saved_last = json.loads((run / 'replay_block_05_results.json').read_text())
    assert saved_last['input_sha256'] == hashes and saved_last['cumulative_counts'] == raw['counts']

# save_trial atomically reserializes all trial rows on every save. load_trials
# normalizes distance/angle to float; only the newest row still uses manifest
# number formatting. Restore that documented formatting in memory to compare
# historical byte hashes, while independently checking numeric equality.
trial_lines = (run / 'trials.csv').read_bytes().splitlines(keepends=True)
frame_lines = (run / 'frame_predictions.csv').read_bytes().splitlines(keepends=True)
assert len(trial_lines) == 81 and len(frame_lines) == len(frames) + 1
with (run / 'trials.csv').open(newline='') as stream:
    stored_trials = list(csv.DictReader(stream))
specs = {row['trial_id']: row for row in manifest}
snapshots = []
for path in sorted(run.glob('*block_*_results.json')):
    saved = json.loads(path.read_text())
    count = saved.get('cumulative_counts', saved.get('counts', {}))['trials_total']
    count_frames = saved.get('cumulative_timing', saved.get('timing', {}))['frames_logged']
    historical_rows = [dict(row) for row in stored_trials[:count]]
    for key in ('distance_cm', 'angle_deg'):
        value = specs[historical_rows[-1]['trial_id']][key]
        assert float(historical_rows[-1][key]) == float(value)
        historical_rows[-1][key] = str(value)
    historical = io.StringIO(newline='')
    writer = csv.DictWriter(historical, fieldnames=ALL_TRIAL_COLUMNS)
    writer.writeheader()
    writer.writerows(historical_rows)
    for name, content in [('trials.csv', historical.getvalue().encode()),
                          ('frame_predictions.csv', b''.join(frame_lines[:count_frames+1]))]:
        assert hashlib.sha256(content).hexdigest() == saved['input_sha256'][name], (path.name, name)
    for name in ('config.json', 'manifest.json'):
        assert saved['input_sha256'][name] == hashes[name]
    snapshots.append(dict(snapshot=path.name, trial_prefix=count, frame_prefix=count_frames,
                          trial_hash='MATCH_AFTER_LAST_ROW_NUMBER_FORMAT_RECONSTRUCTION',
                          frame_hash='EXACT_PREFIX_MATCH', status='PASS'))
assert len(snapshots) == 20

confirmed = set()
for index in range(1, 6):
    evidence = json.loads((run / f'replay_block_{index:02}_operator_review.json').read_text())
    expected = {f'T04_P01_{i:03}' for i in range((index-1)*4+1, index*4+1)}
    assert set(evidence['trial_ids']) == expected
    assert evidence['status'] == 'OPERATOR_CONFIRMED_CONTINUOUS_REPLAY_ONLY'
    confirmed |= expected
assert len(confirmed) == 20
adjudication = json.loads((run / 'phone_photo_018_operator_review.json').read_text())
assert adjudication['status'] == 'PROTOCOL_UNVERIFIED' and adjudication['operator_reply'] == 'Không chắc hoặc không nhớ'
excluded = {'T03_P01_018'}
secondary_trials = [t for t in trials if t['trial_id'] not in excluded]
secondary_frames = [r for r in frames if r['trial_id'] not in excluded]
secondary = compute_metrics(secondary_trials)
secondary['timing'] = _timing(secondary_trials, secondary_frames)
secondary['metrics']['fps_processed'] = secondary['timing']['fps_processed']
secondary['metrics']['latency_p95_ms'] = secondary['timing']['inference_ms']['p95']

groups = {}
conditions = []
for attack in ('NONE', 'PRINT', 'PHONE_PHOTO', 'REPLAY_VIDEO'):
    selected = [t for t in trials if t['attack_type'] == attack]
    selected_ids = {t['trial_id'] for t in selected}
    selected_frames = [r for r in frames if r['trial_id'] in selected_ids]
    group = compute_metrics(selected)
    group['timing'] = _timing(selected, selected_frames)
    group['metrics']['fps_processed'] = group['timing']['fps_processed']
    group['metrics']['latency_p95_ms'] = group['timing']['inference_ms']['p95']
    group['raw_frame_labels'] = dict(Counter(r['pad_label'] for r in selected_frames))
    group['raw_frame_reasons'] = dict(Counter(r['reason'] for r in selected_frames))
    group['ever_passive_live_trials'] = sum(r['ever_passive_live'] for r in details if r['attack_type'] == attack)
    group['ever_temporal_live_trials'] = sum(t['ever_accepted_live'] for t in selected)
    group['first_binary_from_first_quality_arrival_ms'] = _distribution([
        r['first_binary_from_first_quality_arrival_ms'] for r in details
        if r['attack_type'] == attack and r['first_binary_from_first_quality_arrival_ms'] is not None])
    group['first_binary_from_first_frame_arrival_ms'] = _distribution([
        r['first_binary_from_first_frame_arrival_ms'] for r in details
        if r['attack_type'] == attack and r['first_binary_from_first_frame_arrival_ms'] is not None])
    groups[attack] = group
    for start in range(0, 20, 4):
        chunk = selected[start:start+4]
        conditions.append(dict(attack_type=attack, trial_ids=[t['trial_id'] for t in chunk],
                               lighting=chunk[0]['lighting'], distance_cm=chunk[0]['distance_cm'], angle_deg=chunk[0]['angle_deg'],
                               outcomes=dict(Counter(t['final_decision'] for t in chunk))))

pilot = Path(active['pilot'])
freeze = json.loads((pilot / 'freeze.json').read_text())
assert freeze['trials_sha256'] == file_hash(pilot / 'trials.csv')
assert freeze['frames_sha256'] == file_hash(pilot / 'frame_predictions.csv')
source_packet = json.loads((packet / 'sources.json').read_text())
for item in source_packet['sources'].values():
    assert file_hash(item['prepared_file']) == item['file_sha256']
helper = json.loads((packet / 'video_test_derivation.json').read_text())
assert file_hash(helper['derived_file']) == helper['derived_sha256']
assert all(file_hash(run / name) == sha for name, sha in hashes.items())
checks = dict(
    all_80_planned_ids_retained=True, retries=0, full_frame_count=len(frames), causal_prefix_and_final_replay='PASS',
    historical_block_snapshots_checked=len(snapshots), historical_frame_prefix_hashes='EXACT_MATCH',
    historical_trial_hashes='MATCH_AFTER_LAST_ROW_DISTANCE_ANGLE_FORMAT_RECONSTRUCTION; numeric values unchanged',
    frozen_model_config_code_environment_fingerprint='MATCH_AT_COMPLETION_BEFORE_REPORT_COMMIT',
    raw_csv_config_manifest_unchanged_during_audit=True, frozen_pilot_raw_hashes_unchanged=True,
    prepared_test_source_hashes='MATCH', all_20_replay_trials_operator_confirmed_after_blocks=True,
    protocol_unverified_trial_ids=sorted(excluded), source_split_checks='PASS_AT_PLANNING; source/session/content',
    raw_camera_media_saved=False, model_threshold_preprocessing_changed=False)
private_json(run / 'final_integrity_checks.json', dict(checks=checks, snapshots=snapshots, input_sha256=hashes))
private_json(run / 'final_reviewed_metrics.json', dict(
    generated_at_utc=datetime.now(timezone.utc).isoformat(), status='80_PLANNED_IDS_ATTEMPTED_WITH_PROTOCOL_LIMITS',
    scope='SINGLE_PERSON_HELD_OUT_TEST_NOT_CERTIFICATION', raw_all_attempts=raw,
    secondary_excluding_protocol_unverified=secondary, excluded_from_secondary_only=sorted(excluded),
    exclusion_reason='One detector multi-face frame; operator cannot remember whether a real face intruded. Raw row, label and UNKNOWN retained in primary80.',
    groups=groups, conditions=conditions, per_trial=details, checks=checks, input_sha256=hashes))
private_json(run / 'completion_review.json', dict(
    recorded_at_utc=datetime.now(timezone.utc).isoformat(), run_id=config['run_id'], input_sha256=hashes,
    fingerprint_sha256=config['fingerprint_sha256'], measurement_commit=config['fingerprint']['commit'],
    meaning='All80 planned IDs attempted, no retries, numeric evidence sealed by hashes; not an accuracy/standards/grade pass',
    protocol_unverified_trial_ids=sorted(excluded), all_replay_blocks_confirmed_by_operator=True))

public = dict(
    schema_version=1, date='2026-12-10', run_id=config['run_id'],
    status='80_PLANNED_IDS_ATTEMPTED_WITH_PROTOCOL_LIMITS', scope='Single P01; passive+temporal PAD, no identity/challenge/authorization',
    completion=raw['completion'], all_attempts=dict(counts=raw['counts'], metrics=raw['metrics'],
        denominators=raw['denominators'], confusion_matrix=raw['confusion_matrix'], timing=raw['timing']),
    secondary_excluding_protocol_unverified=dict(counts=secondary['counts'], metrics=secondary['metrics'],
        denominators=secondary['denominators'], timing=secondary['timing']),
    groups=groups, conditions=conditions,
    nonresponse_trials=[r for r in details if r['final_decision'] not in ('LIVE', 'SPOOF')],
    protocol_review=dict(unverified_trial_ids=sorted(excluded), reason='One multi-face detection; participant uncertain about real-face intrusion',
        all_20_replay_trials_operator_confirmed_continuous=True, independent_raw_recording=False),
    provenance=dict(measurement_commit=config['fingerprint']['commit'], fingerprint_sha256=config['fingerprint_sha256'],
        manifest_sha256=config['manifest_sha256'], trials_sha256=hashes['trials.csv'], frames_sha256=hashes['frame_predictions.csv'],
        config_sha256=config['fingerprint']['config_sha256'], models={k:v['sha256'] for k,v in config['fingerprint']['models'].items()},
        profile=config['optimization']['profile'], optimization_sha256=config['optimization'].get('sha256'),
        live_threshold=config['fingerprint']['pad']['live_threshold'], spoof_threshold=config['fingerprint']['pad']['spoof_threshold']),
    checks=checks,
    limits=[
        'One participant, one webcam/phone and repeated photo/video/paper sources; correlated trials, no cross-person generalization.',
        'Physical distance/angle/light and display/playback contents operator-declared, not independently measured or recorded.',
        'Paper source novelty operator-declared; original source file/hash unavailable.',
        'Test original photo/video held out by session/source/content hash from enrollment/validation; test footage never used to change parameters.',
        '120-second helper repeats one test video by stream copy; not a new independent source.',
        'Primary80 retains all UNKNOWN; secondary79 excludes only protocol-unverified T03_P01_018, not an algorithm improvement.',
        'APCER/BPCER conditional on binary responses; APNRR/BPNRR expose nonresponse; observed zero errors is not absolute security or accuracy.',
        'No retraining, checkpoint, threshold, quality gate or preprocessing changes; no raw webcam media for training.',
        'No controlled before/after ablation against past pilots; no standards, hardware, authorization or course-grade claim.',
    ])
# Raw paths, actual names, source image hashes, invitations and face pixels are omitted.
private_json(ROOT / 'docs/evidence/pad-solo-test-20261210-summary.json', public)

os.environ['MPLCONFIGDIR'] = str(run / '.matplotlib-cache')
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
labels = ['Genuine', 'Paper print', 'Phone photo*', 'Video replay']
attacks = ('NONE', 'PRINT', 'PHONE_PHOTO', 'REPLAY_VIDEO')
colors = {'LIVE':'#2a9d8f', 'SPOOF':'#d95f50', 'UNKNOWN':'#c7ccd4'}
fig, ax = plt.subplots(figsize=(9, 4.5))
left = [0] * 4
for outcome in ('LIVE', 'SPOOF', 'UNKNOWN'):
    values = [sum(t['final_decision'] == outcome for t in trials if t['attack_type'] == attack) for attack in attacks]
    ax.barh(labels, values, left=left, color=colors[outcome], label=outcome)
    for i, value in enumerate(values):
        if value:
            ax.text(left[i]+value/2, i, str(value), ha='center', va='center', fontweight='bold')
    left = [a+b for a,b in zip(left, values)]
ax.invert_yaxis()
ax.set(xlim=(0,20), xticks=range(0,21,4), xlabel='Presentation trials (20 per group)',
       title='P01 held-out PAD test: all 80 attempts, including nonresponses')
ax.legend(loc='upper center', bbox_to_anchor=(.5,-.15), ncol=3, frameon=False)
fig.text(.02,.015,'* One UNKNOWN trial has unverified presentation conditions. One participant; correlated repetitions; no certification.',fontsize=8)
fig.tight_layout(rect=(0,.06,1,1))
fig.savefig(ROOT / 'docs/evidence/pad-solo-test-20261210-outcomes.png', dpi=160, bbox_inches='tight')
plt.close(fig)

print(json.dumps(dict(counts=raw['counts'], metrics=raw['metrics'], denominators=raw['denominators'],
    timing=raw['timing'], group_first_decisions={k:v['first_binary_from_first_quality_arrival_ms'] for k,v in groups.items()},
    unknown_trials=[r for r in details if r['final_decision']=='UNKNOWN'], checks=checks),ensure_ascii=False,indent=2))
