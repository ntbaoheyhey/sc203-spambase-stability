"""Receipt-based current handoff; supersedes stale authorization prose only."""
from common import *
import shutil


def main():
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx=launch('semantic-r2-v2-'+stamp,'scripts/v15/semantic_checkpoint_r2_v2.py',device='local-report')
    lock=mutex('semantic-handoff')
    dest=OUT/('checkpoint-r2-v2-'+stamp);dest.mkdir()
    for name in ['HANDOFF_v15.md','BACKLOG_STATUS.md']:
        shutil.copyfile(DOCS/name,dest/('previous-'+name))
    states={}
    for shard in [1,2]:
        folder=OUT/f'mps-shard-s{shard}'
        completed=len(list(folder.glob('baseline/*/receipt.json')))
        status='inference_complete_pending_metrics' if (folder/'completion.json').exists() else ('in_progress' if folder.exists() else 'not_launched')
        if not (folder/'completion.json').exists():
            failures=list(folder.glob('result-*.json'))
            if failures:status=read(failures[-1])['status']
        states[str(shard)]={'completed':completed,'status':status,'expected':237}
    stages={}
    for name,path in [('original_clap','original-clap-preflight/result.json'),('baseline474','r2-alt-cpu-metrics/result.json'),
                      ('P1_metrics','p1-full-cpu-metrics/result.json'),('P1_statistics','p1-full-statistics/result.json'),
                      ('controller','r2-continuation-result.json')]:
        p=OUT/path
        stages[name]=read(p)['status'] if p.exists() else 'pending_or_running'
    summary=OUT/'r2-alt-analysis-adapter/r2-analysis/summary.json'
    stages['R2_tables']='complete' if summary.exists() else 'pending_or_running'
    budget=read(OUT/'reports-checkpoint2/budget.json')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    verified=f'''# Bàn giao v15 — tiếp tục, chưa Final Z

Cập nhật UTC: {now()}. HEAD {head}; nhánh research-v5-panel. Hạn 2026-11-09 00:00Z (07:00 Việt Nam), STOP không tồn tại khi lập bản này.

## Verified

- Đã AGREED hai quyền s1-create/MPS tại 24f6001; kiểm tương đương MPS đạt8/8. Bổ sung metric trước chạy ở fd1138e.
- Người dùng cho phép chấm Copy/SonicMaster cố định trên474 trước freeze; receipt baseline474-user-approval.json, bổ sung ae196df. Không dùng83test hoặc62consumed để fit/chọn/tune. P1 chỉ247train+82val; phương pháp mới trên83 vẫn khóa đến FROZEN_SELECTION thật.
- s1 private create lần2 đã thành công; remote hash chưa đạt vì SDK xử lý302 lỗi. s2 verify403 dừng nhánh. Không retry, không có Kaggle R2 submission mới.
- MPS s2: {states['2']['status']}, {states['2']['completed']}/237. MPS s1: {states['1']['status']}, {states['1']['completed']}/237. Mỗi shard nguyên vẹn, tuần tự, DEVICE DEVIATION; inference giữ2slot CPU và không chấm target.
- Trạng thái các phần phụ thuộc: {json.dumps(stages,ensure_ascii=False)}. Đọc receipt thực để xác định phần nào đã hoàn tất; không suy từ tiến trình đã launch.
- Scorer329 lọc roster trước mở audio; 8 kiểm phạm vi PASS. CLAP gốc phải đạt đối chiếu upstream trên synthetic và8validation trước474. Alpha1 trong P1 tính đúng biểu thức float32 đã khóa, không lấy sóng model thay phép trộn.
- P13v2 PASS, core+48F1; Apollo/DSP đủ64validation và không đạt gate cải thiện. Bộ nghe24main+2training/156WAV QA PASS, hướng dẫn pilot sẵn, chưa có dữ liệu người. WS6 oracle64 hoàn tất; WS7 có21nguồn mới toàn văn.
- Phụ lục riêng2trang/46mụcQA đã push a939864 trước hạn; phản ánh trạng thái trước quyềnR2 mới. Gói thứ Hai v14 giữ nguyên. Sai lệch nhịp bàn giao lịch sử đã ghi ở OPERATIONAL_DEVIATIONS.md.

## Ledger / intents

Aajayagh {budget['by_account']['aajayagh']:.12f}; lquangnhtt {budget['by_account']['lquangnhtt']:.12f}; tổng {budget['total_t4_hours']:.12f}/60T4h, gate58. Không còn reservation GPU. Mọi intent upload/create đã tiêu thụ, không phát lại. Controller local chỉ nối tiếp các bước được phép; kiểm status/hash trước mở bước sau, không có retry, test83 phương pháp mới hoặc FinalZ tự động.

## Assumed / chưa xác minh

Không suy MPS8/8 thành bitwise equivalence toàn474 hoặc KaggleR2. Không có kết quả mới nếu receipt chưa hoàn tất. Chưa khóaN nghe, chưa xác minh CFP2027. Handoff này không kết luận đạt acceptance và không sửa các FAIL lịch sử.

## Bước tiếp theo chính xác

Kiểm controller/worker hiện hữu, không launch trùng. Khi s2 xong, s1 kiểm lại gate rồi chạy. Sau đủ2shard: CLAP gốc preflight → metric baseline474 → bảng tái lập và P1metrics329 → P1statistics. Chỉ xử lý M3full nếu gate hợp lệ; không tạo freeze để mởtest. Rà report/paper/phụ lục theo kết quả mới, commit/push chỉ research-v5-panel và bodyPR4 giữ draft/unmerged. Handoff tối đa75phút, FinalZ chỉ sau hạn hoặc STOP.
'''
    backlog=(dest/'previous-BACKLOG_STATUS.md').read_text()
    backlog=re.sub(r'Cập nhật UTC: [^.]+\.[^\n]*',f'Cập nhật UTC: {now()}. DONE có receipt; BLOCKED không tự đồng nghĩa acceptance PASS.',backlog,count=1)
    backlog=backlog.replace('chờ hai shard MPS; chưa freeze/test83','baseline474 đã được phép; pipeline local đang tiến hành; P1 chỉ329, phương pháp mới test83 vẫn khóa')
    for name,value in [('HANDOFF_v15.md',verified),('BACKLOG_STATUS.md',backlog)]:
        (DOCS/name).write_text(value);(dest/name).write_text(value)
    put(dest/'state.json',{'utc':now(),'head':head,'shards':states,'stages':stages,'budget':budget['by_account'],
                          'fixed_baseline474_authorized':True,'new_method_test83_authorized_before_freeze':False,'final_z':False})
    due=DOCS/'handoff/REMINDER_DUE'
    if due.exists():due.rename(DOCS/'handoff'/('REMINDER_ACK_'+stamp))
    record(ctx,'v15_semantic_r2_v2_'+stamp,list(dest.iterdir()))
    print(dest)


if __name__=='__main__':main()
