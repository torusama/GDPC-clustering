# Kết quả thực nghiệm cập nhật 05/12/2026

**Cập nhật Kaggle 04/12/2026:** đã hoàn thành Experiment 03 (10 cấu hình) và 04 (4 thuật toán), đã kiểm tra lại metric từ nhãn. [Kết quả và giới hạn](EXPERIMENT03_04.md). Hai job tác giả Pendigits/Letter đang chạy riêng; trạng thái tại [Kaggle](KAGGLE_RUNS.md). Các ghi chú thiếu evidence 03/04 bên dưới là lịch sử.

**Lượt mới nhất 04/12/2026 sau mở rộng Task 06:** 36 lượt thành công (28 chính + 8 bổ sung), 4 lượt Machine blocked, 0 lỗi, 114 test đạt; có đối chiếu code tác giả, Segment18/19 và Pendigits/Letter riêng. Xem [EXPERIMENT01.md](EXPERIMENT01.md) để lấy kết quả và giới hạn hiện hành; các snapshot 16/16 và số liệu tháng 11 bên dưới giữ để tra lịch sử.

**Cập nhật 04/12/2026:** Experiment 01 đã hoàn thiện notebook và chạy lại headless với W&B offline; 16 success/16 blocked, bảng đối chiếu, hình, phân tích và nhãn dự đoán lưu riêng. Xem [EXPERIMENT01.md](EXPERIMENT01.md). Toàn repo hiện có 99 test đạt. Nội dung bên dưới mô tả batch cũ ngày 30/11, không trộn runtime với batch mới.

## Phạm vi đã thực thi

DPC đã được cài và kiểm tra, gỡ lỗi NotImplementedError. Bộ kiểm thử hiện có 45 test đạt. Hai notebook 01/02 chạy qua workflow chung, lưu CSV và manifest. Đã xác thực đăng nhập W&B cục bộ, chạy online và đọc lại hai run: [Experiment 01](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/0atxv3g3), [Experiment 02](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sal4eejd). W&B xác nhận cả hai run finished và đã đồng bộ bảng, hình cùng artifact. Chưa kiểm tra quyền xem công khai hoặc Run All hosted trên Molab.

Experiment 01: 16/32 cấu hình có kết quả thật trên Zoo, New Thyroid, Hayes-Roth, Sobar-72. 16 cấu hình Ecoli/Machine/Segment/Pendigits bị chặn với lý do trong CSV. Đây là tái hiện một phần, không phải khôi phục đầy đủ Bảng 6. Bảng so sánh chứa raw reference, giá trị nhóm và absolute/relative error. ACC không có tham chiếu tác giả; FCM/Ecoli/NMI in 054486 nên giữ ambiguous.

## Chất lượng và tốc độ Two Moons

Đã hoàn thành 5 repeats cho mỗi thuật toán và mỗi kích thước, tổng 50 lần đo, không tính warm-up. DPC cho ACC/ARI/NMI=1 ở cả năm kích thước với giao thức nhóm. GDPC có hai cụm ở 2k/6k/8k và một cụm ở 4k/10k; ARI của hai trường hợp một cụm bằng 0. Vì vậy không thể kết luận GDPC nhanh hơn với chất lượng tương đương ở mọi kích thước. Không điều chỉnh dc theo nhãn để che kết quả này.

Ở batch đầu, trung bình 10k mẫu là khoảng 0.406 giây với DPC và 0.045 giây với GDPC; các số chính xác phải đọc từ CSV và run manifest tương ứng vì lần chạy lại thay đổi thời gian. Không so tỷ lệ thời gian này như đo trên máy tác giả. Figure 9 không có bảng số chính xác nên chỉ so xu hướng định tính. Dữ liệu, seed, noise, min–max và quy tắc chọn tâm là điều kiện của nhóm.

## Phân tích sai lệch

- Zoo GDPC: ARI khoảng .8525, khác .80158 của bài báo; preprocessing, thứ tự mẫu, điều kiện biên và chính sách noise chưa được xác nhận tương đương tác giả.
- New Thyroid GDPC: tạo 5 cụm và 67 điểm noise, thay vì ép số cụm bằng 3 lớp. Kết quả cho thấy dc gốc không bảo đảm khôi phục cùng phân cụm khi chưa biết toàn bộ tiền xử lý gốc.
- DPC dùng tie theo input index và chọn tâm tự động đã công bố; không tính thời gian tương tác thủ công. Baseline có biết trước số lớp.
- Bản sklearn Iris là đầu vào sẵn sàng cho An; chưa thay thế kết quả notebook 04. Chưa nhận evidence 03/04 nên báo cáo cuối còn thiếu phụ thuộc này.
