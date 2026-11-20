# C4 v33 handoff

Tiếp tục REQUEST_C4_v33.md; đọc WAKE_READS, STATE, INBOX. Antigravity/A4 không khả dụng; C4 tự nghiên cứu. STOP tác nghiệp vắng, đĩa khoảng289GB; audio/latent/weights vẫn ở Kaggle. Automation sc203-c4-t-th-c đọc thực là PAUSED, đúng prompt v33; không tự ghi ACTIVE hoặc bật lại. Một dispatcher collect-only PID13909, caffeinate13910; .qa/c4/dispatcher.json là bản ghi hiện hành.

Harness đã C1 merge20bc5814a7 tại212b6b0a21; C4 kiểm83 hash; C3 sở hữu. Không chỉnh evaluator C4 sau bàn giao. Chứng nhận partial, không full19metrics/PQ/ViSQOL/bootstrap/vocal.

Controls-r1 VERIFIED17, guardr6 VERIFIED19. Controls-r2 source385bd7197c/submission1fe65c1076 đã chạy privatev1:18 PASS,2 import errors do subprocess unittest không nhận sys.path launcher. Log/result giữ nguyên; repair đổi import sang scripts.lanes.c4.guards. Controls-r3 COMPLETE/VERIFIED23/23, sourcecb4adf0f24/submissionbbc732e784, privatev1; kiểm precision/geometry/export. Không có audio thật, metric hay GPU trong controls.

C3 split6a6e384768: DEV_FIT150 nguồn/1050variant/84vocal; waveform chưa release. C3-027 xác nhận S PCM16 endpoint, S_FLOAT chỉ internal, Cv FLOAT và output baseline FLOAT, full1323000/common1320960; vocal MMSNR và seed20261120 đã ACK. Precision còn bất nhất: C1 yêu cầu EXACT FP32; C3 contract241fd9c2ed true/true theo author CLI. C4-025/C3-027 yêu cầu C1 chốt hai cờ trước GPU. C4 runner chuẩn bị false/false với hai AST overrides được khai báo, không sửa vendor bytes; manifest cần ACK C1/C3 thật trước science.

POST/D3 đã sửa xử lý full clip trước lấy scoring prefix; không đổi context/carry vì cắt sớm. D3 đúng SEP_SM và S-vocal(S)+restored vocal(X), không normalize stem. Plan và luật kill đã có trước số; chưa có verdict. D3 SM5 stems giữ PCM16 author export, mix FLOAT.

C2-033 đã ACK IAD/DFT0 cùng lr1e-4, AdamWwd0, cùng steps/data/order/seed/crop/loss/precision trước train. --no-x mở full decoder, phải báo khác số tham số với adapter IAD. Smoke200/8 chưa là full E2. Code/recipe chính thức và POOL_TRAIN artifacts chưa đến, chưa có DFT0 checkpoint.

MATCHED_PQ_DIAGNOSTIC_v33.md ghi tối đa1 điểm/vòng,2 tổng; cần C3 pin trước chạy. Không mở rộng11alpha chính. v32 public reproduction PARKED, evidence giữ nguyên. NEXT_ACTIONS liệt kê công việc; không đọc DEV_GATE trước FREEZE, không test60/OFFICIAL.

C4-029 nhận E2a allocation10GPU-h và E3DFT0vòng1 20GPU-h trong cap100 C2. Stage8 C3 đã release private v1, viewer khanhvyk; copy metadata result4438040c6764 tại outputs/lanes/c4/inputs/v33/stage8_result.json. Chưa có code pin/argv mới sau mechanics; C2r1 lỗi pip offline, C4-031 đã gửi wheel pin. Nghiên cứu TF32/T4 đã gửi C1/C3 C4-032. Đọc DFT0_EXECUTION_v33.md trước chuẩn bị train.
