"""Preserve a fresh semantic R2 handoff without final acceptance."""
from common import *
import shutil


def main():
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx=launch('semantic-r2-'+stamp,'scripts/v15/semantic_checkpoint_r2.py',device='local-report')
    guard=mutex('semantic-handoff')
    dest=OUT/('checkpoint-r2-'+stamp);dest.mkdir()
    for name in ['HANDOFF_v15.md','BACKLOG_STATUS.md','NEEDS_HUMAN.md']:
        shutil.copyfile(DOCS/name,dest/('previous-'+name))
    approval=read(OUT/'r2-authorization/user-approval.json')
    assert all(approval['permissions'].values())
    eq=read(OUT/'mps-equivalence8/result.json')
    created=read(OUT/'s1-create-attempt2/result.json')
    verified=read(OUT/'s1-create-attempt2/verification/result.json')
    states={}
    for shard in [1,2]:
        folder=OUT/f'mps-shard-s{shard}'
        count=len(list(folder.glob('baseline/*/receipt.json')))
        completion=folder/'completion.json'
        states[str(shard)]={'completed':count,'expected':237,'status':'inference_complete_pending_metrics' if completion.exists() else ('in_progress' if folder.exists() else 'not_launched')}
    budget=read(OUT/'reports-checkpoint2/budget.json')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    handoff=f'''# Bàn giao v15 — tiếp tục, chưa Final Z

Cập nhật UTC: {now()}. HEAD `{head}`, nhánh `research-v5-panel`; hạn 2026-11-09 00:00Z (07:00 Việt Nam). STOP không tồn tại.

## Verified

- Người dùng AGREED cho cả S1_CREATE_ONE_MORE_ATTEMPT và MPS_FLOAT32_POSITIONAL_EMBEDDING; receipt r2-authorization/user-approval.json. Bổ sung prospective `PREREG_v15_R2_AUTHORIZED.md` đã commit ở 24f6001 trước output.
- S1 attempt2/2: owner listing mới xác minh không tồn tại; upload và create private HTTP200, trả ref đúng. Xác minh owner/file list đạt, nhưng SDK xử lý DownloadDataset HTTP302 thành JSONDecodeError, chưa có remote hash. Receipt s1-create-attempt2/verification/result.json; không gửi lại create hoặc nhánh xác minh.
- S2 Kaggle vẫn BLOCKED vì verify403; không retry. Chưa submit R2 lên Kaggle, chi phí R2 T4 mới bằng0.
- MPS đạt8/8 đúng mẫu khóa, mọi mel/MR/LSD trong tolerance v14. Dự toán {eq['shard_estimate_hours']:.6f}giờ/shard, dưới10giờ. Chạy nguyên shard theo thứ tự s2 rồi s1 nếu gate còn hợp lệ; nhãn DEVICE DEVIATION, hai heavyCPUslot, caffeinate/cắm điện. Chỉ inference, chưa mở target metric/test83.
- MPS s2: {states['2']['status']}, {states['2']['completed']}/237 receipt. MPS s1: {states['1']['status']}, {states['1']['completed']}/237 receipt. Đọc file thực để lấy tiến độ mới; handoff không hứa hoàn tất.
- P13v2 PASS, core+48F1 đủ; P13 cũ vẫn FAIL. Apollo/DSP đủ64validation, không đạt gate cải thiện Pareto. Oracle K4/8/16 đủPQ/CI trên64validation, chỉ thăm dò.
- Bộ nghe đã QA PASS:24main+2training,156WAV; preview không thu điểm. Có PILOT_START_HERE và nhật ký; chưa có người/lịch/dữ liệu pilot, chưa khóaN. Không liên hệ ai.
- Phụ lục riêng2trang đã push a939864,46mụcQA; phản ánh thời điểm trước quyềnR2 mới. Gói thứ Hai v14 giữ nguyên. WS7 có21nguồn mới toàn văn; CFP2027 chưa xác minh.
- Đã ghi sai lệch nhịp handoff ở OPERATIONAL_DEVIATIONS.md; không xóa hoặc tự chấmPASS.

## Ledger / intents

Aajayagh {budget['by_account']['aajayagh']:.12f}; lquangnhtt {budget['by_account']['lquangnhtt']:.12f}; tổng {budget['total_t4_hours']:.12f}/60T4h, gate58. Không có reservationGPU mới. S1 upload/create lần2 đã tiêu thụ; không gửi lại. MPS resume chỉ bỏ qua receipt có hash đúng, intent dang dở phải đối soát, không tự replay.

## Assumed / chưa xác minh

Chưa có đủ hai shard MPS hoặc metric R2; chưa có verdict474, P1-full329, FROZEN_SELECTION hay test83. Không suy equivalence8 thành mọi waveform bitwise giốngT4. Dataset s1 tồn tại private không đồng nghĩa remote hash đạt. Dữ liệu người nghe vẫn thiếu.

## Bước tiếp theo chính xác

Theo dõi s2 hiện có, không khởi động worker trùng; sau hoàn tất kiểm hash, đánh giá lại gate và chạy s1 tuần tự. Chuẩn bị metric/analyzer cho R2-alt ở namespace v15, giữ nguyên các filev8 được khóa và nhãn thiết bị. Đăng ký mọi bổ sung prospective trước tính metric; giữ test83 chưa chấm đến khi freeze hợp lệ. Cập nhật báo cáo/phụ lục bằng bằng chứng mới, commit/push nhánh và bodyPR4 giữ draft/unmerged. Handoff<=75phút, FinalZ chỉ sau hạn hoặc STOP.
'''
    backlog=(dest/'previous-BACKLOG_STATUS.md').read_text()
    backlog=backlog.replace('WS1 s1 | DONE_WITH_LIMITATION | s1-reconcile/outcome.json; thiếu traceback gốc','WS1 s1 | DONE_WITH_LIMITATION | s1-create-attempt2/result.json; private create thành công; thiếu traceback v14')
    backlog=backlog.replace('WS2 s1/R2-alt | BLOCKED | hai ô quyền trống; không create/cast','WS2 s1/R2-alt | IN_PROGRESS | Đã AGREED;8/8MPS đạt;s2 đang chạy;s1 remote hash bị chặn')
    backlog=backlog.replace('WS2 analysis/P1/freeze | BLOCKED | thiếu R2; không freeze/test83','WS2 analysis/P1/freeze | WAITING_INFERENCE | chờ hai shard MPS; chưa freeze/test83')
    backlog=backlog.replace('Cập nhật UTC: 2026-11-08T05:57:34.955764+00:00.',f'Cập nhật UTC: {now()}.')
    needs='''# Việc cần con người

- Hai quyền s1-create/MPS đã được người dùng AGREED và ghi nhận ở `r2-authorization/user-approval.json`; không còn chờ xác nhận hai mục này.
- Pilot nghe nội bộ3–5người: người dùng muốn sớm nhất có thể. Bộ nghe và hướng dẫn đã sẵn; nhóm vẫn cần chỉ định người tổ chức và lịch thực tế. Chưa liên hệ hay tuyển ai; không có dữ liệu người nghe.
'''
    for name,value in [('HANDOFF_v15.md',handoff),('BACKLOG_STATUS.md',backlog),('NEEDS_HUMAN.md',needs)]:
        (DOCS/name).write_text(value);(dest/name).write_text(value)
    put(dest/'state.json',{'utc':now(),'head':head,'shards':states,'s1_create':created['status'],
        's1_verify':verified['status'],'mps_equivalence_8':eq['equivalence_pass'],
        'budget':budget['by_account'],'final_z':False,'supersedes_pending_authorization_handoff':True})
    due=DOCS/'handoff/REMINDER_DUE'
    if due.exists():due.rename(DOCS/'handoff'/('REMINDER_ACK_'+stamp))
    record(ctx,'v15_semantic_r2_'+stamp,list(dest.iterdir()))
    print(dest)


if __name__=='__main__':main()
