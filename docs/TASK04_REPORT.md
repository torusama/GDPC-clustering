# Báo cáo hoàn tất TASK 04 — DPC

Ngày kiểm tra: 04/12/2026. Phạm vi: hoàn thiện DPC baseline và kiểm tra tích hợp; không thực hiện toàn bộ Task 06–09. Giải thích thuật toán và cách chạy nằm trong [DPC.md](DPC.md).

## A. Kiểm tra repository trước khi sửa

- Working tree ban đầu chỉ có hai file tham chiếu chưa được Git theo dõi: `paper/TASK.xlsx` và `paper/clustering-paper.md`. Không sửa hai file này. Không thấy `BBH.docx`.
- Đã đọc bảng phân công, đề ở `paper/clustering-paper.md` và `docs/assignment.md`, kế hoạch, kiến trúc, giao thức, code thuật toán, loader, metrics, factory, timer, workflow, notebook 01/02/04 và các kiểm thử liên quan. Hai bản đề chỉ khác biểu diễn tệp, `git diff --no-index` không thấy khác nội dung dòng. Truy cập URL đề chính thức qua công cụ web bị lỗi; dùng bản đề có sẵn trong repository để đối chiếu.
- Đã đọc PDF GDPC trong `paper/`, đặc biệt Mục 2, Hình 1, Bảng 6–7 và Hình 9; đọc paper DPC gốc từ đường dẫn được giao. Không lấy code tác giả làm mẫu.
- DPC trước đó đã có cutoff density, khoảng cách từng hàng, root, delta/parent, gamma, chọn tâm xác định và truyền nhãn. Không có bằng chứng công thức cốt lõi của baseline đang sai theo giao thức nhóm.
- Phần thiếu: hàm tính ma trận đầy đủ, chế độ full, decision graph, kiểm thử trung gian và bằng chứng xử lý lớn riêng cho Task 04. Validation kiểu tham số còn sơ sài; dc dạng không phải số có thể gây lỗi không nhất quán. Comment và các câu lệnh gộp khiến code khó giải thích.
- Quy tắc cha cùng mật độ và dùng k cho trước đã có trong giao thức, nhưng cần giải thích rõ so với phương trình strict-higher-density của paper. Không tự đổi chính sách để làm điểm số đẹp hơn.
- `docs/BASE.md` còn mô tả giai đoạn khung chưa cài thuật toán; HANDOFF và EXPERIMENT_RESULTS mới hơn đã ghi nhận có triển khai. Xem BASE là tài liệu hợp đồng, dùng code và giao thức hiện tại để đánh giá trạng thái. Trạng thái “Chưa xong” trong bảng phân công là trạng thái kế hoạch, không được dùng làm bằng chứng thuật toán chưa có.
- Kiểm tra trước sửa: `python -m pytest -q` đạt 45/45.

## B. Các file thay đổi

| File | Hàm / thay đổi | Lý do |
| --- | --- | --- |
| `src/dpc.py` | `_euclidean_distances`, `compute_distance_matrix` | Ma trận Euclid kiểm tra độc lập, phát hiện tràn khoảng cách |
| `src/dpc.py` | `DPC.__init__`, `DPC.fit` | Giữ constructor cũ, thêm tùy chọn `distance_mode`, validation rõ ràng và metadata JSON |
| `src/dpc.py` | `_compute_density` | Đếm `d < dc`, loại chính mẫu, giữ điểm trùng khác chỉ số |
| `src/dpc.py` | `_compute_separation` | Delta/parent theo thứ tự mật độ; chỉ sắp lại X một lần, tránh copy tập ứng viên mỗi vòng |
| `src/dpc.py` | `_select_centers`, `_assign_labels` | Tách quy tắc gamma và truyền nhãn, báo lỗi khi cha chưa có nhãn |
| `src/visualization.py` | `plot_dpc_decision_graph` | Thêm helper từ kết quả đã fit; lưu ảnh và trả figure/axes cho notebook |
| `tests/test_dpc.py` | 57 trường hợp pytest | Khoảng cách tính tay, mật độ, cha, gamma, tâm, nhãn, biên, hai mode, plotting và tích hợp Iris |
| `benchmarks/__init__.py`, `benchmarks/dpc_smoke.py` | `main` | Lệnh kiểm tra 2k–10k độc lập với fast tests, có provenance và output riêng |
| `docs/DPC.md` | Tài liệu thuật toán | Công thức, ví dụ, Mermaid, độ phức tạp, cách dùng và giới hạn |
| `docs/TASK04_REPORT.md`, `docs/README.md` | Báo cáo và liên kết | Tra cứu bằng chứng và ma trận hoàn thành |
| `results/dpc_validation/20261204T071137571962Z/` | CSV, manifest, hình và chứng cứ | Số liệu thật của lần kiểm tra này, không ghi đè thực nghiệm đã có |

