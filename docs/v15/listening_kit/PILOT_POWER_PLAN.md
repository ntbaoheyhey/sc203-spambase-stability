# Pilot phương sai và khóa N sau pilot

## Verified — thiết kế, chưa phải kết quả nghe

Pilot3–5người nội bộ, mỗi người24clip main chia2block12clip, nghỉ ít nhất5phút;2clip training ngoài main. Người phụ trách, lịch và điều kiện phòng còn chờ người dùng. Không tuyển hoặc liên hệ ai trong phiên này. Pilot dùng để kiểm UI, fatigue và ước lượng phương sai; không lựa lại mô hình,alpha hoặc metric.

Ba đối chiếu trước dữ liệu: SonicMaster−Copy; FixedBlend−SonicMaster; Loudness_DSP−SonicMaster. FixedBlendα0 và DSP sau cân loudness là các control lặp dự kiến; hai đối chiếu sau không được dùng làm bằng chứng cải thiện phương pháp mới. M3 không có gate nên không thuộc family. Nếu bổ sung Apollo trong phiên bản sau phải khóa family mới trước main.

Mục tiêu lập kế hoạch: hiệu ứng5điểm, power0,8, familyalpha0,05; Bonferroniα/3 là quy hoạch bảo thủ cho Holm. Với paired difference của người i và nguồn j, mô hình d_ij=μ+u_i+v_j+e_ij. Var(mean)=σ_listener²/N+σ_source²/24+σ_interaction²/(24N). Không thay N bằng tổng rating.

`listening_analysis.py` ước lượng thành phần phương sai bằng crossed ANOVA moments, báo cả thành phần bị chặn ở0. Power sensitivity mô phỏng hiệu ứng người/nguồn/interaction, ước lượng lại variance mỗi replicate và dùng t xấp xỉ Satterthwaite. Đây là tính toán lập kế hoạch, không cam kết power của Wilcoxon hoặc chứng minh N main.

Sau pilot: giữ phản hồi và exclusions trước giải mù; tính paired variance cho từng đối chiếu; bootstrap người×nguồn để xét bất định và sử dụng cận trên95%của variance trong sensitivity. Với3–5người, bất định listener variance có thể rất lớn; không dùng estimate0 làm chứng cứ đủpower. Nếu estimate không ổn định thì bổ sung pilot trước khi khóaN. Quét N hợp lệ từ12đến120,24nguồn cố định,ít nhất2.000replicate; đối chiếu power bằng fitted crossed mixed model như tài liệu LISTENING_DESIGN. Chọn N nhỏ nhất có lower Monte-Carlo95%bound≥0,8 cho đối chiếu chính; ghi planned exclusions và số tuyển dự phòng tách khỏi N hợp lệ. Nếu sourcevariance tạo trầnpower, ghi thiết kế chưa đủ và cân nhắc thêm nguồn ở vòng mới; không tăng người vô hạn.

Khóa `LISTENING_N_LOCK.json` trong một commit trước main: pilotdata hashes,protocolversion,variance/uncertainty,simulationseed/repeats,codeSHA,Nvalid,plannedrecruitment,24sources,primaryfamily và screening. Hiện **chưa tạo file này** vì chưa có pilot thật. Không ấn định36người theo giả định cũ.

Nguồn đã đọc: [Strasser,Brand,Rennies2026](https://publica-rest.fraunhofer.de/server/api/core/bitstreams/3315cdc4-d6e9-4a95-8e5c-d59a8c247f22/content), Methods/Power, cho ví dụ mô phỏng mixed-effects và fatigue; bài đó dùng tác vụ speech,không cung cấp cỡ mẫu dùng trực tiếp cho nhạc này. [webMUSHRA](https://www.audiolabs-erlangen.de/resources/webMUSHRA) hỗ trợ UI nghe đồng bộ. Thiết kế gốc và nguồnMUSHRA nằm ở docs/v14/LISTENING_DESIGN.md.

## Assumed

Phương sai,hiệu ứng thực,thời lượng và tỷ lệ loại chưa biết. Các file sensitivity có nhãn synthetic/assumed chỉ giúp kiểm và lập kế hoạch; không phải dữ liệu người hoặc N cuối.
