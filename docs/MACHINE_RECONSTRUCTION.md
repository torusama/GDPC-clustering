# Machine: paper công bố gì và cách tái dựng có cơ sở

## Final decision — 10 December 2026

Machine is **excluded from the labeled main reproduction under the core-scope
option**, rather than left as a pending run. This decision is recorded in
[reproduction_scope.json](../configs/reproduction_scope.json) and the
[primary-source decision record](../results/machine_reconstruction/scope_decision_20261210/decision.json).

The paper's 209/7/8 shape does not specify an eight-class target vector. UCI's
source documentation explicitly describes PRP as continuously valued. A fresh
check of the author repository at tree `28b118fdb85e9f72782cf83669fba4602bfd5020`
finds the release code and four synthetic datasets, with no processed Machine
labels. The PRP interval hypothesis below has already been executed and all ten
prediction sets verified. It cannot identify the paper's missing mapping.

The report therefore evaluates 28/28 eligible main cases on seven datasets,
covering 28/32 originally planned cases (87.5%). The four excluded entries remain
visible with no invented external scores. Supplemental Letter/Segment cases do
not increase this coverage. No additional Machine Colab run or label-threshold
search is required. Exact Machine reproduction can reopen only if the original
target labels or an explicit author mapping becomes available.

This closes the handling decision without claiming the missing scientific fact
has been recovered. The report presents the investigation, its failure to
establish equivalence, and the consequences for the scope and conclusions.
The dated sections below are retained as the investigation history.

## Kết luận ngày 04/12/2026

Đã tìm được **quy tắc tám khoảng PRP được UCI công bố**, tạo một nhánh Machine chạy được với nhãn được định nghĩa rõ. Nhánh `7d` có đúng 209 mẫu, bảy đặc trưng và tám khoảng nhãn, khớp ba con số trong Bảng 5. Tuy nhiên paper không xác nhận đã dùng quy tắc này; chạy hàm tác giả với giả thuyết đó chưa khớp Bảng 6. Vì vậy đây là **kiểm chứng giả thuyết tái dựng**, chưa phải khôi phục được bộ nhãn/preprocessing gốc của paper.

[Báo cáo HTML](../results/machine_reconstruction/prp-uci-ranges-20261204/report.html) · [CSV](../results/machine_reconstruction/prp-uci-ranges-20261204/results.csv) · [Nhãn suy ra](../results/machine_reconstruction/prp-uci-ranges-20261204/derived_labels.json) · [Manifest](../results/machine_reconstruction/prp-uci-ranges-20261204/manifest.json) · [Mã chạy lại](../benchmarks/machine_prp_review.py).

