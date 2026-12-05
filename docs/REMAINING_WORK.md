# Việc còn lại — cập nhật 04/12/2026

**Cập nhật 05/12/2026:** Experiment 03/04 đã chạy xong trên Kaggle CPU (10 + 4 lượt thành công). Pendigits/Letter code tác giả hết budget 4/8 giờ; các lượt nhóm đã có kết quả. [Kết quả 03/04](EXPERIMENT03_04.md), [báo cáo Experiment 01](../results/experiment01_review/task06-kaggle-20261204-final/report.html), [bằng chứng Kaggle](KAGGLE_RUNS.md). Notebook 01 mặc định đọc archive đã đo.

Kiểm tra lượt chuẩn bị: **125 test đạt**; Marimo check 03/04 không lỗi; export HTML 03/04 ở chế độ chưa chạy và export session 01 từ archive đều thành công. Đã so byte 36 file nhãn nhóm, CSV kết quả và manifest với run gốc; cả 38 file giữ nguyên. Các test thiết kế/điều phối dùng dữ liệu nhỏ hoặc model giả lập, không thay cho việc chạy thực nghiệm 03/04 thật.

| Hạng mục | Trạng thái | Bước còn lại |
| --- | --- | --- |
| Experiment 01 nhóm | 36 lượt thành công, 4 Machine blocked | Giữ kết quả đo; không cần fit lại |
| Đối chiếu tác giả | 7 dataset thành công, Pendigits/Letter timeout | Ghi giới hạn; có thể nghiên cứu tiếp khi cần |
| Review kết quả đã có | Đã cập nhật timeout Kaggle và phụ lục Machine | [Mở HTML](../results/experiment01_review/task06-kaggle-20261204-final/report.html) |
| Experiment 02 | Đã có kết quả cục bộ | Dùng đúng CSV/manifest cùng lượt |
| Experiment 03 | 10 cấu hình thành công trên Kaggle CPU | Đã có CSV, nhãn, hình, session, phân tích; còn xuất bản |
| Experiment 04 | 4 thuật toán thành công trên Kaggle CPU | Đã có CSV, nhãn, hình, session, phân tích; còn xuất bản |
| Machine | Đã chạy giả thuyết 8 khoảng PRP UCI (7d/6d), chưa xác nhận nhãn paper | [Kết quả và nguồn](MACHINE_RECONSTRUCTION.md); cần xác nhận file/quy tắc gốc nếu muốn tái hiện chính xác |
| Báo cáo cuối | Report.pdf hiện là bản thảo | Tích hợp kết quả 03/04 đã có và phân tích; kiểm tra định dạng, số trang theo đề bài |
| Molab / W&B | Chưa xuất bản kết quả mới | Chuẩn bị session; cần project/entity chung cho W&B và lượt xuất bản riêng |

## Thiết kế đã cố định cho 03/04

Experiment 03 dùng Zoo và Two Moons (2.000 mẫu, noise=0.05, seed=42, shuffle=True, dc=0.1 như Experiment 02). Zoo dùng dc trong registry. Giữ cùng ma trận và thứ tự cho cả năm core_ratio 0.3/0.5/0.7/0.9/1.0, mốc 0.7. Ghi ACC/ARI/NMI/Homogeneity, thời gian fit, số cụm/lõi/biên/noise và độ lệch từng metric với mốc. Một seed chỉ cho phép nhận xét độ nhạy trong điều kiện đó.

Experiment 04 phân cụm trên cả bốn đặc trưng Iris sau min–max. Chọn dc bằng phân vị 2% của khoảng cách Euclid dương giữa các cặp điểm, cố định trước khi đánh giá; hàm chọn ngưỡng chỉ nhận X. Đây là quy tắc nhóm, không phải tham số được xác nhận từ tác giả. Baseline nhận k=3; GDPC không nhận k. PCA chỉ phục vụ vẽ. Mỗi lượt lưu CSV, nhãn, môi trường, hash nguồn và manifest; từ chối ghi đè thư mục đã tồn tại.

## Chạy sau

Từ root repo, dùng môi trường đã có dependencies:

```powershell
$python = '.\tmp\task04-env\Scripts\python.exe'
& $python -X utf8 -m src.supplemental_experiments 03 --output results/experiment03/prepared-20261204 --tracking offline
& $python -X utf8 -m src.supplemental_experiments 04 --output results/experiment04/prepared-20261204 --tracking offline
```

Các lệnh trên là cách chạy lại local; lượt đo mới nhất đã chạy trên Kaggle với thư mục riêng, xem liên kết ở đầu tài liệu. Sau khi có kết quả, mở notebook tương ứng với `GDPC_REUSE_ARCHIVE` trỏ đúng thư mục để đọc CSV và hình. Hoặc đặt `GDPC_RUN_PENDING=1` cùng `GDPC_RESULTS_DIR` đến thư mục mới rồi Run All. Mặc định không bật biến chạy.

Đối chiếu code tác giả còn lại, chạy tuần tự khi máy có thể giữ hoạt động lâu:

```powershell
& $python -X utf8 -m benchmarks.author_batch --output results/author_reference/task06-extended-budget-20261204 --datasets pendigits letter
& $python -X utf8 -m benchmarks.finish_author_review --authors results/author_reference/task06-extended-budget-20261204 --team-archive results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899 --output results/experiment01_review/task06-extended-budget-20261204-final
```

Pendigits chưa có checkpoint nên phải tính lại từ đầu. Budget 4/8 giờ là giới hạn, không phải thời gian dự đoán. Không dùng JSON lỗi ở `rejected-parallel-attempts/` thay cho hai lượt này.
