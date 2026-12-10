## Nhận xét

GDPC tạo 4 cụm, khác ba lớp Iris. Có 8 điểm noise. ARI của GDPC là 0.525422; baseline cao nhất theo ARI là FCM (0.728747), chênh lệch -0.203325.

Quy tắc chọn dc không dùng nhãn, nhưng một ngưỡng cố định chưa bảo đảm khôi phục các lớp Iris. DPC/K-Means/FCM biết trước k=3, còn GDPC tự chọn số cụm; cần xét điều kiện này khi so sánh.

Hai thành phần PCA giữ 95.9% phương sai của X đã chuẩn hóa. Hình chiếu giúp quan sát nhưng có thể che khác biệt ở các chiều còn lại. Kết quả một seed chỉ mô tả cấu hình đang xét; runtime một lần fit không đủ kết luận tốc độ tổng quát.
