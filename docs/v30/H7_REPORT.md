# H7 — score đã kiểm, chưa có aggregate secondary

Bốn shard16nguồn và environment-r2 đã COMPLETE/verified, đủ64 TRAIN outputs đã có. Chưa có aggregate/verdict H7; package aggregate chỉ mở sau full H1 aggregate được verified để đối chiếu cùng source draws. Environment-r1 lỗi được giữ. [Prereg](prereg/H7.md), [source pin](../../outputs/v30/provenance/zimtohrli_source_pin.json).

Zimtohrli là metric secondary khóa trước số H7, không sửa primary K/H1. Whole và tail common1320960; không waveform mới, official test hoặc nghe. Paired bootstrap10000/seed20261119 trên nguồn. Ba contrasts S_on−S_off, P5−S_off, S_on−P5 dùng dấu improvement=distance(C,comparator)−distance(C,candidate).

Bảng cuối phải có mean/CI95/missingness cho từng contrast/vùng và concordance với H1 raw PQ/ViSQOL. Giữ mọi bất đồng, không majority vote hoặc chọn endpoint. Metric có energy matching và DTW nội bộ; không gọi raw-clock distance hoặc predicted MOS. Validation codec trên corpus nhỏ không xác nhận chất lượng restoration/vocal trong SC203. H7 không cho WIN/KILL, không mở F8 hoặc thay readiness.
