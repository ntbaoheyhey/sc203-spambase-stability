"""Finalize the already-reviewed M1 evidence at the user's exact freeze time."""
from datetime import datetime,timezone,timedelta
import hashlib,json,shutil,subprocess
from pathlib import Path
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert not Path('STOP').exists() and not Path('../../STOP').exists()
assert shutil.disk_usage('.').free>=50_000_000_000
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='research-v5-panel'
now=datetime.now(timezone.utc)
assert now>=datetime(2026,11,17,16,59,tzinfo=timezone.utc), 'Do not freeze before 17/11 23:59 VN'
target=Path('outputs/v25/provenance/m1_freeze.json');assert not target.exists(), 'Freeze is immutable; inspect existing receipt'
review_path=Path('outputs/v25/provenance/m1_review_complete.json');review=read(review_path)
assert review['status']=='READY_FOR_DEADLINE_FREEZE' and not review['frozen']
assert review['all_full40_aggregates_complete'] and not review['extension_needed']
table_path=Path('outputs/v25/ear_validation_table.json');table=read(table_path)
assert table['pair_eligible_by_domain']==review['adopted_pairs_by_domain']=={'vocal':[],'no_vocal':[]}
assert table['adopted_ears_by_domain']==review['adopted_ears_by_domain']
for row in review['aggregates'].values():
    assert row['coverage_sources']==40 and row['present']=='NA'
    for name in ['result','validation']:
        pin=row[name];m=read(pin['manifest']);assert m['status']=='COMPLETE' and m['end_utc']
        assert sha(pin['path'])==pin['sha256']
        assert any(o['path']==pin['path'] and o['sha256']==pin['sha256'] for o in m['outputs'])
extras={}
for code,job,root in [('E2m','ear-pair-e2m-full-aggregate-r1','ear-pair'),('EINT','ear-pair-intelligibility-cap-analysis-r1','asr-cap-analysis')]:
    folder=Path('outputs/v25/jobs')/job;m=read(folder/'manifest.json');result=folder/'collected'/root/'result.json'
    assert m['status']=='COMPLETE' and m['end_utc']
    assert any(o['path']==str(result) and o['sha256']==sha(result) for o in m['outputs'])
    observed=read(result)['n_sources'];assert observed==(40 if code=='E2m' else 4)
    extras[code]=dict(manifest=str(folder/'manifest.json'),result=str(result),result_sha256=sha(result),
                     coverage_sources=observed,expected_sources=40,
                     status='NO_ADOPTED_PAIR' if code=='E2m' else 'UNVALIDATED',present='NA')
extras['E10']=dict(coverage_sources=0,expected_sources=40,status='UNVALIDATED',present='NA',reason='Fixtures only; no music validation')
freeze=dict(review,frozen=True,status='DONE_WITH_GAPS',frozen_utc=now.isoformat(),
 deadline_utc='2026-11-17T16:59:00+00:00',extension_used=False,adopted_pairs=[],
 review_receipt=dict(path=str(review_path),sha256=sha(review_path)),
 validation_table=dict(path=str(table_path),sha256=sha(table_path)),other_codes=extras,
 no_vocal=dict(status='UNVALIDATED',coverage_sources=0,expected_sources=40,present='NA'),
 fallback='W4 descriptive taxonomy with zero confirmed groups; all unmeasured presence remains NA',
 protocol_sha256=sha('docs/v25/MACHINE_LISTENING_PROTOCOL_v2.md'),
 request_sha256=sha('docs/v25/REQUEST_v25l_SESSION.md'),scientific_computation=False)
