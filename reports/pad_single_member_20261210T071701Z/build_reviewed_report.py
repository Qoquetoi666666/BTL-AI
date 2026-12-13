"""Read-only audit of this pilot; outputs never replace recorded trial evidence."""
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys

RUN = Path(__file__).resolve().parent
sys.path.insert(0, str(RUN.parents[1]))
from evaluation.pad_metrics import DECISIONS, compute_metrics, load_trials
from evaluation.pad_protocol import check_run, file_hash, validate_run_trials
from evaluation.pad_report import _distribution, _frames, _timing, report_run
from tools.member_files import private_json


def write_text(name, value):
    with os.fdopen(os.open(RUN / name, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600),
                   'w', encoding='utf-8') as stream:
        stream.write(value)


def main():
    inputs = ['trials.csv', 'frame_predictions.csv', 'config.json', 'manifest.json',
              'replay_operator_review_final.json', 'replay_continuous_operator_review.json',
              'print_operator_review.json', 'print_source_binding.json',
              'replay_retry_predeclaration.json']
    hashes = {name: file_hash(RUN / name) for name in inputs}
    config, manifest = check_run(RUN)
    trials = validate_run_trials(config, manifest, load_trials(RUN / 'trials.csv'))
    frames = _frames(RUN / 'frame_predictions.csv', trials, config['run_id'], config['fingerprint'])
    raw = report_run(RUN, plots=False)
    old_review = json.loads((RUN / 'replay_operator_review_final.json').read_text())
    new_review = json.loads((RUN / 'replay_continuous_operator_review.json').read_text())
    excluded = set(old_review['affected_trial_ids'])
    confirmed = set(new_review['trial_ids'])
    assert old_review['status'] == 'ALL_FIVE_PROTOCOL_UNVERIFIED'
    assert new_review['status'] == 'OPERATOR_CONFIRMED_CONTINUOUS_REPLAY_ONLY'
    assert excluded == {f'T04_P01_{i:03}' for i in range(1, 6)}
    assert confirmed == {f'T04_P01_{i:03}_R001' for i in range(1, 6)}
    assert not excluded & confirmed
    subset = [row for row in trials if row['trial_id'] not in excluded]
    subset_ids = {row['trial_id'] for row in subset}
    subset_frames = [row for row in frames if row['trial_id'] in subset_ids]
    reviewed = compute_metrics(subset)
    reviewed['timing'] = _timing(subset, subset_frames)
    reviewed['metrics']['fps_processed'] = reviewed['timing']['fps_processed']
    reviewed['metrics']['latency_p95_ms'] = reviewed['timing']['inference_ms']['p95']
    details = []
    for trial in trials:
        samples = [row for row in frames if row['trial_id'] == trial['trial_id']]
        quality = [row for row in samples if row['_temporal_input']['quality_good']]
        decisions = [row for row in samples if row['decision_label'] in ('LIVE', 'SPOOF')]
        first = decisions[0] if decisions else None
        first_quality = quality[0] if quality else None
        delay = (first['decision_timestamp_ms'] - first_quality['timestamp_ms']
                 if first and first_quality else None)
        reasons = Counter()
        for row in samples:
            check = (row['_diagnostics'].get('quality') or {}).get('check') or {}
            reasons.update(check.get('quality_reasons', []))
        metadata = json.loads(trial['camera_metadata_json'])
        details.append(dict(
            trial_id=trial['trial_id'], repeat_of=trial.get('repeat_of', ''),
            ground_truth=trial['ground_truth'], attack_type=trial['attack_type'],
            final_decision=trial['final_decision'], ever_accepted_live=trial['ever_accepted_live'],
            protocol_review='UNVERIFIED' if trial['trial_id'] in excluded else 'OPERATOR_DECLARED',
            frame_count=len(samples), scored_frames=sum(r['pad_score'] is not None for r in samples),
            pad_labels=dict(Counter(r['pad_label'] for r in samples)),
            temporal_labels=dict(Counter(r['decision_label'] for r in samples)),
            raw_reasons=dict(Counter(r['reason'] for r in samples)),
            quality_reasons=dict(reasons),
            ever_passive_live=any(r['pad_label'] == 'LIVE' for r in samples),
            final_temporal=metadata['temporal_final'],
            first_binary_label=first['decision_label'] if first else None,
            first_binary_from_first_quality_arrival_ms=delay,
            decision_window_ms=trial['decision_latency_ms'], avg_fps=trial['avg_fps']))
    checks = {
        'frozen_fingerprint_matches_current_code_config_model_environment': True,
        'planned_originals_attempted': raw['completion']['completed_planned'] == 20,
        'retained_attempts_and_retries': len(trials) == 29 and raw['completion']['retry_attempts'] == 9,
        'every_recorded_frame_causally_replayed': len(frames) == sum(int(r['frames_processed']) for r in trials),
        'no_pending_trial': not (RUN / 'pending_trial.json').exists(),
        'review_excludes_only_five_procedurally_unverified_replay_originals': len(subset) == 24,
        'review_retains_all_four_nonresponses': reviewed['counts']['nonresponse_trials'] == 4,
        'all_five_confirmed_replay_retries_present': confirmed <= subset_ids,
        'original_trial_frame_metadata_and_operator_evidence_hashes_unchanged':
            all(file_hash(RUN / name) == digest for name, digest in hashes.items()),
    }
    assert all(checks.values()), checks
    document = dict(
        generated_at_utc=datetime.now(timezone.utc).isoformat(), run_id=config['run_id'],
        scope='SINGLE_PERSON_PILOT_NOT_OFFICIAL_ACCURACY', completion=raw['completion'],
        raw_all_attempts=raw,
        operator_reviewed_subset=reviewed,
        excluded_from_secondary_view_only=sorted(excluded),
        exclusion_reason='Operator reports paused replay or direct real face in original series; cannot identify individual violations. Raw rows/ground truth retained unchanged.',
        confirmed_replay_retry_ids=sorted(confirmed),
        adjudication_basis='Participant self-report; numeric logs cannot independently establish physical presentation or continuous playback.',
        checks=checks, input_sha256=hashes, per_trial=details,
        limits=[
            'One participant P01, one webcam, correlated repeated presentations and reused source media.',
            'Pilot only. Formal 80-trial test NOT_EVALUATED; no cross-person or domain-generalization claim.',
            'Planned 60 cm, normal lighting and zero angle were not physically measured; setup guidance changed position/size.',
            'Phone photo/replay original media are E/V sources; paper source hash unavailable and may have been reused from earlier pilot.',
            '120-second replay helper repeats the original clip by stream copy; it is not a new independent source.',
            'Unknown/no-face are retained nonresponses, not correct spoof classifications. Retries do not erase failures.',
            'Only passive PAD plus temporal classifier; identity, active challenge, authorization and motor commands not evaluated.',
            'No model/checkpoint/preprocessing/threshold/quality/temporal parameters changed; no retraining.',
            'No webcam raw images/video saved. Timing starts at host arrival, not sensor exposure.',
            'This series is not a controlled before/after ablation against the historical pilot.',
        ])
    private_json(RUN / 'reviewed_metrics.json', document)
    private_json(RUN / 'measurement_integrity_checks.json', dict(checks=checks, input_sha256=hashes))
    lines = [
        '# Kết quả PAD với P01 — 10/12/2026', '',
        f"Run `{config['run_id']}`. Đã thử **20/20 ID kế hoạch**, giữ **9 retry**, tổng **29 attempt / {len(frames)} frame**. Hoàn tất lịch thử không có nghĩa đã đạt accuracy hoặc validation.", '',
        'Phạm vi: passive MiniFASNetV2 + temporal_negative_latch. Giữ nguyên checkpoint, preprocessing, quality gate và threshold. Không train; không kiểm tra danh tính, active challenge hay cấp quyền.', '',
        '## Kết quả mọi attempt (giữ cả lỗi chất lượng)', '',
        '| Loại | Attempt | LIVE | SPOOF | UNKNOWN | NO_FACE | ERROR |',
        '|---|---:|---:|---:|---:|---:|---:|',
    ]
    for attack, name in [('NONE', 'Người thật'), ('PRINT', 'Ảnh in'),
                         ('PHONE_PHOTO', 'Ảnh điện thoại'), ('REPLAY_VIDEO', 'Video phát lại')]:
        group = [r for r in trials if r['attack_type'] == attack]
        counts = Counter(r['final_decision'] for r in group)
        lines.append(f"| {name} | {len(group)} | " + ' | '.join(str(counts[label]) for label in DECISIONS) + ' |')
    lines += ['', '## Điều kiện video và mẫu số', '',
        '**5 lượt video gốc T04_P01_001–005 có điều kiện chưa xác minh**: người thử xác nhận có lúc video dừng hoặc mặt thật lọt vào nhưng không nhớ lượt nào. Cả 5 kết quả SPOOF vẫn có trong CSV và thống kê toàn bộ; không dùng chúng để khẳng định 5 replay đúng quy trình.', '',
        '**5 retry T04_P01_001_R001–005_R001** dùng video 120 giây lặp cùng nguồn. Người thử xác nhận sau phiên: video chuyển động liên tục, mặt thật ngoài khung; cả 5 là SPOOF, chưa từng passive/temporal LIVE. Đây là xác nhận của người thử, không phải kiểm chứng độc lập bằng video lưu.', '',
        'Thống kê thứ hai gồm **24 attempt theo điều kiện người thử khai báo**, loại riêng 5 video gốc khỏi mẫu số; giữ đủ 4 non-response và mọi retry khác. Không xóa hay đổi ground truth của bất kỳ dòng nào.', '',
        '| Chỉ số | Mọi 29 attempt (theo nhãn gốc) | 24 attempt sau xét điều kiện |',
        '|---|---|---|']
    metric_names = [('apcer_print_percent','APCER ảnh in (binary)'),
                    ('apcer_phone_photo_percent','APCER ảnh điện thoại (binary)'),
                    ('apcer_replay_video_percent','APCER replay (binary)'),
                    ('bpcer_percent','BPCER (binary)'),
                    ('apnrr_percent','APNRR (giả mạo không phản hồi)'),
                    ('bpnrr_percent','BPNRR (người thật không phản hồi)'),
                    ('attack_accept_rate_percent','Từng temporal LIVE khi giả mạo'),
                    ('bona_fide_denial_rate_percent','Người thật chưa từng temporal LIVE')]
    for key, name in metric_names:
        cells = []
        for view in (raw, reviewed):
            ratio = view['denominators'][key]
            value = view['metrics'][key]
            cells.append(f"{ratio['numerator']}/{ratio['denominator']} = {value:.2f}%" if value is not None else 'N/A')
        lines.append(f"| {name} | " + ' | '.join(cells) + ' |')
    lines += ['', 'APCER/BPCER chỉ tính lượt trả LIVE/SPOOF. Non-response không được tính là SPOOF đúng; không suy diễn accuracy 100% từ các tỷ lệ binary bằng 0. Không quan sát attack LIVE trong các lượt đã đo không chứng minh không thể lọt giả mạo.', '',
        '## Hiệu năng', '',
        '| Đại lượng | Toàn bộ | Sau xét điều kiện |', '|---|---:|---:|']
    for name, getter in [
        ('FPS xử lý tổng hợp', lambda t: t['fps_processed']),
        ('PAD inference p95 (ms, chỉ frame có score)', lambda t: t['inference_ms']['p95']),
        ('Pipeline p95 (ms, không acquisition/UI/I/O/decision)', lambda t: t['pipeline_ms']['p95']),
        ('Temporal decision p95 (ms)', lambda t: t['decision_ms']['p95']),
        ('Cửa sổ trial trung bình (ms)', lambda t: t['decision_window_ms']['mean'])]:
        lines.append(f"| {name} | {getter(raw['timing']):.3f} | {getter(reviewed['timing']):.3f} |")
    live_delays = [d['first_binary_from_first_quality_arrival_ms'] for d in details
                   if d['ground_truth'] == 'LIVE' and d['first_binary_label'] == 'LIVE']
    distribution = _distribution(live_delays)
    lines += ['', f"Các lượt người thật có LIVE: độ trễ quyết định đầu tiên tính từ host arrival của frame đầu đủ quality: n={distribution['samples']}, min={min(live_delays)} ms, median={distribution['p50']:.1f} ms, max={max(live_delays)} ms. Không phải sensor-to-command. `decision_latency_ms` gốc khoảng 8 giây là thời gian cửa sổ trial, không phải lần quyết định đầu.", '',
        '## Non-response và lỗi còn lại', '',
        '- T01_P01_001: UNKNOWN; 180/180 frame thiếu context dù mặt đủ nét. Mặt lớn và sát mép trên khiến crop tối thiểu 2.0 không vừa hình. Retry hướng dẫn lùi/đứng giữa thành LIVE; không hạ gate hoặc sửa crop.',
        '- T01_P01_004 cuối LIVE nhưng quyết định đầu mất 4296 ms từ frame đủ quality đầu tiên: 69/140 frame INSUFFICIENT_CONTEXT làm đứt chuỗi ổn định. 71 frame có score đều LIVE; không có SPOOF hoặc veto. Cần cải thiện bố trí/cảnh báo crop trước đo; không thể coi độ trễ đã ổn định chỉ vì final LIVE.',
        '- T03_P01_001: NO_FACE; 152/152 frame không phát hiện mặt. Sau hướng dẫn phóng ảnh/đặt điện thoại vào giữa, retry SPOOF; giữ lượt NO_FACE.',
        '- T02_P01_004 và 005: UNKNOWN vì SMALL_FACE/LOW_QUALITY. Sau đưa giấy gần hơn, hai retry SPOOF; giữ cả hai UNKNOWN.',
        '- Các replay retry đầu vẫn nhiều frame LOW_QUALITY dù cuối trial SPOOF. Chưa chứng minh đã giải quyết blur/quality theo mọi điều kiện.', '',
        '## Kiểm tra tính toàn vẹn và giới hạn', '',
        f"Đã replay nhân quả toàn bộ {len(frames)} frame bằng Temporal Decision gốc, đối chiếu từng prefix và trạng thái cuối. Fingerprint code/config/model/environment khớp; không pending trial; SHA256 các CSV, manifest và sidecar không đổi khi lập báo cáo. Xem measurement_integrity_checks.json.", '',
        'Bộ regression phần mềm gần nhất cùng mã nguồn: 640/640 PASS, ghi trong docs/evidence/collection-quality-tests.txt. Đợt này chỉ đo webcam và kiểm tra tính toàn vẹn, không sửa thuật toán; không coi unit test thay thế thử nghiệm thật.', '',
        *['- ' + limit for limit in document['limits']], '',
        'Dữ liệu chi tiết: reviewed_metrics.json (hai cách thống kê, từng trial, lý do, timing và SHA256); metrics.json/REPORT.md là báo cáo tự động toàn bộ theo nhãn gốc. Các snapshot trước đó là lịch sử, không phải số liệu kết thúc.', '',
        'Bước tiếp theo: chốt quy trình/thiết lập hình ổn định và thu bộ test độc lập theo TEST.md khi có nguồn mới; không dùng lại pilot này làm test chính thức hoặc tự đổi ngưỡng để có kết quả đẹp.', '',
    ]
    write_text('REVIEWED_REPORT.md', '\n'.join(lines))
    print(json.dumps(dict(checks=checks, reviewed_counts=reviewed['counts'], timing=reviewed['timing'],
                          first_live_delays_ms=live_delays), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
