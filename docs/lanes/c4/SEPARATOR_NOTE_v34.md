C2 nên dùng **HTDemucs làm separator chính** để lấy đặc trưng vocal từ X và **SCNet-small làm dự phòng**. HTDemucs đã có đường chạy, chuẩn hóa và cache dùng được trong C2. SCNet-small có checkpoint riêng, chạy nhanh trên cùng Tesla T4 và cung cấp phép đối chiếu khi kết quả phụ thuộc separator.

| Separator và checkpoint | Sàn F đã công bố, 48 nguồn vocal [CI95] | Giây cho hai clip X, theo thứ tự nguồn | Giấy phép |
|---|---:|---:|---|
| HTDemucs, 955717e8 | 0,2620 [0,2311 đến 0,3028] | 1,61 và 1,59 | Code MIT. Tác giả giới hạn weight phát hành cho mục đích khoa học. [Giải thích của tác giả](https://github.com/facebookresearch/demucs/issues/327#issuecomment-1134828611) |
| SCNet-small, 1bc0d1ab | 0,2496 [0,2172 đến 0,2954] | 1,27 và 1,27 | MIT cho code và checkpoint phát hành. [Xác nhận của tác giả](https://github.com/starrytong/SCNet/issues/35) |
| Mel-Band RoFormer KJ, 87201f4d | 0,2656 [0,2323 đến 0,3115] | 11,98 và 12,25 | Model card của đúng weight ghi MIT. [Model card](https://huggingface.co/KimberleyJSN/melbandroformer/blob/ac9b0614ab3cd7f77219e18ba494dfd93956c348/README.md) |

Sàn F tóm tắt độ không nhất quán của phép tách. Các CI95 là bootstrap theo nguồn từ báo cáo test60 có sẵn. Hai phép đo thời gian là lượt suy luận trên X của hai nguồn TRAIN 1430325 và 1622914, khoảng 30 giây stereo/clip, FP32, một T4, tách biệt thời gian nạp model. Bảng đưa hai thời gian quan sát để người đọc thấy giới hạn của mẫu nhỏ. [Kết quả định vị](../../v29/LOCALISATION_REPORT.md) · [Kết quả đo thời gian](../../../outputs/lanes/c4/jobs/c4-extractors-smoke-r1/collected/c4-extractors-smoke/result.json)

Chưa có phép đo đối chứng xếp hạng ba checkpoint theo mức nén codec hoặc độ méo trên cùng bản nhạc. Cả ba chạy được trên clip X của phép thử thời gian. Điều đó xác nhận khả năng thực thi, còn độ chính xác của stem trên mix méo vẫn chưa biết. C2 nên giữ ba extractor trong endpoint đã khóa để nhận diện kết quả phụ thuộc HTDemucs, vì chính HTDemucs cũng cấp đầu vào cho mô hình. [Bài HTDemucs](https://arxiv.org/abs/2211.08553) · [Đối chiếu AT2 đã sửa](ag_import/AT2_AT3_v34.md)
