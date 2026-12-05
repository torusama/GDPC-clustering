# Task 06 — Review timeout và bằng chứng sai lệch

**Cập nhật Kaggle:** người dùng đã yêu cầu chuyển phép chạy lên Kaggle CPU. Hai job Pendigits/Letter đang chạy độc lập; trạng thái để chạy sau bên dưới mô tả trước yêu cầu mới. [Theo dõi job và lấy kết quả](KAGGLE_RUNS.md).

**Trạng thái hiện hành (04/12/2026):** người dùng yêu cầu để các phép chạy còn lại làm sau. Không còn tiến trình benchmark/finalizer khi kiểm tra. Zoo, Thyroid, Ecoli, Hayes-Roth, Sobar-72, Segment và Segment19 đã thành công. Pendigits chỉ có tiến trình dở dang (log cuối khoảng 30 phút ở clustering), chưa có JSON kết quả; Letter chưa chạy tới trong batch tuần tự. Không đủ bằng chứng xác định vì sao tiến trình dừng. Machine vẫn blocked.

[Báo cáo mới từ 7 kết quả có sẵn](../results/experiment01_review/task06-available-results-20261204/report.html) cập nhật bảng ba nguồn và audit metric. Đầu ra này là review một phần, chưa phải review cuối đủ các lượt tác giả. `review_pipeline.json` ghi `deferred_by_user`; bản trạng thái chờ cũ được giữ bên cạnh. [Lệnh tiếp tục và checklist](REMAINING_WORK.md).

Lượt bổ sung này không thay thuật toán hoặc dữ liệu, không fit lại 36 lượt nhóm đã hợp lệ. Mục tiêu là chạy tiếp bốn lượt **hàm GDPC gốc** đã bị dừng ở 90 giây và cập nhật bảng ba nguồn từ kết quả mới. Kết quả cũ giữ nguyên.

## Giới hạn thời gian mới

| Dataset | Timeout mới | Cơ sở |
| --- | --- | --- |
| Segment | 3600 giây | Paper Bảng 7: 1046.281 giây; cho khoảng 3,4 lần thang thời gian này |
| Segment19 | 3600 giây | Cùng số mẫu với Segment, thêm cột hằng |
| Pendigits UCI | 14400 giây | Paper Bảng 7: 3595.974 giây; cho khoảng bốn lần, không giả định cùng dữ liệu/phần cứng |
| Letter | 28800 giây | 20.000 mẫu, nhánh độc lập có nhiều nhóm; dự phòng gấp đôi Pendigits |

Đây là giới hạn vận hành dự phòng, không phải thời gian chạy dự đoán hoặc so sánh tốc độ công bằng với máy tác giả. Mốc 90 giây trước đó không đủ cơ sở kết luận các lượt này không thể hoàn tất.

`benchmarks/author_batch.py` chạy tuần tự từng dataset để hạn chế áp lực RAM, có kiểm tra RAM trước khi khởi chạy (ít hơn 128 MiB sẽ ghi resource_blocked). Mỗi 30 giây ghi stage, elapsed wall time, CPU time, tổng RSS của cây tiến trình và RAM còn trống. RSS là số đo lấy mẫu, không phải peak bộ nhớ tuyệt đối. Không cấp phát ma trận khoảng cách đầy đủ hoặc thay hàm tác giả.

Worker chỉ ghi ranh giới loading/grouping/density/clustering/evaluation; không wrap từng phép distance hoặc can thiệp vòng lặp tác giả. Runtime là tổng thời gian trong ba hàm gốc, loại thời gian ghi tiến trình và metric. Mỗi dataset có JSON kết quả, log stdout, progress JSON, JSONL tài nguyên và supervision JSON riêng. Lượt thất bại không xóa kết quả đã xong. Chạy lại cùng output sẽ giữ file kết quả có sẵn; muốn đo lại chủ động phải chọn thư mục mới.

## Đường dẫn theo dõi

