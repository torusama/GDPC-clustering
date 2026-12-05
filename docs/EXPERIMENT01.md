# Experiment 01 — Kết quả và bàn giao Task 06

**Trạng thái 05/12/2026:** 36 lượt thuật toán nhóm thành công, bốn lượt Machine trong bảng chính bị chặn vì chưa xác minh được nhãn paper. Hàm tác giả đã thành công trên bảy dataset; hai lượt Pendigits và Letter trên Kaggle hết giới hạn lần lượt 4 và 8 giờ trong bước clustering. Hết giờ không chứng minh chúng không thể hoàn thành nếu được chạy lâu hơn. Kết quả của nhóm trên hai dataset vẫn có đủ. Xem [báo cáo hiện hành](../results/experiment01_review/task06-kaggle-20261204-final/report.html), [bảng ba nguồn](../results/experiment01_review/task06-kaggle-20261204-final/author_comparison.csv) và [bằng chứng Kaggle](KAGGLE_RUNS.md).

Đã hoàn thiện phần cài đặt/chạy cục bộ theo yêu cầu mở rộng Task 06. **36 lượt thành công, 0 lỗi, 4 lượt Machine bị chặn**. Không commit/push hoặc đồng bộ lên mạng. Kết quả trước đó giữ nguyên trong `results/experiment01/` và các thư mục run riêng.

Run cuối: **20261204T085555358899**, ngày 04/12/2026, W&B offline **8xdyq1qu**.

## Mở kết quả

- [Báo cáo HTML hiện hành, có timeout Kaggle và phụ lục Machine PRP](../results/experiment01_review/task06-kaggle-20261204-final/report.html)
- [Machine: nguồn tám khoảng PRP, kết quả hai schema và giới hạn](MACHINE_RECONSTRUCTION.md)
- [Báo cáo snapshot gốc của 36 lượt nhóm](../results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899/report.html)
- [Notebook Marimo](../notebooks/01_clustering_performance.py)
- [28 lượt chính và 4 lượt bị chặn](../results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899/main_results.csv)
- [8 lượt bổ sung: Segment19 và Letter](../results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899/supplemental_results.csv)
- [Bảng điểm paper/chạy lại/sai lệch](../results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899/table6_comparison.csv)
- [Ba nguồn: paper / chạy code tác giả / code nhóm](../results/experiment01_review/task06-kaggle-20261204-final/author_comparison.csv)
- [Kiểm tra dữ liệu và provenance](../results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899/dataset_audit.csv)
- [Phân tích tự sinh từ kết quả đo](../results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899/analysis.md)
- [Bằng chứng xác minh cuối](../results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899/validation.json)
- [Điều tra nguồn dữ liệu và mã tác giả](TASK06_INVESTIGATION.md)

## Dữ liệu đã xử lý

| Dataset | Ma trận thực tế | Trạng thái tương thích paper | Kết quả |
| --- | --- | --- | --- |
| Zoo | 101×16, 7 lớp | shape_matched | 4 lượt đạt |
| New Thyroid | 215×5, 3 lớp | shape_matched | 4 lượt đạt |
| Ecoli | 336×7, 8 lớp | reproduction_with_deviation | 4 lượt đạt; bỏ Sequence Name, không thêm chiều giả |
| Machine | Chưa có nhãn 8 lớp đã xác minh | blocked | 4 lượt giữ trống điểm/runtime |
| Hayes-Roth | 132×4, 3 lớp | shape_matched | 4 lượt đạt |
| Sobar-72 | 72×19, 2 lớp | shape_matched | 4 lượt đạt |
| Segment | 2310×18, 7 lớp | shape_matched | 4 lượt đạt; train+test, bỏ đúng cột hằng |
| Pendigits | 10992×16, 10 lớp | reproduction_with_deviation | 4 lượt đạt; đầy đủ train+test |
| Segment19 | 2310×19, 7 lớp | khảo sát độ nhạy | 4 lượt đạt; nhãn giống hoàn toàn Segment18 ở cả bốn thuật toán |
| Letter Recognition | 20000×16, 26 lớp | hypothesis_validation | 4 lượt đạt; danh tính riêng, không đổi tên thành Pendigits |

`verified` xác nhận nguồn, không xác nhận đã phục hồi đúng preprocessing của tác giả. `shape_matched` chỉ có nghĩa kích thước khớp Bảng 5. Mọi phép đối chiếu với Bảng 6 đều ghi giới hạn, không gọi là tái hiện chính xác toàn bộ điều kiện tác giả.

UCI Segment: 210 train + 2100 test, header/schema đúng, region-pixel-count chỉ có giá trị 9, min=max=9, variance=0. Cả hai phiên bản giữ 224 hàng trùng đặc trưng. Letter giữ 1332 hàng trùng đặc trưng; không loại hàng để cải thiện điểm. Không thay ID/target thành feature. Nguồn, SHA-256 từng file, partition, thứ tự, cột giữ/bỏ, chuẩn hóa và fingerprint nằm trong manifest.