Code thêm/sửa dùng tên tiếng Anh, câu lệnh tách rõ; mỗi hàm có một dòng comment bắt đầu bằng chữ thường. Hàm quan trọng có docstring. Không thêm gói DPC hoặc thư viện thuật toán mới; phần thuật toán chỉ dùng NumPy/SciPy và thư viện chuẩn, plotting dùng Matplotlib có sẵn.

## C. Chín yêu cầu trong TASK.xlsx

Các hàng dưới đây giữ thứ tự chín gạch đầu dòng của mục DPC trong bảng phân công.

| # | Yêu cầu | Vị trí | Bằng chứng | Trạng thái |
| --- | --- | --- | --- | --- |
| 1 | Phương pháp tính ma trận khoảng cách | `compute_distance_matrix` | `test_distance_matrix`, `test_distances_against_reference`, equivalence tests | Completed and verified |
| 2 | Mật độ cục bộ | `_compute_density` | `test_worked_example`, `test_density_boundary_and_duplicates` | Completed and verified |
| 3 | Khoảng cách đến điểm mật độ cao hơn | `_compute_separation` | Ví dụ delta/parent tính tay, kiểm tra hòa và chuỗi cha; khác biệt total-order được công bố | Completed and verified |
| 4 | Biểu đồ quyết định | `plot_dpc_decision_graph` | Tests kiểm tọa độ, tâm, lưu ảnh, không refit; ảnh thật đã xem trực tiếp | Completed and verified |
| 5 | Cơ chế chọn tâm | `_select_centers` | `test_center_ranking`, ví dụ tính tay, trường hợp suy biến | Completed and verified |
| 6 | Gán nhãn điểm còn lại | `_assign_labels` | Truyền nhãn qua cha, giữ nhãn tâm, phát hiện cha chưa xử lý, ví dụ khác nearest-center | Completed and verified |
| 7 | Quy tắc tâm tái lập | `_select_centers` và metadata | Root trước, gamma/rho/index; repeated fit và kết quả giống bản cũ | Completed and verified |
| 8 | Kiểm thử tính đúng đắn | `tests/test_dpc.py` | 57 test DPC, toàn repo 95 test | Completed and verified |
| 9 | Xử lý dữ liệu lớn để so tốc độ | `benchmarks/dpc_smoke.py` | Hoàn thành 2k/4k/6k/8k/10k, chất lượng và runtime trong CSV | Completed and verified |

## D. Lệnh đã chạy và kết quả

- `python -m pytest -q tests/test_dpc.py`: 57 passed, 0 failed, 0 skipped.
- `python -m pytest -q`: 95 passed, 0 failed, 0 skipped. Không có lỗi test ngoài phạm vi Task 04 trong lần chạy này.
- `python -m benchmarks.dpc_smoke`: năm kích thước hoàn thành. Không có warm-up, mỗi kích thước một lần, timer bao quanh `fit_predict` qua `run_clustering`. Đây là smoke DPC, không phải phép so sánh chính thức với GDPC.
- Chạy ví dụ tính tay ở test cho cả hai mode: rho `[1,2,1,0]`, delta `[1,9,1,8]`, parent `[1,-1,1,2]`, gamma `[1,18,1,0]`, tâm `[1,0]`, nhãn `[1,0,0,0]` đều đúng.
- Kiểm tra tương thích bản DPC ở HEAD trước sửa trên tám bộ dữ liệu: singleton, identical, ví dụ tính tay, dữ liệu ngẫu nhiên 1/2/30 chiều và Two Moons 2k/10k. Labels, centers, rho, delta, gamma và parents giống hoàn toàn. Commit tham chiếu lưu trong `legacy_compatibility.json`.
- Kiểm tra AST: các hàm mới trong DPC, bộ test và benchmark đều có một dòng comment bắt đầu bằng chữ thường; các hàm sản phẩm có docstring.
- Đã tạo và xem trực tiếp `decision_graph.png`; đây là chín điểm tự tạo ở hai vùng tách biệt, lấy từ DPC thật. Tâm là chỉ số 2 và 7, không sao chép hình paper.
- Import thực tế notebook 01, 02, 04 bằng `runpy.run_path` trong môi trường Marimo riêng thành công. Kiểm tra cú pháp notebook cũng có trong test tích hợp.
- `tmp/task04-env/Scripts/python.exe -X utf8 -m marimo export html notebooks/02_runtime_comparison.py -o tmp/task04-notebook02.html`: exit 0, thực thi headless toàn bộ notebook 02 với 50/50 dòng đo thành công và 10/10 warm-up thành công. Tracking disabled, output trong `tmp/task04-notebook02`, không ghi đè kết quả chính thức. Tóm tắt lưu trong `notebook_validation.json`.

Số liệu smoke từ [CSV](../results/dpc_validation/20261204T071137571962Z/smoke.csv):

