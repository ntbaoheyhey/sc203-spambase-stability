# Trích dẫn cốt lõi cho bản thảo SC203

Đã đối chiếu metadata từ nguồn chính ngày 18/11/2026. [BibTeX](paper_core_references.bib) phục vụ bản nháp nội bộ; đây chưa là bibliography đầy đủ hoặc bằng chứng rằng đã đọc toàn bộ mỗi paper. Các phiên bản được giữ đúng với phần nội dung đã dùng. Không thay đổi code, cohort, evaluator hoặc scientific gates.

| Khóa | Nguồn và phiên bản | Vai trò, phạm vi đã đọc |
|---|---|---|
| melechovsky2025sonicmaster | [SonicMaster, arXiv2508.03448v5](https://arxiv.org/abs/2508.03448v5), Melechovsky, Mehrish, Roy và Herremans; v5 ngày11/09/2026 | Định danh mô hình và mục tiêu restoration/mastering. Metadata/abstract đã mở lại; các claim về vòng lặp SC203 dựa vào code ghim, không suy từ abstract. Record có journal reference ICML2026, nhưng entry ở đây trích đúng bản arXiv đã đọc, không tự điền volume/pages. |
| sonicmaster2026pr5 | [PR5 upstream](https://github.com/AMAAI-Lab/SonicMaster/pull/5), `zonnart17-collab`; head cdf43061f2474e54ec91bd0b4903eb3e5d15a229 | Credit clock geometry/shortfall theo [audit lưu ngày17/11](../v27/UPSTREAM_PRIOR_ART.md). Không gọi đây là paper hoặc kết quả SC203; trạng thái open trong audit là snapshot lịch sử. |
| kong2025a2sb | [A²SB, arXiv2501.11311v2](https://arxiv.org/abs/2501.11311v2), Kong và cộng sự; v2 ngày13/08/2025 | §3.6 và code mỗi bước sampling đã kiểm trong [prior-art note](../v26/learn/K7_PRIOR_ART_UPDATE.md). Không nhận audio consensus là ý tưởng mới của K7b; không suy NULL adaptation latent là phủ định paper. Không gán venue từ trang metadata không có venue. |
| tjandra2025audiobox | [Meta Audiobox Aesthetics, arXiv2502.05139v1](https://arxiv.org/abs/2502.05139v1), Tjandra và cộng sự | §2.1–2.2/5.5 đã mở lại khi kiểm AGR45; tách điểm dự đoán PQ, CE và human pairwise evaluation. Không là calibration gain SC203. [Review](AGR45_REVIEW.md). |
| chinen2020visqol | [ViSQOL v3, arXiv2004.09584v1](https://arxiv.org/abs/2004.09584v1), Chinen và cộng sự; QoMEX2020 | Tên, thứ tự tác giả và năm từ arXiv; venue/DOI từ [IEEE](https://ieeexplore.ieee.org/abstract/document/9123150/). Giới hạn độ dài/mode trong bản thảo dựa vào Guidelines riêng phía dưới, không nói paper đã validate restoration3s. |
| visqolguidelines | [ViSQOL README Guidelines](https://github.com/google/visqol/blob/master/README.md#guidelines), đọc18/11/2026 | Tài liệu live được ghi ngày truy cập, không giả làm immutable commit. Sample rate/mode, downmix, độ dài khuyến nghị và gộp treatments đã đọc. |
| gui2023fad | [Adapting Frechet Audio Distance for Generative Music Evaluation, arXiv2311.01616v2](https://arxiv.org/abs/2311.01616v2), Gui, Gamper, Braun và Emmanouilidou; v2 ngày05/03/2024 | Các mục §3.1–3.3/4.1–4.4 đã ghi trong [Learning L9/L11](LEARNING_v29.md). Entry giữ bản arXiv; dòng “Submitted to IEEE ICASSP2024” không tự chứng minh acceptance. Không áp estimator mới cho SC203. |
| evans2024stable | [Stable Audio Open, arXiv2407.14358v2](https://arxiv.org/abs/2407.14358v2), Evans và cộng sự | §2.1/4.1/5.2 đã đọc trong [Learning L4](LEARNING_v29.md). Reconstruction VAE là bối cảnh; không chứng minh nguyên nhân giọng robot của SC203. |
| liu2023audiosr | [AudioSR, arXiv2309.07314v1](https://arxiv.org/abs/2309.07314v1), Liu, Chen, Tian, Wang và Plumbley | Metadata/abstract nhận diện model; nhận định chunking dựa vào [code revision ghim](GENERALITY_CODE_READING.md), không suy từ abstract. Study cost v29 giữ nguyên; [H3 mới](../v30/H3_REPORT.md) đã đo full16 và cho quality NULL, không phải kết luận của paper AudioSR. |
| leroux2018sdr | [SDR — half-baked or well done?, arXiv1811.02508v1](https://arxiv.org/abs/1811.02508v1), Le Roux, Wisdom, Erdogan và Hershey | §2–4 đã đọc trong Learning L11; phân biệt định nghĩa metric và mục tiêu đo. Không dùng để gọi SI-SDR là detector robotic hoặc true-stem ground truth. |

Metadata citation và phạm vi đọc nội dung là hai loại evidence. Bản thảo tiếp tục dẫn trực tiếp prereg/result/receipt cho mọi số SC203. Danh sách này không nâng claim chưa kiểm từ Antigravity thành fact, không đổi đánh giá venue và không công bố artifact. Các nguồn về selection/continuation, separation và venue vẫn được dẫn tại phần tương ứng trong bản nháp; không gọi bộ cốt lõi này là danh mục hoàn tất.

## Bổ sung nguồn đã dùng cho phạm vi CI và đóng góp audit

Metadata được kiểm lại ngày 19/11/2026 giờ Việt Nam. Các mục dưới nối với Learning L7–L8; không là một khảo sát mới, estimator mới hoặc phép hiệu chuẩn SC203.

| Khóa | Nguồn và phiên bản | Vai trò, giới hạn |
|---|---|---|
| koopmeiners2012conditional | [Koopmeiners, Feng và Pepe, Statistics in Medicine 31(5), 420–435 (2012)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3641588/), DOI 10.1002/sim.4430 | Metadata, abstract và §1–2.1 đã mở lại. Conditional estimation sau futility khác tính chất trung bình qua stopping times; mô hình normal/independent increments không tự cho coverage của bootstrap SC203. |
| chang2020futility | [Chang, Song, Monaco và Ivanova, Journal of Biopharmaceutical Statistics 30(6), 1050–1059 (2020)](https://pubmed.ncbi.nlm.nih.gov/32926648/), DOI 10.1080/10543406.2020.1818253 | Tên/thứ tự tác giả và citation từ PubMed/publisher; §1 của bản PMC qua search extraction. Phân biệt futility và early efficacy, không suy false-positive của quy tắc SC203. Direct open PMC/PubMed bị chặn trong lần này; không nhận là đã mở toàn bài mới. |
| howard2018confidence | [Howard, Ramdas, McAuliffe và Sekhon, arXiv1810.08240v9](https://arxiv.org/abs/1810.08240v9), 06/08/2022 | Metadata/abstract xác nhận khái niệm confidence sequence với coverage theo thời gian. SC203 không dùng phương pháp này; entry trích bản arXiv đã đọc, không nhập nhằng với bản journal năm 2021. |
| parmar2022cleanfid | [Parmar, Zhang và Zhu, CVPR 2022, 11410–11420](https://openaccess.thecvf.com/content/CVPR2022/html/Parmar_On_Aliased_Resizing_and_Surprising_Subtleties_in_GAN_Evaluation_CVPR_2022_paper.html) | Metadata/BibTeX của CVF qua search extraction; direct open trả 403. Nội dung dùng ở L8 dựa vào trang dự án đã đọc. Đây là tiền lệ audit ảnh, không là validation audio hoặc yêu cầu chính thức của venue SC203. |
| engstrom2020implementation | [Engstrom và cộng sự, arXiv2005.12729v1](https://arxiv.org/abs/2005.12729v1), 25/05/2020 | Metadata/abstract đã mở lại; record ghi ICLR 2020 version. Minh họa vấn đề attribution cho chi tiết implementation trong RL; không chứng minh giá trị của một fix SonicMaster hoặc bảo đảm acceptance. |

[Receipt bổ sung](../../outputs/v29/provenance/paper_reference_extension_verified.json) ghi nguồn, trường đã kiểm và giới hạn truy cập. Bibliography vẫn là bộ phục vụ bản nháp: chưa thay toàn bộ citations riêng về separator, weights, tooling và venue thành entries.

Cập nhật phạm vi đọc SonicMaster v5: đã mở thêm §3.2, §4, §5.1, §A.9 và §A.10 để đối chiếu conditioning, evaluation và giới hạn được tác giả nêu. Không nhận đây là tái lập các bảng của paper hoặc đã đọc toàn bài. [Receipt](../../outputs/v29/provenance/sonicmaster_scope_reading.json).

## Hai tiền lệ MIR đã kiểm qua AGR46-C1

Chỉ bổ sung phần tự kiểm trong [review cuối](AGR46_C1_REVIEW.md); không nhận các quy tắc chung thiếu nguồn từ A. Bộ bibliography vẫn chưa đầy đủ.

| Khóa | Nguồn | Phạm vi đọc |
|---|---|---|
| raffel2014mireval | [mir_eval, Raffel và cộng sự, ISMIR 2014](https://colinraffel.com/publications/ismir2014mir_eval.pdf) | §1–2, §4–5; implementation và phép đối chiếu. |
| plachouras2023mirref | [mir_ref, Plachouras, Alonso-Jiménez và Bogdanov, arXiv2312.05994v1](https://arxiv.org/html/2312.05994v1) | §2–4; [metadata workshop NeurIPS 2023](https://arxiv.org/abs/2312.05994), không main conference. |
