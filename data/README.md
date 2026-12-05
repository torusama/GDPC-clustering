# data

## Cập nhật điều tra Task 06 ngày 04/12/2026

Theo yêu cầu mở rộng, loader đã chạy Ecoli chính thức 336×7×8 (`reproduction_with_deviation`); Segment gộp train/test thành 2310×18×7 và kiểm tra cột region-pixel-count hằng bằng 9 (`shape_matched`); Pendigits gộp đủ 10992×16×10 (`reproduction_with_deviation`). Nhánh `segment19` giữ cột hằng để kiểm tra độ nhạy; `letter` là Letter Recognition 20000×16×26 (`hypothesis_validation`), không đổi tên thành Pendigits. Machine vẫn blocked cho đối chiếu có nhãn.

Mỗi partition có file gốc, URL, SHA-256, số dòng và thứ tự train rồi test. Giữ mọi mẫu trùng: Segment có 224 hàng trùng đặc trưng; Letter có 1332. Không chọn preprocessing theo độ gần metric paper. Xem [TASK06_INVESTIGATION.md](../docs/TASK06_INVESTIGATION.md) để biết nguồn và quyết định; bảng bên dưới là snapshot lịch sử 30/11/2026, không phải registry hiện tại.

Dữ liệu thô đặt trong `raw/`, dữ liệu sau xử lý trong `processed/`. TASK 02 chịu trách nhiệm tải và xác minh; registry tại `configs/datasets.json`. Không đưa dữ liệu chưa kiểm tra hoặc nhãn giả vào thực nghiệm. Ghi nguồn, tệp gốc, mã băm, tiền xử lý, nhãn, kích thước, trạng thái xác minh. Dữ liệu lớn có thể lưu ngoài Git theo đề bài.

## Kết quả xác minh nguồn ngày 30/11/2026

Loader `src.data.load_dataset` tải nguồn UCI chính thức, cache raw có SHA-256 và manifest; cache bị sửa sẽ gây lỗi. Không tự xóa sample/duplicate hoặc impute. Cache processed `.npz` và JSON có fingerprint, feature columns, target, shape, quy tắc min–max và min/max từng cột. Min–max là lựa chọn nhóm; chưa xác minh preprocessing tác giả.

| Dataset | Quan sát từ nguồn đã tải | Quy tắc/giới hạn |
|---|---|---|
| Zoo | 101×16, 7 lớp | Bỏ tên động vật, nhãn cột cuối |
| New Thyroid | 215×5, 3 lớp | new-thyroid.data, nhãn cột đầu |
| Hayes-Roth | 132×4, 3 lớp | Chỉ train partition, bỏ ID, nhãn cuối |
| Sobar-72 | 72×19, 2 lớp | CSV trong archive UCI, target cuối |
| Ecoli | 336×7, 8 lớp | Sequence là ID; bài báo ghi 8 feature, tiếp tục blocked |
| Machine | 209×8 numeric, không có nhãn phân loại | Giữ PRP/ERP trong bản khảo sát raw; không tự chọn 7 feature hoặc tạo 8 lớp, blocked |
| Segment | train 210×19, 7 lớp | Đây là partition train; chưa giải quyết 2.310×18 trong bài báo, blocked |
| Pendigits | train 7.494×16, 10 lớp | Chưa gộp test; bài báo 20.000/26 không khớp, blocked |
| Iris | 150×4, 3 lớp | Bản sklearn bundled; provenance ghi rõ nguồn này |
| Two Moons | n×2, 2 lớp | n/noise bắt buộc, seed và shuffle được lưu |

Nguồn cụ thể lấy từ `configs/datasets.json` và hằng SOURCES trong loader. Các mã đặc trưng số được giữ đúng thứ tự nguồn; target chỉ dùng để đánh giá. Giá trị thiếu/nonfinite gây lỗi. Không nhận ID vào feature. Các shape quan sát không chứng minh tác giả đã dùng cùng partition hoặc preprocessing.

Chạy lại offline: `load_dataset("zoo", offline=True)`. Khảo sát dữ liệu bị chặn phải đặt `allow_unverified=True`; metadata đánh dấu exploratory. Machine khi khảo sát có y=None. Các bản khảo sát không được đưa vào Bảng 6 như tái hiện chính xác.
