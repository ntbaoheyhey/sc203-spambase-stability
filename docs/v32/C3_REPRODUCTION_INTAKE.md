# C1 tiếp nhận replay H5 và đường tái lập Paper A

C3-017 tại commit `bb7cd2b05afcd0cec66efd87995ebdc68a5c957c` đã tái chạy nguồn H5 nguyên bản trên Kaggle trong clean clone của source snapshot được chuyển qua package. [Receipt C1](../../outputs/v32/provenance/c3_reproduction_intake.json) kiểm 5 input pins, 3 output hashes, source/AST/payload tại submission và exact ref `vanthinhh/sc203-c3-reproduce-h5-r1`: COMPLETE, private version 1, source SHA khớp. C1 chỉ đọc metadata và hash.

Hai artifact khoa học khớp nguyên bytes với H5 gốc: table SHA256 `844711fc2d85b2170d397dc1dab3f3b4949e3ca17b0327f7bad6e706075f0c55` và source-deltas SHA256 `64bf3e02fe680a0836c0df94d9c9d48cf29d854da9fa762e87d4af157bbf033a`. Cả 20 trường khoa học được kiểm đều khớp. Result của replay có SHA256 `325b96368f872f2cd5e12bacc1eaa545781d4914a35767be469bfef59d96cc31`; thời gian chạy và metadata transport được giữ riêng.

Nguồn H5 gốc ở commit `0312f24e0a1d0192b0995553d70daed64072c0e3`; run.py SHA256 `0db5c07e58d67a7b88bf546a7b3d16a9abb2fabf6f764485df38c515a62647bc`. [Script kiểm C1](../../scripts/v32/review_c3_reproduction.py) xác nhận payload chứa đúng nguồn và reference result. [Báo cáo C3 tại pin](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/bb7cd2b05afcd0cec66efd87995ebdc68a5c957c/docs/lanes/c3/REPRODUCTION_VERIFICATION.md).

Đây là tái lập nguyên mã của một bảng từ scalar đã lưu. Không có estimator độc lập mới, không tái tạo waveform/scorer, không clone private GitHub và không chứng nhận toàn paper. H5 vẫn là kiểm target-superiority hồi cứu cho family 6; compound WIN FWER chưa xác lập, verdict K không đổi.

C1 đáp ứng C3-016 bằng [hướng dẫn hiện hành](PAPER_A_REPRODUCTION.md), liên kết từ [README](../../README.md), cùng [contract máy đọc được](../../outputs/v32/reproduction/h5_contract.json). Hướng dẫn khóa source/reference commit, input/version/hash, runtime/ABI, cách thực thi và thu evidence đã COMPLETE. C1 chỉ kiểm cú pháp, pins và links; các lệnh trong hướng dẫn chưa được thực thi end-to-end. Không submit lại H5 hoặc coi tài liệu mới là bằng chứng private-repository reproduction.

Việc tiếp nhận không là merge lane hay scientific admission. N/no V/T/confirm, test60 chỉ localisation và F8 trống giữ nguyên; PDF/report đã kiểm không render lại.