Machine chưa có nhãn tám lớp đã xác nhận đúng như paper. Nhóm đã kiểm chứng riêng tám khoảng PRP có sẵn trong metadata UCI với hai schema 6d/7d. Đây là giả thuyết được đánh dấu rõ và không thay ô bị chặn trong bảng chính; xem [phân tích Machine](MACHINE_RECONSTRUCTION.md).

## Kết quả GDPC mới so với paper

| Dataset | ARI nhóm | ARI paper | NMI nhóm | NMI paper | Homogeneity nhóm | Homogeneity paper |
| --- | --- | --- | --- | --- | --- | --- |
| Ecoli 7 chiều | .581707 | .63227 | .548130 | .60598 | .534293 | .53881 |
| Segment 18 chiều | .419802 | .43038 | .617191 | .58043 | .792162 | .75747 |
| Pendigits UCI | .425003 | .50352 | .665643 | .60201 | .719019 | .69527 |
| Letter (giả thuyết) | .000924 | .50352* | .089808 | .60201* | .051324 | .69527* |

Dấu * là tham chiếu hàng **Pendigits** trong paper, không phải kết quả paper cho Letter. Kết quả Letter không củng cố giả thuyết nhầm tên; cũng không đủ để bác bỏ tuyệt đối vì chưa phục hồi toàn bộ điều kiện tác giả. Không chọn dataset hoặc preprocessing theo mức gần metric.

Số cụm/nhiễu GDPC: Ecoli 4/81, Segment 96/301, Pendigits 126/3180, Letter 64/441. Đọc số cụm và nhiễu cùng ACC/ARI/NMI/Homogeneity; không ép GDPC về số lớp. Homogeneity cao có thể đi kèm phân mảnh cụm.

ACC Hungarian là chỉ số bổ sung, paper không có tham chiếu ACC. Sai lệch tương đối dùng trị tuyệt đối mẫu số; paper bằng 0 để trống tỷ lệ và giữ sai lệch tuyệt đối. NMI Ecoli/FCM in `054486` vẫn giữ giá trị nguồn mơ hồ, không đoán dấu thập phân. FCM của nhóm cho NMI .544867, nhưng sự gần nhau này không đủ để tự sửa số paper.

## Đối chiếu code tác giả

Mã gốc ở commit `28b118fdb85e9f72782cf83669fba4602bfd5020` được tải nguyên bytes, pin SHA-256. [Adapter](../benchmarks/author_reference.py) chỉ bỏ giao diện nhập file tương tác, truyền X đã xác minh vào các hàm gốc, không sửa thuật toán. Chạy trong `tmp/task06-author-env` với perpy 0.1.14. Đây là **hàm gốc + adapter I/O**, không phải end-to-end main nguyên trạng hoặc môi trường năm 2022 được phục hồi hoàn toàn.

- Bảy lượt thành công: Zoo, Thyroid, Ecoli, Hayes-Roth, Sobar-72, Segment và Segment19. Lưu đầy đủ nhãn, metric, nguồn code và môi trường.
- Pendigits và Letter đã chạy lại riêng trên Kaggle nhưng hết budget 4 và 8 giờ; không có metric tác giả dở dang. Lượt timeout 90 giây cũ chỉ là lịch sử.
- Machine blocked vì nhãn chưa xác minh.
- Kiểm tra độc lập ARI/NMI/Homogeneity từ nhãn gốc khớp metric perpy. ACC so sánh dùng Hungarian chung; ACC perpy trực tiếp không tương đương.
- perpy 0.1.14 và 0.2.7 đều mặc định Min–Max; probe thực tế có cột hằng cho kết quả giống chuẩn hóa nhóm. Không còn chỉ suy đoán Min–Max hoàn toàn không có căn cứ từ code.
- Code gốc có thứ tự hòa, duyệt lõi, điều kiện gán biên, alias list và fallback khác nhóm. Có mẫu giữ sentinel dương và bị tính như cụm phụ; nhãn gốc được giữ nguyên. Chi tiết và số mẫu ở [điều tra](TASK06_INVESTIGATION.md).

Bằng chứng gốc lưu tại `results/author_reference/task06-20261204/`, bảng ba nguồn chỉ ghép khi fingerprint khớp.

## Hiệu năng và tính tương đương

DPC giữ mode rowwise chính xác; không cấp phát ma trận n². Ma trận đầy đủ riêng cho Pendigits ~0,90 GiB, Letter ~2,98 GiB. Máy 7,34 GiB tổng RAM, lúc kiểm tra còn ~0,7–0,9 GiB trống. Không lấy mẫu con và không báo peak memory chưa đo.

