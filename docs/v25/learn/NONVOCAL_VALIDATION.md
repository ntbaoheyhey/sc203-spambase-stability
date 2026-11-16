# M1 — kiểm phạm vi no-vocal trước taxonomy

16/11/2026. Tái dùng ba nguồn đã mở trong MUTED_INSTRUMENT: HTDemucs paper, Demucs apply.py, pyloudnorm meter.py; EARS_V2 có ViSQOL paper/implementation và controls. Cohort40 hiện tại toàn vocal nên không suy sensitivity/specificity no-vocal từ nó. Không chọn code/pair vì prevalence192TEST.

Khóa40 nguồn TRAIN no_vocal theo T6 rule đãpin, từ198nguồn đãstage, loại12K1 và40T5vocal; SHA-rank seed20261116:T5novocal trước score, không thay missing sources saulaunch. Đây là bổ sung calibrationdomain, không methodfit/dev. Source exclusion được truyền sang các methodpilot tươnglai. C đã cóhash; tạo Cv FP32mode cùngrecipeT5assets, giữ1320960validframes, padđến1323000; lấydrums/vocals bằngHTDemucs đểcoverageE2; không inferenceS.

E1/ASR không áp cho no-vocal. Các code còn lại chỉ được transport sang no-vocal nếu full40 mới qua cùnggates; không đổiτ theoTEST. τ từ C harmless controls cho từngdomain khóatrướcW2; nếu chỉvocalpass thì no-vocalpresenceNA và không đủ điều kiện nhóm chungno-vocal. Pipeline/dtype/strengths giữnguyên; ưu tiênfull no-vocal của cácpairđạtTRAINvocal đểtránhcompute vôích.

Asset acceptance: đúng40source_ids/hash, đủC/Cv/stems, khôngnonfinite, commonlength; thiếubấtkỳsource→FAILkhôngbù. Cap1200s×2T4 riêngmentordiagnosis, freshquota/slot trướclaunch; GPU-hours/quota-hours ghi riêng. Allcompute trênKaggle; Mac chỉ chọnmetadata/khóacohort/đónggói.
