# SC203 Music Source Restoration

## Hồ sơ hiện hành: audit SonicMaster và localisation

Bắt đầu tại [hướng dẫn tái lập Paper A](docs/v32/PAPER_A_REPRODUCTION.md): commit nguồn, private input/version/hash, CPython3.13.16 trên Kaggle và bảng H5 có artifact hashes. [Kết quả hiện hành](docs/v30/PAPER_RESULTS_v30.md), [evidence index](docs/v29/PAPER_EVIDENCE_INDEX.md) và [trạng thái C1](docs/v26/STATE.md) ghi phạm vi đã kiểm. C3 đã replay một source snapshot H5; chưa chứng nhận toàn bộ private-repository/README route hoặc toàn bộ paper.

Test60 đã chốt NO_DOMINANT_STAGE; Method B theo prereg là N/no V/T search. F8 trống, official evaluation chưa được phép. Công việc hiện hành không dùng các lệnh pilot hoặc demo bên dưới để mở lại nghiên cứu; mọi compute khoa học chạy trên Kaggle.

## Tài liệu pilot v2/v3 được lưu làm lịch sử

Các kết quả, hướng dẫn Python3.11, `make reproduce` và demo bên dưới thuộc pilot cũ. Entry point Paper A hiện hành nằm ở mục trên; không suy các trạng thái pilot này thành trạng thái K/H/test60 hiện nay.