- Batch gốc mới: `results/author_reference/task06-extended-budget-20261204/`.
- `plan.json`: timeout, tài nguyên đầu lượt, interpreter và hash adapter.
- `<dataset>.progress.json`: giai đoạn gần nhất.
- `<dataset>.resources.jsonl`: heartbeat CPU/RAM.
- `<dataset>.json`: kết quả cuối hoặc lỗi/timeout thực tế.
- `review_pipeline.json`: tiến trình tạo snapshot review.
- Review tạm đã có: `results/experiment01_review/task06-extended-budget-20261204-interim/`.
- Review hiện hành từ kết quả đã có: `results/experiment01_review/task06-available-results-20261204/`.
- Review cuối dự kiến: `results/experiment01_review/task06-extended-budget-20261204-final/`; cần chạy lại finalizer sau khi hai lượt còn lại kết thúc.

Năm kết quả nhỏ Zoo/Thyroid/Ecoli/Hayes-Roth/Sobar-72 đã hợp lệ được sao chép nguyên bytes để tái sử dụng, không chạy lại. `manifest.json` của team vẫn giữ provenance lúc fit; `review_manifest.json` ghi rõ code reporting hiện tại, đường dẫn nguồn team, code tác giả và số lượt team fit lại bằng 0. Không thay hash fit-time bằng hash code mới.

## Machine: bằng chứng bổ sung

**Phát hiện sau lượt review ban đầu:** `machine.names` UCI liệt kê tám khoảng PRP trong bảng phân bố. Đã chạy riêng nhánh kiểm chứng có nhãn suy ra từ các khoảng nguồn, với schema 7d/6d; chưa khớp điểm paper và chưa xác nhận tác giả dùng quy tắc này. [Bằng chứng và số liệu mới](MACHINE_RECONSTRUCTION.md). Các ghi chú không dựng nhãn bên dưới mô tả lượt review ban đầu, không phủ nhận bảng phụ kiểm chứng mới.

Đã kiểm tra file UCI gốc SHA-256 `c95f0e52fb8381a14a24aa7e9f4b50f72a08639ecfd8cc619ab779919dbd448b`: 209×10 gồm Vendor, Model, sáu đặc trưng phần cứng, PRP và ERP. Vendor có 30 giá trị; Model 209; PRP 116; ERP 104. Không có cột tám lớp được cung cấp. Các số đếm này không phải quy tắc để tạo nhãn.

