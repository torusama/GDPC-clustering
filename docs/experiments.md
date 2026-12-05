# Chỉ mục thực nghiệm

| Thực nghiệm | Notebook Marimo | Molab | W&B online |
| --- | --- | --- | --- |
| 01 — Chất lượng phân cụm, Bảng 6 | [01_clustering_performance.py](../notebooks/01_clustering_performance.py) | Chưa xuất bản | Chưa xuất bản; đã kiểm tra offline |
| 02 — Tốc độ xử lý, Hình 9 | [02_runtime_comparison.py](../notebooks/02_runtime_comparison.py) | Chưa xuất bản | Chưa xuất bản; đã kiểm tra offline |
| 03 — Khảo sát tỷ lệ nhóm lõi | [03_ablation_study.py](../notebooks/03_ablation_study.py) | Chưa xuất bản | Đã chạy Kaggle CPU; W&B offline |
| 04 — Dữ liệu mới Iris | [04_new_dataset.py](../notebooks/04_new_dataset.py) | Chưa xuất bản | Đã chạy Kaggle CPU; W&B offline |

Dự án W&B: [datamining-gdpc/gdpc-reproduction](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). Đã đọc lại hai run: trạng thái finished, có config, history, bảng, hình và artifact. Chưa xác minh quyền xem công khai của project.

## Phạm vi và đầu ra

Cập nhật sau yêu cầu mở rộng Task 06: [run cuối 20261204T085555358899](EXPERIMENT01.md) có 28 lượt chính và 8 lượt bổ sung thành công, 4 lượt Machine blocked, 0 lỗi. Ecoli/Segment/Pendigits đã chạy, Letter giữ danh tính giả thuyết riêng; có bảng ba nguồn và session/output chuẩn bị Molab. Những số 16/16 bên dưới là snapshot trước mở rộng, các file root `results/` vẫn là batch cũ.

Bản bàn giao Experiment 01 ngày 04/12/2026: [hướng dẫn và kết quả mới](EXPERIMENT01.md). Notebook đã thực thi toàn bộ qua headless export với W&B offline, giữ 16 success/16 blocked. Kết quả mới nằm riêng trong `results/experiment01/`, các CSV cũ ở root `results/` được giữ nguyên. Chưa xuất bản W&B/Molab theo yêu cầu người dùng.

- **01:** so sánh GDPC, DPC, K-Means, FCM trên tám dataset Bảng 5; ARI, NMI, Homogeneity và ACC bổ sung. Hiện có 16 tổ hợp thành công, 16 bị chặn do dữ liệu. [Kết quả](../results/clustering_performance.csv), [đối chiếu](../results/clustering_comparison.csv).
- **02:** Two Moons từ 2.000 đến 10.000 mẫu, năm lần đo mỗi thuật toán/kích thước. Đủ 50 lần đo; đọc chất lượng cùng runtime vì GDPC có cấu hình gộp thành một cụm. [Từng lần đo](../results/runtime_runs.csv), [tổng hợp](../results/runtime_comparison.csv), [biểu đồ](../figures/runtime_comparison.png).
- **03:** đã chạy 10 cấu hình trên Kaggle CPU; khảo sát `core_ratio` ở 0.3/0.5/0.7/0.9/1.0, lấy 0.7 làm mốc; giữ các điều kiện khác cố định. Đã có [kết quả, hình và phân tích](EXPERIMENT03_04.md).
- **04:** đánh giá trên Iris với quy tắc chọn `dc` không tối ưu theo nhãn thật; PCA chỉ phục vụ trực quan hóa. Đã có [kết quả, hình và phân tích](EXPERIMENT03_04.md).

Hai run trên được gửi bằng `mode="online"`. Máy local hiện đã cấu hình W&B online trong `.env`; file này được Git bỏ qua và không được commit. Mặc định trong workflow vẫn là `disabled` nếu không nạp `WANDB_MODE`. Molab cần cấu hình secrets riêng trong notebook.

## Cách đọc kết quả

Mỗi lần chạy phải xác định được dữ liệu/partition, preprocessing, thuật toán, tham số, seed, môi trường và phạm vi đo. Số liệu tác giả, số liệu nhóm và số liệu ước lượng từ hình phải được phân biệt. Không coi dataset thay thế hoặc cấu hình chưa xác minh là tái hiện chính xác.

- [Giao thức thực nghiệm](experimental_protocol.md)
- [Kết quả và phân tích giới hạn](EXPERIMENT_RESULTS.md)
- [Hướng dẫn chạy](getting-started.md)
- [Kế hoạch chi tiết](project-plan.md)
