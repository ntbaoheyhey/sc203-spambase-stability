# Venue, xếp hạng và hạn nộp — kiểm 20/11/2026

Theo bàn giao v35, ISMIR 2027 là đích chính. Bảo còn xác nhận bảng và phiên bản HCMUS dùng cho yêu cầu A*/A. Không quy đổi CORE, CCF và SCImago thành một thứ hạng chung; không coi absence hoặc fetch failure là hạng thấp. Kết quả tra trực tiếp có thay đổi đáng chú ý: portal hiện dùng **ICORE2026**, ICASSP được ghi **Multiconference**, trong khi bản CORE2023 là B.

| Venue | CORE/ICORE | CCF | SCImago / giới hạn xác minh |
|---|---|---|---|
| ISMIR | Truy vấn acronym trên portal `source=all` trả 0 kết quả; chưa xác minh một record xếp hạng. | Chưa tìm thấy entry chính thức trong truy vấn; không kết luận chắc chắn “không có” ở mọi edition. | Chưa xác minh record series/year; không gán quartile từ một năm proceedings riêng lẻ. |
| WASPAA | Truy vấn acronym trên portal trả 0 kết quả; chưa xác minh record. | Chưa tìm thấy entry chính thức trong truy vấn. | Có series proceedings trong các chỉ mục thứ cấp nhưng chưa đọc record SCImago gốc; chưa ghi số/hạng. |
| ICASSP | [ICORE2026: Multiconference; CORE2023: B](https://portal.core.edu.au/conf-ranks/2042/). Không thay “Multiconference” thành A/B. | [B, entry CCF](https://www.ccf.org.cn/Academic_Evaluation/CGAndMT/zgjsjxhtjgjxshy/bl/2017-03-17/588303.shtml). Trang category hiện vẫn liệt kê; cần đối chiếu edition trường dùng. | Chưa xác minh đúng năm/series; không dùng journal quartile thay conference rank. |
| ACM MM | [ICORE2026 và CORE2023: A*](https://portal.core.edu.au/conf-ranks/37/). | [A, entry CCF](https://www.ccf.org.cn/Academic_Evaluation/CGAndMT/zgjsjxhtjgjxshy/al/2017-03-17/588341.shtml). | Chưa xác minh năm/series gốc; không nhận số từ aggregator. |
| TASLP | Portal hội nghị không dùng để xếp journal. | [B, entry TASLP](https://www.ccf.org.cn/c/2017-04-25/591974.shtml); giữ tên đúng record khi viện dẫn. | Bản lập chỉ mục của [record IEEE/ACM 21100368801](https://www.scimagojr.com/journalsearch.php?q=21100368801&tip=sid): SJR 2025 **0,884**, Q1 ở Acoustics and Ultrasonics / Media Technology. Không chuyển số này sang record tên IEEE-only. |
| TISMIR | Không áp portal hội nghị. | Chưa xác minh entry CCF. | Bản lập chỉ mục [record 21101092537](https://www.scimagojr.com/journalsearch.php?q=21101092537&tip=sid): SJR 2025 **0,460**; Q1 Music/Linguistics/Museology, Q2 Electrical and Electronic Engineering/Library and Information Sciences. |
| JAES | Không áp portal hội nghị. | Chưa xác minh entry CCF. | Bản lập chỉ mục [record 19437](https://www.scimagojr.com/journalsearch.php?q=19437&tip=sid): SJR 2025 **0,431**; Q1 Music, Q2 Engineering (miscellaneous). |

CCF đã thông báo [bản danh mục thứ bảy ngày 31/03/2026](https://www.ccf.org.cn/Academic_Evaluation/By_category/). Ngày cũ trong URL của một entry không tự chứng minh đó là bản danh mục 2026; cần giữ edition trong mọi báo cáo với trường. Trang category có chống truy cập tự động; các entry A/B ở trên được thấy từ nguồn CCF được lập chỉ mục, không lấy từ blog.

Kiểm bổ sung 20/11: SCImago vẫn trả 403 khi mở trực tiếp, nhưng công cụ tìm kiếm trả bản nội dung đã lập chỉ mục từ đúng domain SCImago với năm/category ở trên; không phải đã truy cập trực tiếp thành công. [Receipt](../../outputs/v33/provenance/venues_indexed_r2.json) giữ URL, năm và mức truy cập. TASLP có thêm [record IEEE-only 4700151725](https://www.scimagojr.com/journalsearch.php?q=4700151725&tip=sid), coverage 2006–2015 và 2025–2026; chưa xác minh SJR hiện hành cho record này. Vì vậy cần đối chiếu tên/ISSN/edition trường chấp nhận trước dùng xếp hạng. Các ô conference series và CCF chưa xác minh giữ mở; không suy absence thành hạng thấp.

## Hạn và format chính thức đang công bố

| Venue | Abstract / full paper | Trạng thái và kế hoạch nội bộ |
|---|---|---|
| [ISMIR 2027](https://ismir2027.ismir.net/) | 09/03/2027 / 16/03/2027 | **Tentative**, website chưa là CFP cuối. Conference 06–10/09/2027, London. Dự kiến bản đầy đủ trước 16/02/2027 (4 tuần trước full deadline); chưa suy timezone khi site chưa ghi. |
| [WASPAA 2027](https://waspaa.com/) | 14/04/2027 / 21/04/2027 | **Tentative**. Workshop 19–22/09/2027, Levi. Bản đầy đủ trước 24/03/2027 nếu chọn; kiểm CFP cuối trước lập submission. |

[Kho template ISMIR](https://github.com/ismir/paper_templates) kiểm bằng GitHub API có đến 2026; pin `ccc21603cbcc8dec7e3daf9f4ae4a87292e1852a`. [ISMIR 2026](https://ismir2026.ismir.net/authors/author-guidelines) dùng 6+N: tối đa sáu trang nội dung, trang sau chỉ references/ethics/AI usage/acknowledgments theo quy định, không appendix. Paper v33 dùng layout này dưới nhãn internal draft; không giả là template 2027 đã phát hành. [WASPAA hiện ghi](https://waspaa.com/author-guidelines-and-paper-templates/) bốn trang nội dung cộng một trang references, chi tiết template sẽ công bố sau.

C1 tự kiểm ít nhất ba mục: record ICORE của ACM MM/ICASSP và cả hai deadline trực tiếp trên site tổ chức. Venue phù hợp chuyên môn phải xét cùng novelty, baseline, listening evidence, thời gian và yêu cầu trường; chưa có hành động submission/publication hoặc đăng ký.

Cập nhật 21/11/2026. C1 đọc lại trực tiếp hai trang ban tổ chức 2027 và hai record ICORE sau thẻ AT6. ISMIR và WASPAA vẫn ghi hạn dự kiến. Chưa có căn cứ từ các trang này để điền múi giờ hoặc gọi format 6+N của ISMIR 2026 là quy định 2027. [Phần đã đối chiếu của AT6](../lanes/c1/ag_import/AT6_VENUES_v34.md)

Ngày 21/11/2026 C1 đọc lại mục Important dates của ban tổ chức. Hạn abstract 09/03/2027 và hạn bài đầy đủ 16/03/2027 đều được ghi là dự kiến. Hội nghị diễn ra tại London từ 06 đến 10/09/2027. [Ban tổ chức ISMIR 2027](https://ismir2027.ismir.net/) · [Đầu mối xác nhận xếp hạng](../v35/BLOCKED_FOR_BAO.md)