[Weka cpu.arff](https://github.com/Waikato/weka-3.8/blob/master/wekadocs/data/cpu.arff) mô tả numeric prediction và có sáu thuộc tính số với class numeric. [OpenML 230](https://www.openml.org/api/v1/json/data/230) xác nhận hồi quy 209 mẫu, sáu feature; [OpenML 733](https://www.openml.org/api/v1/json/data/733) mô tả rõ bản binarized: chia target theo trung bình thành P/N. Đây không phải bằng chứng cho tám lớp.

Tiếp tục tìm đúng tổ hợp 209/7/8 trong nghiên cứu và benchmark chỉ thấy paper GDPC nêu tổ hợp đó; các nguồn khác tìm được là hồi quy, hai hoặc bốn lớp, hoặc dùng số cột bao gồm target. [Nghiên cứu ordinal classification của Waikato](https://ml.cms.waikato.ac.nz/publications/2001/ordinal_tech_report.pdf) liệt kê Machine CPU 209/7 nhưng nói rõ nguồn là tập hồi quy. [UCI Mechanical Analysis](https://archive.ics.uci.edu/dataset/64/mechanical+analysis) có 209 instance nhưng cấu trúc nhiều component và class 1..6, không phù hợp 209×7×8. Không dùng dataset trùng số mẫu làm vật thay thế.

Bằng chứng HTTP/raw metadata lưu ở `machine_*.evidence.json` và `machine_raw_audit.json` trong batch mới. Kết luận giới hạn: **chưa tìm được nguồn nhãn tám lớp xác minh được**, không khẳng định nó không tồn tại. Machine tiếp tục blocked.

## Sai lệch đã kiểm chứng và giả thuyết

Có bằng chứng trực tiếp cho shape/partition khác paper, cột hằng Segment, mặc định Min–Max của perpy, output sentinel dương và các khác biệt nhìn thấy trong mã nguồn. Đây là quan sát xác minh được, chưa đồng nghĩa tách riêng đóng góp của từng khác biệt thuật toán vào sai lệch metric.

Đã chạy phép đối chứng chỉ thay cách đánh giá nhãn đã lưu: ánh xạ sentinel dương của code tác giả thành -1, không chạy lại hoặc sửa thuật toán. ACC thay đổi: Thyroid -0.027907, Ecoli -0.002976, Sobar-72 -0.263889; Zoo và Hayes-Roth bằng 0. ARI/NMI/Homogeneity thay đổi tối đa khoảng 1,11e-16 vì phép đổi tên nhóm không đổi partition. Vì vậy **đổi tên sentinel sang noise đơn thuần không giải thích được sai lệch ba metric này**. Nhãn gốc và metric gốc vẫn giữ nguyên; cột counterfactual chỉ phục vụ phân tích độ nhạy.

Các nguyên nhân như thứ tự input, điều kiện gộp lõi, lan truyền biên, fallback indexing, khởi tạo và phiên bản thư viện còn là giả thuyết về ảnh hưởng định lượng nếu chưa có thí nghiệm cô lập. Không sửa code nhóm để ép điểm gần paper. Khi code gốc hoàn tất, `author_comparison.csv` bổ sung sai lệch author↔paper và team↔author cùng hash nguồn và runtime.

## Cập nhật mà không fit lại

`benchmarks/refresh_author_comparison.py` sao chép run cũ sang snapshot mới, tính lại bảng ba nguồn và audit metric từ nhãn, giữ nhãn dự đoán nguyên bytes. `benchmarks/finish_author_review.py` chờ kết quả từng dataset rồi tự gọi refresh, log W&B offline, export session và HTML cục bộ. Nếu bước cập nhật lỗi, status JSON và log từng bước giữ nguyên để sửa/retry; không tuyên bố thành công giả.

Notebook đọc `GDPC_REUSE_ARCHIVE` khi muốn hiển thị artifacts có sẵn; nhánh này dùng CSV, không gọi model.fit. Cũng sửa các ô Markdown bị mất dấu trong snapshot trước. Không đổi GDPC/DPC/K-Means/FCM hoặc cấu hình preprocessing trong lượt review này.

Lệnh xem lại sau khi snapshot đã có:

```powershell
$env:GDPC_REUSE_ARCHIVE = 'results/experiment01_review/task06-extended-budget-20261204-final'
python -m marimo export session notebooks/01_clustering_performance.py --force-overwrite --no-continue-on-error
```

Chưa commit, push hoặc sync online. W&B tiếp tục offline, không tạo project online mới. Session/HTML cập nhật là artifacts cục bộ; chưa xác nhận preview Molab mới trên mạng.

## Dấu vết vận hành trong lượt này

Có một lỗi điều phối khi kiểm tra khả năng chạy song song: bước kiểm tra RAM đã từ chối nhưng các lệnh khởi chạy độc lập vẫn được gửi. Worker Segment19 thừa đã được kết thúc; hai worker Pendigits/Letter lỗi MemoryError ngay khi import SciPy. Không có kết quả thuật toán hợp lệ từ các lần đó và không dùng chúng để kết luận thuật toán thất bại. Log/JSON được giữ riêng ở các thư mục hậu tố `-segment19`, `-pendigits`, `-letter`; bản sao lỗi trong batch chung được chuyển vào `rejected-parallel-attempts/`. Lượt Segment chính không bị dừng và batch chính vẫn thực hiện tuần tự bốn dataset với budget mới. Pipeline đợi đủ JSON terminal hợp lệ, không coi file thiếu/dở dang là thành công.