Lượt đầu implementation GDPC cũ đang xử lý Letter sau 852,91 giây đã được dừng để áp dụng batching khoảng cách tương đương. 32 file dự đoán dở dang, lý do dừng và run offline cũ được giữ nguyên. Cải tiến chỉ tính một hàng khoảng cách tới các mẫu lõi đã gán rồi chọn nhãn cụm nhỏ nhất đủ điều kiện, thay vòng lặp gọi cdist cho từng cụm. Vẫn chọn nhóm còn lại đầu tiên đủ điều kiện, restart khi gộp, dùng <=2dc cho lõi, <2dc cho biên. Không thêm lan truyền biên hoặc đổi công thức.

Đã so với bản GDPC trước tối ưu trên **54 trường hợp nhỏ và tám bộ đầy đủ**: nhãn, tâm và metadata giống hệt. Bằng chứng hash hai bản và kết quả ở `gdpc_optimization_validation.json`; tests thêm bảo vệ chọn cụm đầu tiên và dấu biên. Lượt cuối ghi runtime thật: GDPC Pendigits 13,274 giây, GDPC Letter 83,147 giây; DPC Pendigits 1,666 giây và Letter 5,693 giây. Đây là thông tin của lần chạy chất lượng trên máy hiện tại, không thay benchmark năm repeats hoặc runtime máy tác giả.

## Tái lập cục bộ

Chạy từ root repository, dùng môi trường có `requirements.txt`:

```powershell
$env:PYTHONPATH = (Get-Location).Path
$env:WANDB_MODE = 'offline'
python -m marimo edit notebooks/01_clustering_performance.py
```

Chọn Run All. Mặc định notebook đọc archive kết quả cuối và không fit lại. Có thể chạy không cần mở editor và lưu outputs cho preview:

```powershell
python -m marimo export session notebooks/01_clustering_performance.py --force-overwrite --no-continue-on-error
```

Để fit lại, xóa `GDPC_REUSE_ARCHIVE` nếu đang đặt rồi đặt `$env:GDPC_RUN_EXPERIMENT = '1'` trước Run All. Lượt mới tạo thư mục riêng dưới `results/experiment01/` hoặc dùng `GDPC_RESULTS_DIR` nếu chỉ định. Để xem archive khác, đặt `GDPC_REUSE_ARCHIVE` bằng đường dẫn archive; lựa chọn này được ưu tiên và không fit lại.

Tạo HTML từ artifacts đã đo, không chạy lại thuật toán:

```powershell
python -m benchmarks.export_performance_report results/experiment01_review/task06-kaggle-20261204-final
python -m pytest -q
```

Môi trường kiểm tra: `tmp/task04-env/Scripts/python.exe` cho Marimo .26.1/W&B .31.3; code gốc dùng interpreter riêng `tmp/task06-author-env/Scripts/python.exe`. Raw cache có SHA-256. Lượt tải đầu cần bộ CA cập nhật qua SSL_CERT_FILE; không tắt xác minh TLS. Dependency perpy chỉ nằm trong môi trường đối chiếu, không thêm vào requirements thuật toán chính.

## Xác minh và phần chưa hoàn tất

### Chuẩn bị W&B để điền sau

Ba run Experiment 01 đã có offline: lượt nhóm `8xdyq1qu`, review ba nguồn `a9rqkvre`, và giả thuyết Machine `qou6ftai`. Chưa có tài khoản đăng nhập hoặc tên project chung trên máy. Khi nhóm đã có link dạng `https://wandb.ai/<entity>/<project>`, mở PowerShell tại root repo:

```powershell
# đăng nhập bằng hướng dẫn trên màn hình; không ghi API key vào code hay chat
& 'tmp/task04-env/Scripts/python.exe' -m wandb login

# thay ten-nhom và ten-project bằng hai phần tương ứng của link W&B
# lần đầu chỉ xem ba run và đích, chưa tải lên
& 'benchmarks/sync_experiment01.ps1' -Entity 'ten-nhom' -Project 'ten-project'

# sau khi kiểm tra đúng đích, đồng bộ ba run đã có
& 'benchmarks/sync_experiment01.ps1' -Entity 'ten-nhom' -Project 'ten-project' -Execute
```

Script kiểm tra project đã tồn tại và tài khoản có quyền đọc trước khi sync, không tự tạo project. Giữ các thư mục offline ở `tmp/` và `results/` cho đến khi sync thành công; script chỉ gửi các run Experiment 01. Sau sync, kiểm tra quyền công khai, nội dung các run rồi điền link project và từng run vào README. Preview Molab cần đẩy notebook, source, archive và session liên quan lên đúng branch rồi mở lại link để kiểm tra bảng/hình. Bản local hiện chưa được xuất bản.

