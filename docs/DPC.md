# DPC: cách cài đặt và giải thích

DPC tìm tâm cụm bằng hai dấu hiệu: có nhiều điểm ở gần và cách xa các điểm có mật độ cao hơn. Sau khi chọn tâm, mỗi điểm nhận nhãn từ điểm cha. Nhờ truyền nhãn theo chuỗi điểm gần nhau, cụm không buộc phải có dạng hình cầu.

Tài liệu đối chiếu: [DPC gốc, Rodriguez và Laio, 2014](https://doi.org/10.1126/science.1242072), [bản PDF](https://bpb-us-e1.wpmucdn.com/sites.psu.edu/dist/0/64854/files/2017/03/9-2dhti48.pdf), và `paper/paper.pdf`, Mục 2.1–2.4, Hình 1 của [Wang và cộng sự, 2022](https://doi.org/10.1155/2022/4176101). Cài đặt từ công thức, không dùng mã nguồn của tác giả hoặc gói DPC có sẵn.

## Công thức và các bước

Với X có n mẫu, d đặc trưng:

1. Khoảng cách Euclid: `D[i,j] = sqrt(sum((X[i,l] - X[j,l])**2))`. Khoảng cách đo độ gần nhau trong không gian đặc trưng đã chuẩn hóa.
2. Mật độ cục bộ: `rho[i] = sum(j != i, D[i,j] < dc)`. Không đếm chính mẫu; điểm trùng tọa độ nhưng khác chỉ số vẫn là hàng xóm. Dấu `<` là nghiêm ngặt, không dùng `<=`.
3. Sắp xếp theo mật độ giảm dần, hòa theo chỉ số đầu vào tăng dần. Điểm đầu tiên là root.
4. Với mỗi điểm còn lại, chọn điểm đứng trước gần nhất làm cha và lấy khoảng cách đến cha làm `delta`. Nếu nhiều ứng viên cùng khoảng cách, chọn ứng viên xuất hiện sớm nhất trong thứ tự mật độ. Root có `delta = max(D[root,:])`, cha bằng `-1`.
5. Tính `gamma = rho * delta`. Điểm có cả mật độ lẫn khoảng cách lớn là ứng viên tâm.
6. Chọn root trước, rồi lấy thêm k-1 tâm theo gamma giảm dần, hòa theo mật độ giảm dần rồi chỉ số tăng dần.
7. Gán nhãn tâm theo thứ tự tâm: 0, 1, ..., k-1. Duyệt theo thứ tự mật độ; điểm chưa có nhãn nhận nhãn cha. Cha luôn đứng trước con nên đã có nhãn. Nhãn tâm được giữ nguyên.

```mermaid
flowchart TD
    A[X: ma trận n x d đã tiền xử lý] --> B[Kiểm tra dữ liệu và tham số]
    B --> C{Chế độ khoảng cách}
    C -->|full| D[Tính và giữ ma trận Euclid n x n]
    C -->|rowwise| E[Tính từng hàng khi cần]
    D --> F[Đếm rho với khoảng cách nhỏ hơn dc]
    E --> F
    F --> G[Sắp theo mật độ rồi chỉ số]
    G --> H[Tính delta và điểm cha]
    H --> I[gamma = rho nhân delta]
    I --> J[Chọn root và k-1 tâm theo gamma]
    J --> K[Gán nhãn tâm rồi truyền nhãn qua cha]
    K --> L[ClusteringResult: labels, centers, metadata]
    L --> M[Đánh giá sau fit]
    L --> N[Decision graph từ rho và delta]
```

## Điều nào thuộc paper, điều nào là lựa chọn nhóm?

| Nội dung | Paper / giao thức hiện tại |
| --- | --- |
| Mật độ cutoff, khoảng cách Euclid, delta của root, truyền nhãn qua cha | Theo mô tả DPC trong Mục 2 của paper GDPC |
| Điều kiện cha trong công thức gốc | `rho[j] > rho[i]` |
| Điều kiện cha trong code | Điểm đứng trước trong thứ tự mật độ; có thể bằng mật độ. Đây là quy tắc của nhóm để có một root và tránh chuỗi cha chưa được gán nhãn |
| Chọn tâm | Paper dùng decision graph. Nhóm chọn root rồi gamma, với k được cung cấp để benchmark tái lập |
| Số cụm | Biết trước từ giao thức đối chứng, không phải DPC tự suy ra k. GDPC không nhận k nên hai phương pháp có lượng thông tin đầu vào khác nhau |
| dc | Truyền tường minh; không tự tìm percentile, không dò theo nhãn thật |
| Gaussian density | Không triển khai; cutoff là định nghĩa duy nhất của baseline này |
| Khoảng cách rowwise | Lựa chọn tiết kiệm bộ nhớ của nhóm; giữ nguyên khoảng cách và quy tắc thuật toán |
| Halo / noise | Giữ giao thức gán mọi mẫu vào cụm; không có halo hoặc lọc nhiễu |

Bài DPC gốc mô tả halo bằng vùng biên giữa các cụm: điểm thuộc một cụm nhưng nằm trong dc của điểm ở cụm khác. Mật độ cao nhất ở vùng biên tạo ngưỡng đánh giá độ tin cậy cho cụm; các điểm mật độ thấp được xem là halo. Đây là bước đánh giá độ tin cậy sau gán cụm. Baseline hiện tại không thực hiện bước này và không xuất nhãn nhiễu `-1`. Không dùng ngưỡng mật độ nhóm hoặc cách gộp nhóm của GDPC cho DPC.

Thứ tự theo index bảo đảm kết quả giống nhau với cùng đầu vào. Khi đổi thứ tự mẫu, kết quả có thể đổi nếu có các trường hợp hòa; không tuyên bố bất biến với hoán vị.

## Ví dụ tính tay

`X = [[0], [1], [2], [10]]`, `dc = 1.5`, `k = 2`.

```text
D = [[ 0, 1, 2, 10],
     [ 1, 0, 1,  9],
     [ 2, 1, 0,  8],
     [10, 9, 8,  0]]
```

| Chỉ số | x | rho | delta | gamma | parent | nhãn |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 1 | 1 | 1 | 1 | 1 |
| 1 | 1 | 2 | 9 | 18 | -1 | 0 |
| 2 | 2 | 1 | 1 | 1 | 1 | 0 |
| 3 | 10 | 0 | 8 | 0 | 2 | 0 |

Thứ tự mật độ là `[1, 0, 2, 3]`. Root là 1. Hai ứng viên 0 và 2 cùng gamma và mật độ nên chọn 0 trước. Tâm là `[1, 0]`, tọa độ `[[1], [0]]`; nhãn `[1, 0, 0, 0]`. Điểm 10 có mật độ 0 nhưng vẫn nhận nhãn qua cha 2. Ví dụ này minh họa đúng quy tắc, không khẳng định k=2 hoặc dc=1.5 thích hợp cho mọi dữ liệu.

Một ví dụ phân biệt truyền nhãn và gán tâm gần nhất: `X = [0,10,9,8,7,6,5,4]`, `dc=.1`, `k=2`. Mọi rho và gamma bằng 0; tâm là chỉ số 0 và 1. Chuỗi điểm từ 9 về 4 nối qua các điểm đứng trước nên điểm 4 nhận nhãn 1. Tâm gần nhất của điểm 4 là tọa độ 0 (nhãn 0). Vì vậy thay truyền nhãn bằng gán tâm gần nhất sẽ đổi thuật toán.

## Dùng trong code và Marimo

```python
from src.dpc import DPC, compute_distance_matrix
from src.visualization import plot_dpc_decision_graph

X = [[0.0], [1.0], [2.0], [10.0]]
model = DPC(dc=1.5, n_clusters=2)
labels = model.fit_predict(X)
D = compute_distance_matrix(X)
full_model = DPC(dc=1.5, n_clusters=2, distance_mode='full').fit(X)
figure, axes = plot_dpc_decision_graph(model.result_, annotate=True)
```

Hàm vẽ dùng `ClusteringResult` đã fit, không tính lại DPC. Trục ngang là rho, trục dọc là delta; tâm có dấu sao màu đỏ. Có thể truyền `output='tmp/decision.png'` và `color_by_cluster=True`. Backend Agg hỗ trợ headless. Trong Marimo, hiển thị `figure` ở cuối cell hoặc dùng `mo.mpl.interactive(figure)` nếu môi trường hỗ trợ; khi dùng script, gọi `plt.close(figure)` sau khi dùng. `annotate=True` chỉ ghi index khi n <= 100 để tránh chữ phủ kín biểu đồ; điểm trùng tọa độ trên decision graph có thể chồng nhau.

`fit(X)` trả model; `fit_predict(X)` trả bản sao nhãn nguyên. Kết quả có tâm thật lấy từ X và metadata JSON chứa rho/delta/gamma, parent, thứ tự mật độ, root, dc, k yêu cầu/thực tế, chế độ khoảng cách và các chính sách hòa. Không lưu D trong metadata.

Đầu vào phải là ma trận số hữu hạn, không rỗng, có ít nhất một đặc trưng và n >= k. Mẫu đơn, cột hằng, điểm trùng, tất cả mật độ 0 đều hợp lệ. Dữ liệu gây tràn khoảng cách bị từ chối với ValueError. Fit thất bại xóa kết quả trước đó, không để kết quả cũ trông như kết quả mới. Code không đổi X của người gọi.

## Thời gian và bộ nhớ

| Bước | Thời gian | Bộ nhớ phụ |
| --- | --- | --- |
| Ma trận Euclid đầy đủ | O(n²d) | O(n²) |
| rho full / rowwise | O(n²) / O(n²d) | O(n) cho mỗi hàng; full đã giữ D |
| Sắp mật độ | O(n log n) | O(n) |
| delta full / rowwise | O(n²) / O(n²d) | O(n) khoảng cách ứng viên |
| gamma, xếp hạng tâm | O(n log n) | O(n) |
| Truyền nhãn | O(n) | O(n) |

Ở chế độ rowwise, code tạo một bản sao X theo thứ tự mật độ, chiếm O(nd), và các vector O(n). Tổng bộ nhớ phụ O(nd+n); riêng workspace khoảng cách O(n). Không có tensor n×n×d hoặc ma trận khoảng cách n×n. Full giữ D chỉ trong fit và tái sử dụng nó cho rho/delta. Ma trận float64 10.000×10.000 cần khoảng 763 MiB cho riêng D.

Hai chế độ đều tính khoảng cách chính xác và có thời gian tổng O(n²d + n log n), thường viết O(n²) khi d cố định. Giảm bộ nhớ không biến thời gian thành tuyến tính. Rowwise phải tính lại một phần khoảng cách để tiết kiệm bộ nhớ.

## Tích hợp và kiểm tra

Không đổi model factory, loader, metrics, notebook hoặc cấu hình. Luồng vẫn là `load_dataset -> create_model -> run_clustering -> fit_predict -> ClusteringResult -> metrics -> workflow -> notebook/artifacts`. Nhãn thật chỉ dùng sau fit và để cung cấp số lớp theo giao thức đối chứng; không truyền vào DPC.

Experiment 01 giữ dc từ registry như GDPC. Machine, Ecoli, Segment và Pendigits vẫn bị chặn theo registry vì chưa xác minh dữ liệu; không thay nhãn Machine hoặc thay Pendigits bằng Letter Recognition. Bảng 6 chỉ có ARI/NMI/Homogeneity; ACC là phần bổ sung của nhóm, không có ACC tác giả để tính sai lệch tương đối.

Experiment 02 giữ seed 42, noise .05, shuffle, min–max, dc .1, hai cụm; một warm-up, năm lần đo và luân phiên GDPC/DPC. Đây là lựa chọn nhóm. Timer `run_clustering` chỉ bao quanh `fit_predict`, bao gồm tính khoảng cách và dựng kết quả; đánh giá, vẽ và xuất file ở ngoài timer. Iris giữ 150×4, ba cụm; PCA chỉ để vẽ, không đổi đầu vào DPC.

```powershell
python -m pytest -q tests/test_dpc.py
python -m pytest -q
python -m benchmarks.dpc_smoke
python -m benchmarks.dpc_smoke --sizes 2000 4000 --distance-mode full
```

Smoke benchmark độc lập với pytest, mỗi kích thước một lần, không warm-up, không W&B; không thay thế benchmark chính thức năm lần lặp. Mỗi lần lưu thư mục mới `results/dpc_validation/<UTC>/` với CSV, manifest (môi trường, hash code, fingerprint dữ liệu, chẩn đoán) và decision graph thật. Thư mục output đã tồn tại sẽ bị từ chối để tránh ghi đè. Không đo peak memory nên không báo con số suy đoán.

Xem [báo cáo Task 04](TASK04_REPORT.md) để biết kết quả đo thật, chín mục bàn giao và giới hạn.