| n | d | mode | Runtime (giây) | Số cụm | ACC | ARI | NMI |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2.000 | 2 | rowwise | 0.152103 | 2 | 1 | 1 | 1 |
| 4.000 | 2 | rowwise | 0.365256 | 2 | 1 | 1 | 1 |
| 6.000 | 2 | rowwise | 0.630068 | 2 | 1 | 1 | 1 |
| 8.000 | 2 | rowwise | 1.019057 | 2 | 1 | 1 | 1 |
| 10.000 | 2 | rowwise | 1.881299 | 2 | 1 | 1 | 1 |

Peak memory không được đo. Manifest ghi môi trường, fingerprint dữ liệu, hash `src/dpc.py`, tham số và chính sách; không suy ra peak memory từ kích thước lý thuyết. Runtime phụ thuộc máy và tải hệ thống, không so trực tiếp với số giây trên máy tác giả.

## E. Quyết định khoa học

- Mật độ cutoff loại chính mẫu, ngưỡng nghiêm ngặt `< dc`; không dùng Gaussian.
- Euclid chính xác, rowwise mặc định; full tùy chọn. Không xấp xỉ nearest-neighbor.
- dc được truyền trực tiếp; giữ dc từ cấu hình hiện hành, không tối ưu bằng nhãn thật.
- Hòa mật độ theo index tạo total order; cha có thể cùng mật độ, khác phương trình `rho[j] > rho[i]` gốc. Hòa khoảng cách theo thứ tự mật độ, không mặc định theo index nhỏ nhất trong mọi trường hợp.
- Root là điểm đầu tiên trong thứ tự mật độ; delta là khoảng cách xa nhất của root, sentinel cha -1.
- Tâm: root rồi gamma giảm dần, hòa mật độ giảm dần rồi index tăng dần. k có trước, không phải tự khám phá số cụm.
- Không có halo/noise trong baseline; gán toàn bộ điểm qua cha. Không mượn nhóm lõi hoặc ngưỡng nhóm của GDPC.
- Hai mode có cùng kết quả theo các kiểm tra; tiết kiệm bộ nhớ không làm thời gian thoát khỏi O(n²) khi d cố định. Workspace khoảng cách O(n), tổng bộ nhớ phụ rowwise O(nd+n).

## F. Tích hợp và ảnh hưởng artifact

Constructor `DPC(dc, n_clusters)`, `BaseClusterer`, `fit`, `fit_predict`, `result_` và `ClusteringResult` giữ tương thích. Factory/loader/timer/metrics/workflow không bị sửa. Experiment 01 và 02 vẫn nhận DPC như cũ; Iris đi qua toàn bộ loader–factory–timer–metrics trong test.

Các kết quả cũ ở `results/clustering_performance.csv`, `clustering_comparison.csv`, `runtime_runs.csv`, `runtime_comparison.csv`, các manifest và hình chính thức không bị ghi đè. Không thấy thay đổi nhãn trong tám bộ đối chiếu với bản cũ, nhưng đây không phải chứng minh trên mọi dữ liệu. Nếu công bố runtime cho phiên bản mới, phải chạy lại DPC và GDPC cùng môi trường theo giao thức năm repeats; không trộn thời gian cũ với code đã đổi cách cấp phát bộ nhớ/validation. Các manifest cũ không tự có những khóa metadata mới.

Notebook 04 vẫn là khung Task 09; không tuyên bố thực nghiệm Iris đầy đủ hoặc ablation đã hoàn thành. Dataset bị chặn vẫn giữ nguyên; không chế kết quả Bảng 6 hoặc ACC tác giả.

## G. Giới hạn và môi trường

DPC này không có strict-density mode nhiều root, tự chọn dc, chọn tâm tương tác, Gaussian hoặc halo. Đây là tính năng tùy chọn ngoài baseline và được chủ động giữ ngoài phạm vi để code dễ hiểu. Với d lớn, bản sao X theo thứ tự mật độ vẫn chiếm O(nd); full cần bộ nhớ bậc hai. Không có kiểm tra hiệu năng bằng ngưỡng giây cứng theo máy.

Môi trường ban đầu không có Marimo. Lần cài đầu vào Python chung gây xung đột websockets với pyppeteer; đã gỡ các gói mới thêm và khôi phục websockets 10.4, uvicorn 0.42.0. Marimo 0.26.1 dùng trong `tmp/task04-env`, không commit môi trường hoặc thay requirements. W&B không bắt buộc cho test và smoke; chưa xuất bản W&B/Molab.

Không chạy lại toàn bộ notebook 01 với dữ liệu mạng trong Task 04. Notebook 02 đã thực thi headless qua export HTML; notebook 01/04 mới kiểm tra import trong lần này. Không coi import notebook là bằng chứng Run All.
