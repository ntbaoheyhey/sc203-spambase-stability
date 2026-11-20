# Metric riêng loại lỗi và LSD

C3 dùng nguyên thân hàm metric chính thức SonicMaster, bỏ batch CLI có thể bỏ qua lỗi; mỗi hàng thiếu giá trị được giữ bằng trạng thái rõ ràng. Code mới chưa được chạy kiểm chứng số trên Kaggle.

Pin source `ab32b2d456e461b6bbc188d666caf2eabefa2f31`; SHA256 `c4169ce758915dd99847fa62eabb4cdcac7caff309d4d91d228f7c2b72e0a456`. Wrapper ở `src/lanes/c3/eval/sonicmaster_types.py`.

| Nhóm | Metric chính thức |
|---|---|
| EQ, tám dải cụ thể | Band-energy ratio và sai số so với C |
| xband, mic | Khoảng cách cosine/Euclidean của spectral profile chín dải |
| comp, punch | Độ lệch chuẩn RMS theo frame; onset-strength trung bình |
| small, big, mix, real | RT60 proxy theo decay curve và modulation-spectrum distance |
| clip, volume | Spectral flatness; RMS |
| stereo | Tỷ số RMS side/mid |

Input stereo 44.1 kHz, cùng support đã crop; không resample hoặc cân gain ngầm. Phần mono dùng trung bình L/R như author; stereo giữ hai kênh. Mono im lặng/triệt tiêu pha có trạng thái UNDEFINED. Nonfinite/RT60 không ước lượng được thành null và danh sách trường thiếu, không drop pair. Cần giữ hidden_clipping bên cạnh types và báo secondary clip khi metadata đánh dấu.

LSD riêng có tên `c3_lsd_stereo_2048`: STFT 2048/hop512/Hann/center/zero pad, magnitude floor 1e-7, 20log10, RMS theo tần số rồi mean theo frame/kênh; không gain-fit. Không gọi đây là metric LSD chính thức của SonicMaster.

Controls trước số dữ liệu: 19 loại trên tín hiệu tổng hợp có méo tương ứng, C làm output phải về sai số zero; X làm output phải giữ sai số cũ; âm lượng tăng méo phải tăng RMS error; stereo side shrink được phát hiện; impulse-decay kiểm RT60; LSD identity/gain/antiphase và shape/nonfinite/silence guards. Không dùng các controls này làm bằng chứng perceptual validity.
