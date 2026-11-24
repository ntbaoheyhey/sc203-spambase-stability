# DFT0 E3 giữ tọa độ latent gốc

DFT0 E3 phải dùng latent SonicMaster thực và cùng lịch lấy mẫu với IAD. Clean C chỉ là target, waveform X và z_x không được đưa vào decoder no-X. Ghi chú đọc ngày 20/11/2026 trước C4 E3, không dùng số DEV_FIT để chọn recipe.

- Tài liệu C3 LATENT_CONTRACT_v33.md và LATENT_PREFIX_RELEASE_v33.md tại commit76f472851afe396660902e5dc0397a653b55b1af: selected COMPLETE147 chỉ chiếu đúng prefix của parent PARTIAL_CHECKPOINT147/200. Giữ item order, record hash, split lock và tensor contract; không đổi nhãn parent hoặc nối phẳng hai chunk.
- C2 src/lanes/c2/iad/chunked_data.py và nct_contract.py tại dae668e5c6314fb41081e9305cefb302917c974b: native NCT[2,64,645], sample source→variant→chunk/window. Crop phải giữ chunk_index và offset gốc; no-X chỉ nạp z_hat. Cache8item không làm thay đổi seed/stateless sampling.
- C2 scripts/lanes/c2/bind_latent_release.py tại f1cb9334fef88612b663ec59b70c29e1c16e4e76: manifest chọn được nhúng nguyên bytes, data_root vẫn mount gốc; so ordered items và provenance trước model. Không copy latent/audio sang Mac.
- C2 src/lanes/c2/iad/checkpoint.py/train.py tại dae668e5c6: checkpoint giữ optimizer/scaler/RNG/probe coordinates; chỉ resume cùng recipe, code, membership và target steps. Existing C4 synthetic no-X next-step proof áp dụng checkpoint bytes không đổi; chưa chứng nhận CUDA RNG resume thực.

Áp dụng: exact shared recipe a571502d, fresh2000steps/147sources, LR1e-4/AdamWwd0/accum4/crop96/halo16/seed20333/FP32/TF32true,true. Chỉ đổi no_x/output. First server14400/trainer14220 reserve8GPU-h trong cap20; không tự tăng cap, đổi steps hoặc hạ riêng session khi quota thiếu. Consumer C2-062 đã kiểm12tests và147tensor/PCM/native crops; C4 phải kiểm private/source/result độc lập trước tái dùng. Wrapper C4 chỉ cấu hình transport và Namespace; model/data/loss/train/checkpoint phải nguyên bytes C2.