[![MSR CPU tests](https://github.com/ntbaoheyhey/sc203-spambase-stability/actions/workflows/checks.yml/badge.svg?branch=research-v2)](https://github.com/ntbaoheyhey/sc203-spambase-stability/actions/workflows/checks.yml)

V3 protocol đã commit tại `8b32cdd`, test xác nhận vẫn đóng. `make all`
chạy kiểm tra phần mềm và tái tạo bảng hồi cứu; không chạy suy luận mới và
không chứng minh rubric nghiên cứu ALL PASS. `sh scripts/final_check.sh`
ghi bảng A–J vào `results/rubric_status.csv` và trả exit1 khi còn FAIL/BLOCKED.
`--fast` chỉ trả thành công theo phần mềm, luôn phân biệt trạng thái nghiên cứu.
Mỗi lượt có thư mục riêng và `run.json`. Xem [tiến độ](docs/PROGRESS.md),
[dữ liệu](docs/DATA.md), [protocol](docs/PREREGISTRATION.md).

Nghiên cứu thăm dò đóng góp của khử nhiễu trước tách nguồn và khử vang vocals sau tách nguồn. Chương trình dùng checkpoint công khai của U-Former và X-LANCE; demo xuất tám nhóm nguồn ước lượng. Không bảo đảm tái tạo đúng tệp thô gốc.

## Trạng thái và kết quả

**Pilot đã chạy trên CPU. Chưa huấn luyện hoặc fine-tune mạng mới. Notebook GPU chưa chạy.** Số liệu gốc được giữ nguyên trong `results/`; bản sửa không thay checkpoint, chọn lại mẫu hay chỉnh đầu ra để tăng điểm.

- **Validation: trung bình full−base = −1,30 dB SI-SDR; chỉ 4/12 clip tăng.** Ca xấu nhất `215_DT0`: −11,4 dB.
- Test: +0,136 dB trên tám clip, là mức tăng nhỏ. Endpoint H2 non-blind +0,178 dB; cả hai đều dưới ngưỡng thực dụng +0,5 dB.
- Chỉ **4 clip mỗi điều kiện**; validation dùng lại bốn source clip qua ba điều kiện. Các kết quả chỉ mang tính thăm dò, chưa có kết luận thống kê ở cấp bài hát.
- **Keyboards trong demo gần im lặng**, RMS −102,3 dBFS. Chạy lại đúng nhánh cho cùng các mẫu PCM; chưa có target keyboards để xác nhận chất lượng. Không tăng gain, lọc thêm hoặc thay WAV.

Đọc [báo cáo](report/report.md), [kiểm tra keyboards](docs/KEYBOARDS_AUDIT.md), [trạng thái xác minh](docs/VALIDATION.md) và [quy trình nhóm](CONTRIBUTING.md).

## Cấu trúc

```text
src/msr_lab/       xử lý audio, suy luận, metric và phân tích
tests/             12 test gốc + kiểm tra v2, chạy bằng CPU
configs/           commit và revision cố định
results/           CSV, JSONL, manifest và hình pilot gốc
notebooks/         SC203_MSR_GPU.ipynb
demo/              input và tám WAV gốc, metadata tương đối, trang nghe
report/            báo cáo Markdown và Word v2
docs/              protocol, nguồn, đội nhóm, quyết định và audit
tools/             chuẩn bị upstream, xác minh dữ liệu, dựng báo cáo
```

## Cài đặt và kiểm tra

Chạy các lệnh từ root repo, dùng Python 3.11. Đường dẫn trong metadata tính từ root repo; cài editable để package tìm đúng configs/data/checkpoints.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r environment.lock
python -m pip install --no-deps -e .
make test
make reproduce
```

CI dùng CPU, chạy bộ test mở rộng và kiểm tra checksum/số liệu đã lưu. CI không chạy inference, tải checkpoint hoặc huấn luyện. CI Linux cài Torch CPU trước lock để không tải CUDA. Trên macOS dùng wheel macOS từ lock; không dùng index CPU Linux. Trên CUDA phải khóa runtime trước xác nhận.

## Nghiên cứu v2 và tái lập

**CHƯA DONE theo rubric nghiên cứu.** Giao thức đã commit tại `08a689b`;
chưa mở test xác nhận vì metadata không có song ID và vocals streaming chỉ có
16 clip có target. Xem [giới hạn](docs/BLOCKERS.md), [đăng ký trước](docs/PREREGISTRATION.md),
[tự phản biện](docs/RED_TEAM.md) và [rubric](docs/RUBRIC.md).

```bash
python -m pip install -r environment.lock
python -m pip install --no-deps -e .
make test
make reproduce
sh scripts/final_check.sh
```

`make test` chạy tests CPU, coverage mọi src với ngưỡng90%, lint và hồi quy pilot; `make reproduce`
tái tạo bảng/hình từ CSV điểm đã lưu và phổ đo từ WAV cũ. Đây chưa phải tái lập
raw-audio inference từ đầu (A2 vẫn FAIL). `final_check.sh` trả exit 1 khi còn FAIL.
Song ID và nguồn mở rộng: [SONG_IDS](docs/SONG_IDS.md), [VOCAL_SOURCES](docs/VOCAL_SOURCES.md).
Ablation đảo: [ORDER_VALIDATION](docs/ORDER_VALIDATION.md); chẩn đoán [215_DT0](docs/FAILURE_215_DT0.md).
Các output mới ở `results/v3/<run_id>/`; kết quả tạm tái lập ở `.qa/`.
Không chạy lại test để chọn gate. Bootstrap theo proxy group chỉ là thăm dò.

## Demo

Mở `demo/listen.html` tại máy để nghe. Đọc `demo/README.md` trước khi diễn giải chất lượng. Chạy lại vào thư mục khác:

```bash
python -m pip install -e '.[inference]'
python tools/setup_sources.py
python -m msr_lab.separate --input demo/input.wav --out results/my_demo --device cpu --chunk 5
```

Các WAV là float, giữ biên độ gốc. Chỉ có target vocals cho cặp demo đã tải; không tuyên bố chất lượng cả tám nguồn chỉ vì đủ tám file.

## Kaggle hoặc Colab

Nhập `notebooks/SC203_MSR_GPU.ipynb`, bật GPU và Internet. Nạp bản ZIP tải thủ công từ repo private hoặc thư mục nguồn đã giải nén. Không đưa token vào notebook. Mặc định `RUN_EXPLORATORY_VALIDATION = False`; notebook chỉ cho lượt validation thăm dò và demo. Chưa có lệnh mở test xác nhận khi cổng dữ liệu chưa đạt. Notebook đã được chuẩn bị cho layout này nhưng **chưa được thực thi trên GPU**.

## Cách làm việc

[Đội nhóm](docs/TEAM.md) · [Kế hoạch tuần](docs/WEEKLY_PLAN.md) · [Quyết định](docs/DECISIONS.md). Làm trên nhánh riêng, mở PR và ghi rõ đã/chưa chạy. Chủ repo review và merge; quy ước này không có nghĩa branch protection đã được bật.

Đề tài trước được lưu tại tag `archive/spambase-v1`. Bảng xử lý toàn bộ file cũ ở [migration inventory](docs/MIGRATION_INVENTORY.md). Tên hiển thị dự án là MSR; slug GitHub chưa được đổi.

## Nguồn và quyền sử dụng

Xem [nguồn và đối chiếu môn học](docs/COURSE_AND_SOURCES.md). Kiến trúc/trọng số thuộc tác giả upstream, không phải mô hình nhóm tự phát minh. Demo sử dụng dữ liệu công khai MSR Challenge 2025TestSet theo CC BY NC 4.0, với attribution trong `demo/README.md`. Không commit dữ liệu riêng tư, token, checkpoint hoặc đường dẫn máy cá nhân.
