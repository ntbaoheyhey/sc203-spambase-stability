# W5 — replication TRAIN, chưa chạy

Đãkiểm05:34UTC: live listing v2 PASS4466uniquefilepaths/35privatekernelrefs, khôngmissing, khôngđọcaudio/modelbody. Receipt: outputs/v25/provenance/w5_remote_listing_v2.json; bindingshiệnhành w5_asset_bindings_v2.json. Đây vẫnchưakiểmSHAwaveformtrênruntime hoặcdomainlabels. Bảnv1giữlàauditpathfailuređãgiảithích, khôngdùnglaunch.

16/11 tiếp tục audit: metadata C/X/V/Cv/S đủ100/700 PhaseR và54/378fgd ngoàireserve, tổng5390armbindings. Bảncandidatepath đầu dùngC.wav/X.wav chofgd bịlive listing bác bỏ; đọc lại exact fgdaudio worker cho thấyC-pcm16.wav/X-pcm16.wav. V2 sửa đườngdẫn, giữmọiSHA và cohort; giữv1/listingfail đểtruyvết. Chờlive listing v2 và waveformverification trênKaggle. Cácoutput cũPCM16 có1320960validframes; C/X1323000 sẽtrim vềcommon support, khôngpaddingoutcome. KhôngnguồnW5 nào trùng198T6TRAIN nên phải chạyT6rule cho154nguồnC, khôngsuynhãnmetadata. Chưaadoptedpair, chưaW5score.

Đã kiểm metadata ngày16/11/2026: Phase R có100nguồn/700variants; fgd-dev có64nguồn/448variants. Hai cohort độc lập với nhau và với80nguồn calibration vocal/no-vocal. Inventory/hash: `outputs/v25/cohorts/w5_inventory.json`; script `scripts/v25/audit_w5_inventory.py`; learn `learn/W5.md`.

fgd-dev chứa10nguồn reserve của v25i. Các nguồn này còn đóng tới confirmation sau này. W5 ưu tiên Phase R100; nhánh fgd-dev chỉ lập kế hoạch54nguồn/378variants ngoài reserve. Chưa đọc audio hoặc score của reserve, không thay bằng nguồn khác và không báo nhánh54 như đủ64. Đây là thiếu coverage do ràng buộc có trước kết quả; sẽ thể hiện trong R1 nếu còn.

Chưa adopted pair nên chưa chạy detector, chưa có prevalence/attribution TRAIN và chưa so ranking với W4. Trước launch cần đầy đủ owner-local C/X/V/Cv/S được kiểm SHA, domain labels T6 recipe, thresholds và measurement helpers từ M1. Mỗi source giữ đủ variants khi source-bootstrap; mọi missing được báo. Kết quả TRAIN mô tả cơ chế, không thay threshold bằng panel192TEST. Danh sách nguồn W5 phải loại khỏi fresh Phase P.

Đã kiểm thêm sealed metadata: V/S đủ700variants vàCv đủ100PhaseR sources; V/S đủ378variants vàCv đủ54fgd sources ngoài reserve. Mọi result SHA khớp original COMPLETE collection; đây chưa phải kiểm mount/audio bytes hiện tại. `outputs/v25/provenance/w5_generation_inventory.json` giữ kernelrefs, waveform hashes và collection pins. C/X pins, paths thực, domain labels/stems và private access vẫn phải kiểm trước score; chưa tạo lại waveform nào.