validation_path=Path('docs/v25/MACHINE_LISTENING_VALIDATION.md')
previous_validation=validation_path.read_text()
assert '## M1 — đã chốt' not in previous_validation
stamp=now.astimezone(timezone(timedelta(hours=7))).strftime('%d/%m/%Y %H:%M:%S VN')
summary='\n'.join([
 '## M1 — đã chốt: DONE WITH GAPS',
 'Đã chốt lúc '+stamp+'; không dùng gia hạn. E1–E9/E2m đều có aggregate 40/40 nguồn TRAIN có giọng hát.',
 'Không có cặp bộ phát hiện được nhận ở vocal hoặc no-vocal. E5 có tai ViSQOL đạt nhưng primary báo sai 18,5%; E7/E8/E9/E2m có primary đạt nhưng thiếu tai thứ hai đạt chuẩn.',
 'EINT chỉ pilot 4 nguồn, E10 chỉ fixtures, no-vocal chưa validate. Mọi presence thiếu điều kiện giữ NA, không phải absent; không cộng hoặc trung bình AUC theo shard.',
 'Các dòng ADOPTED trong bảng chi tiết bên dưới chỉ ghi tai riêng lẻ qua TRAIN gate; chúng không cho phép tạo nhãn khi chưa có cặp độc lập. Raw worker verdict và bảng JSON được giữ nguyên.',
 'Tiếp W4 mô tả theo quy tắc đã khóa, với không nhóm lỗi được xác nhận. Không thêm family/version/threshold hoặc thử tai mới.',
 'Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.',
 'Receipt bất biến: `outputs/v25/provenance/m1_freeze.json`.',
 ''])
heading,body=previous_validation.split('\n',1)
frozen_validation=heading+'\n\n'+summary+'\n'+body.lstrip('\n')
freeze['validation_document']=dict(path=str(validation_path),
 previous_sha256=sha(validation_path),sha256=hashlib.sha256(frozen_validation.encode()).hexdigest())
outbox=Path('docs/v25/CHAT_OUTBOX.md')
entry='\n'.join([
 '## M1 — chốt 17/11/2026 23:59 VN',
 'Đã kiểm: E1–E9 và E2m có aggregate đủ 40/40 nguồn TRAIN; không có cặp adopted ở vocal hoặc no-vocal.',
 'Tai riêng lẻ đạt: E5 ViSQOL; E7/E8/E9/E2m primary. Không dùng tai riêng lẻ để gán hiện diện.',
 'Coverage E1/E2/E3/E4/E5/E6/E7/E8/E9/E2m: mỗi mã 40/40; EINT pilot 4/40; E10 0/40; no-vocal 0/40.',
 'Đã kiểm: EINT/E10/no-vocal UNVALIDATED; mọi nhãn thiếu điều kiện giữ present = NA, không phải absent.',
 'Không dùng gia hạn; không thêm họ tai, phiên bản hoặc ngưỡng. Receipt: outputs/v25/provenance/m1_freeze.json.',
 'R1 sẽ nói rõ tín hiệu một tai chưa đủ xác nhận; riêng E5 fail báo sai dù tai ViSQOL đạt. Không có ba nhóm xác nhận.',
 'Giả định kế hoạch: W4 mô tả với lựa chọn rỗng; tiếp tục Phase A và giao R1 kèm các giới hạn. Không nghe bằng người.',
 ''])
validation_path.write_text(frozen_validation)
outbox.write_text(entry+'\n'+(outbox.read_text() if outbox.exists() else ''))
state=Path('docs/v25/STATE.md');lines=state.read_text().splitlines()
for i,line in enumerate(lines):
    if line.startswith('M1 review '):lines[i]='M1 DONE WITH GAPS, chốt '+stamp+'; E1–E9/E2m full40, không pair, present = NA; không gia hạn.'
    if line.startswith('Sau freeze '):lines[i]='Tiếp W4: prepare_w4.py full --frozen-gap outputs/v25/provenance/m1_freeze.json --metadata-receipt outputs/v25/provenance/w3_score_metadata_full192-r1.json; commit trước dispatcher.'
assert len(lines)<=20;state.write_text('\n'.join(lines)+'\n')
milestones=Path('docs/v25/MILESTONES.md');lines=milestones.read_text().splitlines()
for i,line in enumerate(lines):
    if line.startswith('| M1 ears '):lines[i]='| M1 ears | 17/11 23:59 | DONE WITH GAPS | Đã chốt '+stamp+'; E1–E9/E2m 40/40, không adopted pair; không gia hạn; m1_freeze.json |'
    if line.startswith('| W2 presence '):lines[i]='| W2 presence + attribution | 19/11 23:59 | ON TRACK | Gap đã chốt: không adopted pair, không đo presence; chờ W4/export ghi NA và lý do cho từng dòng |'
milestones.write_text('\n'.join(lines)+'\n')
with target.open('x') as stream:stream.write(json.dumps(freeze,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(dict(milestone='M1',frozen=True,path=str(target),adopted_pairs=[],scientific_compute=0)))
