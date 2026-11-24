# K2/K3/K5/K6 — thực thi scale sau lựa chọn pilot

17/11/2026, trước aggregate pilot các item này. Giữ nguyên mọi tiêu chí trong prereg từng item và K6_DEPLOYABLE_IMPLEMENTATION.md. Đây là phần thực thi gate đã khóa, không thay thiết kế sau kết quả.

Chỉ mở khi aggregate16 nguồn COMPLETE/hash verified có hành động scale đúng item; K6 phải là deployable-pilot, không dùng oracle làm phương pháp. Giữ arm và guidance đã chọn trên8 nguồn đầu. Chia48 nguồn còn lại của cohort64 đã khóa thành ba block16 theo đúng thứ tự. Không dùng lại pilot để gọi nguồn mới. Phép xác nhận cuối dùng source_ids[8:] gồm56 nguồn; all64 chỉ mô tả.

Mỗi block mới chạy baseline và một arm đã chọn. K2 giữ hard/peak hoặc limiter cùng FFmpeg/hash/options; carry factorial đã đo trên pilot chỉ là diagnostic, không chạy lại ở scale. K3 giữ B645 và pad đã chọn, hai bảng common/full; raw last3s trên full là primary. K5 giữ U10 và mesh đã chọn,10NFE. K6 giữ zero_g1 và reference/guidance đã chọn; self dùng chính zero_g1 làm pass1, lưu SHA/run_id và tính toàn bộ thời gian pass1 vào runtime. Không dùng C cho generation. Config và source model/core/adapter phải khớp pilot; K6 giữ cả default batch/stitch fields của pilot.

Hai GPU kiểm neutral-adapter tensor identity với engine gốc trên nguồn đầu mỗi worker, barrier trước arm đã chọn. Registry32 science rows+2 identity controls; không chạy lại16 pilot đã DONE. Staging và GPU package chỉ tạo sau gate; quota thật, cap và exact-ref guard vẫn bắt buộc.

Scorer dùng nguyên implementation/preprocessing ghim. Raw common/full support không đổi giữa pilot và scale. Aligned vẫn lấy giao support của các arms trong part: pilot có mọi variants, scale chỉ baseline+chosen; vì vậy bảng aligned ghi rõ arm set và khác biệt giao support, chỉ là sensitivity, không quyết định WIN. Không chấm lại audio pilot để thay support sau khi đã DONE. Whole FAD vẫn cohort-level, pinned implementation,10000 paired source draws/seed20261117; raw/aligned cùng draws và thứ tự56 nguồn, không làm tròn embeddings. Scale final còn cần worker aggregate/FAD/merge56, chưa coi mã inference là hoàn tất science.

Tám fixtures metadata trên Kaggle kiểm ba block rời nhau, đủ48 mới, confirm56 không chứa selection8, từ chối KILL/duplicate/order đổi/selection đổi/oracle arm, giữ variant đúng mỗi item. Mac chỉ AST/package/hash. Không launch scientific scale khi thiếu gate hoặc fixtures.