**Chạy lại trên Kaggle CPU:** [job Machine](https://www.kaggle.com/code/vtan2405/gdpc-machine-prp-20261205-run) đã hoàn tất 10 lượt của hai nhánh 6d/7d. Đã tải [CSV và nhãn](../results/kaggle/downloads/machine-prp-20261205-v1/machine-results/results.csv), tính lại metric từ nhãn và xác nhận cả 10 vector nhãn khớp bản local; [validation](../results/kaggle/downloads/machine-prp-20261205-v1/validation.json). Runtime Kaggle được lưu riêng. Đây vẫn là giả thuyết dùng khoảng PRP của UCI; paper chưa xác nhận cách tạo nhãn này.

## Đọc lại paper

- Trang 7, Mục 4.1.2: Machine dẫn tài liệu [23].
- Trang 9, Bảng 5: Machine có `Instances=209`, `Dimensions=7`, `Clusters=8`. Cột cuối tên là **Clusters**; bảng không cung cấp vector nhãn hay quy tắc phân lớp.
- Trang 9, Bảng 6: GDPC dùng `dc=0.106`, ARI `0.50151`, NMI `0.53098`, Homogeneity `0.42842`.
- Trang 12, Data Availability và trang 13, tài liệu [23]: chỉ dẫn chung tới UCI, không có file Machine đã xử lý hoặc mapping nhãn.

Nguồn: [paper trên Wiley](https://onlinelibrary.wiley.com/doi/10.1155/2022/4176101). [Repository tác giả](https://github.com/yongbiaoLi/GDPC) công bố source và dữ liệu synthetic; file main đọc một thư mục local và cột cuối làm nhãn, không chỉ rõ cấu hình riêng cho Machine.

## Manh mối đã bỏ sót trước đây

[UCI Computer Hardware](https://archive.ics.uci.edu/dataset/29/computer+hardware) là dữ liệu hồi quy. File [machine.names](https://archive.ics.uci.edu/ml/machine-learning-databases/cpu-performance/machine.names) nói PRP là giá trị liên tục, đồng thời đưa bảng phân bố PRP với **tám khoảng** sau:

| Nhãn nhánh tái dựng | Khoảng PRP được UCI liệt kê | Số mẫu UCI | Số mẫu kiểm tra trên raw |
| --- | --- | --- | --- |
| 0 | 0–20 | 31 | 31 |
| 1 | 21–100 | 121 | 121 |
| 2 | 101–200 | 27 | 27 |
| 3 | 201–300 | 13 | 13 |
| 4 | 301–400 | 7 | 7 |
| 5 | 401–500 | 4 | 4 |
| 6 | 501–600 | 2 | 2 |
| 7 | Trên 600 | 4 | 4 |

Đây là bảng histogram của một biến hồi quy, **không tự nó chứng minh UCI cung cấp bài toán phân loại tám lớp hoặc paper đã dùng các khoảng này làm nhãn**. Nhưng nó cho một giả thuyết có nguồn độc lập với điểm số, tốt hơn việc tự chọn quantile/ngưỡng để đạt tám lớp. Các ngưỡng không được điều chỉnh sau khi xem metric.

Những kết luận cũ rằng chưa có target tám lớp nguyên bản vẫn áp dụng cho tái hiện chính xác; phần điều tra cũ đã bỏ sót cơ sở để dựng nhánh kiểm chứng này.

## Hai nhánh đã chạy

1. **7d:** X gồm `MYCT, MMIN, MMAX, CACH, CHMIN, CHMAX, ERP`; y là khoảng PRP theo bảng trên. Bỏ VendorName, ModelName và PRP khỏi X. Đây là cách ghép tự nhiên để có bảy cột số khi tách PRP làm biến dùng đánh giá, chưa được tác giả xác nhận. ERP là hiệu năng được ước lượng từ nghiên cứu nguồn, liên quan chặt với PRP; không coi nhánh này đã được xác minh về rò rỉ thông tin hoặc tương đương preprocessing paper.
2. **6d:** chỉ sáu thuộc tính phần cứng, bỏ thêm ERP; giữ cùng y, thứ tự dòng và quy tắc min–max. Đây là đối chứng schema, không chọn nhánh theo độ gần paper.

Mỗi nhánh chạy GDPC/DPC/K-Means/FCM của nhóm và ba hàm GDPC nguyên bản của tác giả. `dc=0.106`, core_ratio=0.7, seed=42; baseline k=8 theo số khoảng đã định nghĩa, GDPC không nhận k. Không tìm dc/seed hoặc chọn ngưỡng theo điểm. Phép đo này chạy riêng cục bộ do chỉ có 209 mẫu; không gộp runtime vào batch Kaggle hay batch tốc độ chính.

Raw SHA-256 là `c95f0e52fb8381a14a24aa7e9f4b50f72a08639ecfd8cc619ab779919dbd448b`. Bản raw, `machine.names`, source tác giả, nhãn suy ra, input min–max 6d/7d, prediction và hash mã nguồn đều được lưu trong archive.

## Kết quả nhánh 7d

| Implementation | ACC | ARI | NMI | Homogeneity | Cụm / noise |
| --- | --- | --- | --- | --- | --- |
| Hàm GDPC tác giả | 0.631579 | 0.127517 | 0.213973 | 0.133237 | 6 / 0 |
| GDPC nhóm | 0.617225 | 0.239292 | 0.312410 | 0.221551 | 6 / 15 |
| DPC nhóm | 0.339713 | -0.009389 | 0.243201 | 0.254412 | 8 / 0 |
| K-Means nhóm | 0.569378 | 0.337661 | 0.482232 | 0.502967 | 8 / 0 |
| FCM nhóm | 0.425837 | 0.220005 | 0.422348 | 0.502463 | 8 / 0 |

Các chỉ số trên so với **partition PRP suy ra từ khoảng UCI**, không phải nhãn ground truth của paper đã được xác minh. Sentinel dương của hàm tác giả được giữ nguyên và được metric xem như một cụm; số `noise=0` chỉ đếm nhãn -1, không phải khẳng định không còn điểm chưa gán về tâm theo ngữ nghĩa thuật toán.

So với các số GDPC trên paper, hàm tác giả ở nhánh 7d lệch ARI `0.373993`, NMI `0.317007`, Homogeneity `0.295183`. Không khớp điểm chưa đủ chứng minh quy tắc PRP là sai, vì preprocessing, dữ liệu đã xử lý và môi trường gốc vẫn chưa biết; cũng không đủ để xác nhận đây là cách paper đã làm.

Nhánh 6d cho GDPC nhóm và hàm tác giả cùng điểm đánh giá với 7d trong lượt này; các baseline khác có thay đổi. CSV lưu cả hai nhánh và ba metric nội tại Silhouette, Davies–Bouldin, Calinski–Harabasz. Metric nội tại loại nhãn -1 và ghi số mẫu/coverage, nên phải đọc cùng mức loại noise; chúng đánh giá cấu trúc X, không xác nhận nhãn PRP hay thay thế ARI/NMI của paper.

## Cách đưa vào báo cáo

Đoạn có thể tích hợp vào phần phân tích sai lệch:

> Paper liệt kê Machine gồm 209 mẫu, 7 chiều và 8 cụm nhưng chỉ dẫn chung tới UCI. Tệp UCI gốc là dữ liệu hồi quy với sáu thuộc tính phần cứng, PRP và ERP; không có cột nhãn phân loại tám lớp. Nhóm xây dựng một giả thuyết tái dựng bằng tám khoảng PRP được mô tả sẵn trong machine.names, kiểm tra đúng số mẫu mỗi khoảng và đánh giá trên hai schema sáu/bảy chiều. Với schema bảy chiều, hàm GDPC gốc cho ARI 0.12752, khác 0.50151 được báo cáo trong paper. Vì chưa có bằng chứng về nhãn và preprocessing tác giả, kết quả này được trình bày như kiểm chứng giả thuyết, không được xem là tái hiện chính xác hàng Machine của Bảng 6.

Hàng Machine chính tiếp tục ghi **chưa xác minh nhãn/preprocessing paper**, không đổi các ô thiếu thành 0. Bảng phụ này cung cấp kết quả thật có thể tái lập, thay vì để phần xử lý Machine chỉ có một ghi chú blocked. Những thực nghiệm còn lại và Iris không cần đợi vấn đề Machine để hoàn thiện.

Phụ lục đã được ghép vào [HTML Experiment 01 hiện hành](../results/experiment01_review/task06-kaggle-20261204-final/report.html) và notebook 01; session đã được xuất lại từ CSV. Finalizer sẽ nhận diện archive này để đính kèm nguyên bản vào review sau khi các job Kaggle kết thúc. Kết quả fit chính không thay đổi. Có thể chỉ định archive khác bằng `--machine-review`; công cụ từ chối thay thế một snapshot phụ lục khác đã có trong cùng review.

W&B đã lưu **offline run `qou6ftai`** gồm bảng 10 lượt, nhãn dự đoán, raw, metadata và source snapshot; chỉ ghi lại phép đo đã có, không fit thêm. [Biên nhận tracking](../results/machine_reconstruction/prp-uci-ranges-20261204-tracking.json). Chưa đồng bộ lên project công khai.

## Chạy lại

```powershell
& tmp/task06-author-env/Scripts/python.exe -X utf8 -m benchmarks.machine_prp_review --raw results/machine_reconstruction/prp-uci-ranges-20261204/machine.data --names results/machine_reconstruction/prp-uci-ranges-20261204/machine.names --source results/machine_reconstruction/prp-uci-ranges-20261204/GDPC_release.py --output results/machine_reconstruction/new-run
```

Output phải là thư mục mới. Để xác nhận cách paper thực sự tạo y, cần file đã xử lý có thứ tự dòng và nhãn, hoặc quy tắc nhãn/features/normalization từ tác giả. Chưa gửi email hoặc issue ra ngoài. Nội dung cần hỏi đã được xác định: tác giả có dùng tám khoảng PRP của UCI hay không; bảy đặc trưng nào được giữ; có dùng ERP hay mã hóa ID không; thứ tự và normalization của file Bảng 6 là gì.
