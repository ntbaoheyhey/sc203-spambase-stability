# Bản vá cục bộ cho K1

Hai patch là hai contrast riêng trên cùng source `vendor/sonicmaster/infer_single.py`, SHA256 6841e95cfffd04825f4eb2a08c4f490570d373629daa0cd4701c90f98c2d34f6. Không gửi upstream và không sửa vendor.

- `infer_single_skip_redundant.patch`: dừng khi chunk hiện tại đã phủ input đến T; trim/pad phải về T. Với input30s, tương ứng single-pass S_on; pad2040mẫu không được đưa vào scoring support.
- `infer_single_true_input_stitch.patch`: giữ nguyên tất cả decoded chunks/carry/generator, đặt mỗi chunk tại i×stride trong buffer T và normalize trọng số trên support thực. Đây là contrast S_fix, không khẳng định sửa được sai lệch nội dung chunk2.

Công thức stitch/skip đã có synthetic checks trong toolkit và T0; bản patch văn bản mới chỉ AST và apply-check. K1 inference bốn arm đã chạy từ engine, còn kết luận chất lượng phụ thuộc scorer và T5. Long proxy vẫn chưa có kết quả. Không gọi hai patch là restoration method được chọn từ TEST.