- Bộ test và session Run All được kiểm tra lại cho phiên bản hiện tại; kết quả kiểm tra mới nhất xem [bằng chứng bàn giao](../results/experiment01_review/task06-kaggle-20261204-final/validation_handoff.json).
- Tính lại bốn metric từ đủ **36 file nhãn**: khớp CSV trong 1e-12; fingerprints và source hashes khớp.
- Session Marimo đã thực thi xong, chứa run cuối, bảng/hình và không có lỗi runtime. Session file chỉ notebook 01 được ngoại lệ trong .gitignore để chuẩn bị push sau.
- Báo cáo HTML và hai hình đã mở/render và kiểm tra trực tiếp. Ảnh/biểu đồ do nhóm sinh từ số đo thật; không sao chép paper.
- Experiment 02 smoke vẫn đạt bốn lượt đo; Iris loader/DPC interface vẫn chạy. Không sửa notebook 02/03/04 hoặc ghi đè kết quả trước.
- W&B offline run **8xdyq1qu**, ở `tmp/task06-extension-tracking/wandb/offline-run-20261204_155559-8xdyq1qu`. Chưa biết entity/project chung chính xác; không tạo project online mới và không sync. Không có API key trong source/chat.
- Khi đã có entity/project chung, lệnh chuẩn bị để người dùng tự chạy là `wandb sync --entity <entity_chung> --project <project_chung> tmp/task06-extension-tracking/wandb/offline-run-20261204_155559-8xdyq1qu`. Hai cờ override đã được kiểm tra trong `wandb sync --help`; chưa thực thi lệnh sync.
- Molab link người dùng cung cấp trả HTTP 200, nhưng outputs mới chưa push nên chưa xác nhận trên preview. [Hướng dẫn Marimo](https://docs.marimo.io/guides/publishing/github/) yêu cầu session JSON cạnh notebook để hiển thị outputs tĩnh; đã chuẩn bị `notebooks/__marimo__/session/01_clustering_performance.py.json`. Người dùng tự push khi sẵn sàng, sau đó cần kiểm tra lại link thực tế.

Đã có code, dữ liệu đủ điều kiện, bảng ba nguồn, nhãn, hình, offline tracking, provenance, session, HTML và test. Machine chưa xác nhận nhãn paper; code tác giả trên Pendigits/Letter hết budget Kaggle. W&B chưa online và Molab chưa xác minh preview mới sau push. Không đánh dấu các mục này đã hoàn thành.

## File thay đổi trong lượt mở rộng này

| File | Thay đổi |
| --- | --- |
| `src/data.py` | Cache từng partition, schema/count, gộp train/test, Letter target đầu, Ecoli ID, cột hằng, provenance và trạng thái |
| `configs/datasets.json`, `configs/experiments.json` | Shape thực tế, sai khác, hai nhánh bổ sung và đường dẫn đối chiếu code tác giả |
| `src/gdpc.py` | Batching khoảng cách tương đương đã kiểm tra, không thay quy tắc cụm/biên |
| `src/experiment_workflows.py`, `src/performance.py` | Scope chính/bổ sung, tham chiếu chéo có danh tính, ba nguồn, RAM và log fit |
| `notebooks/01_clustering_performance.py` | Điều tra dữ liệu, preprocessing, ba nguồn, nhánh giả thuyết, giới hạn và outputs đã chạy |
| `benchmarks/author_reference.py` | Adapter I/O cho hàm tác giả nguyên bản, interpreter riêng |
| `benchmarks/export_performance_report.py` | HTML độc lập từ artifacts đã đo, không fit lại |
| `tests/test_data_partitions.py`, `tests/test_performance.py`, `tests/test_gdpc_batching.py`, `tests/test_base.py` | Gộp/schema/count/cache/ID/nhãn, trạng thái, fingerprint code gốc, nhãn giả thuyết và quy tắc batching |
| `.gitignore`, `.env.example` | Ngoại lệ đúng session notebook 01; cấu hình sync project chung |
| `notebooks/__marimo__/session/01_clustering_performance.py.json` | Snapshot thực thi chứa bảng và hình, chuẩn bị preview sau khi người dùng push |
| `README.md`, `data/README.md`, `docs/README.md`, `docs/experiments.md`, `docs/EXPERIMENT_RESULTS.md`, `docs/experimental_protocol.md`, `docs/EXPERIMENT01.md`, `docs/TASK06_INVESTIGATION.md` | Trạng thái mới, bằng chứng, đường dẫn và giới hạn, giữ snapshot cũ rõ ràng |
| `results/author_reference/`, `results/experiment01_extension/` | Nhãn/kết quả/bằng chứng mới, run dở dang được lưu riêng, không xóa hoặc ghi đè các run cũ |
