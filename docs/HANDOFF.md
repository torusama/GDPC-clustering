# Bàn giao phần triển khai cục bộ

Thành viên đã xác nhận: Võ Tấn An (24127318), Trịnh Tấn Phát (24127485).

## Gỡ phụ thuộc DPC

DPC đã được tự cài, giữ BaseClusterer, có test mật độ/parent/tie và không giữ ma trận n×n. Chọn tâm tự động theo giao thức nhóm, không tuyên bố là thao tác tác giả. GDPC/K-Means/FCM/metrics/visualization và loader đều có triển khai. Đọc experimental_protocol.md trước khi đổi ngưỡng hoặc tham số.

## Tái lập

Dùng `.venv/bin/python -m pytest -q`. Dùng Marimo edit hoặc export html cho notebook 01/02. Đặt WANDB_MODE=offline để lưu tracking cục bộ; GDPC_RESULTS_DIR có thể chuyển output sang thư mục riêng để không ghi đè kết quả chính thức. Không đặt tên smoke cho dữ liệu thực và không trộn smoke vào CSV chính thức.

## Artifacts

- results/clustering_performance.csv: 16 success, 16 blocked, đủ 32 tổ hợp dự kiến.
- results/clustering_comparison.csv: giá trị đo, tham chiếu, sai lệch và tình trạng so sánh.
- results/runtime_runs.csv: 50 lần đo, không tính warm-up.
- results/runtime_comparison.csv và figures/runtime_comparison.png: mean/std/count; xem chất lượng đi kèm trong từng run.
- results/manifests/: dữ liệu, cấu hình, môi trường, warm-up và tracking ID. Các lần chạy mới còn lưu CSV riêng theo run ID trong results/runs/.
- report/: nguồn IEEE, script sinh bảng, snapshot kết quả và evidence.json khóa run được dùng.
- Report.pdf: bản thảo đã build và render kiểm tra; chưa phải bản nộp.

## Các phần cần bổ sung, không được đánh dấu xong

1. Người dùng xác nhận chưa có W&B project/entity và nơi xuất bản Molab; chưa có URL công khai đã xác thực. Các run offline không được coi là online.
2. Chưa có evidence Experiment 03/04 từ An. Cần notebook chạy sạch, dữ liệu/config/seed, CSV/figure và tracking tương ứng. Không tự tạo kết quả bàn giao của An.
3. Báo cáo hiện là bản thảo 4 trang, chưa đạt 10–15 trang nội dung; cần hoàn thiện thảo luận 03/04 và bố cục cuối, xác nhận đóng góp thực tế.
4. Dataset Ecoli/Machine/Segment/Pendigits vẫn bị chặn cho tái hiện chính xác; ghi rõ trong báo cáo và trao đổi giảng viên khi cần. Không tự sửa nhãn/thay dataset.
5. Ở giao thức benchmark cố định, GDPC có một cụm ở 4k/10k nên không kết luận nhanh hơn với chất lượng tương đương mọi kích thước.

.gitignore có thay đổi sẵn từ người dùng và đang bỏ qua openspec/. Phiên này giữ nguyên thay đổi đó. Không tự commit hoặc xuất bản các artifacts chưa được xác nhận.
