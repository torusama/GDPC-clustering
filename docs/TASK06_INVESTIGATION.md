# Task 06 — Điều tra dữ liệu và đối chiếu mã tác giả

**Cập nhật review:** đã có 7 lượt tác giả thành công, gồm Segment/Segment19. Pendigits/Letter để chạy sau theo yêu cầu; Machine blocked. Những ghi chú 90 giây bên dưới chỉ mô tả lần kiểm tra trước. Bằng chứng hiện hành, kiểm tra metric-only và báo cáo từ nhãn đã lưu ở [TASK06_TIMEOUT_REVIEW.md](TASK06_TIMEOUT_REVIEW.md).

Tài liệu này bổ sung cho [Experiment 01](EXPERIMENT01.md), dựa trên yêu cầu mở rộng Task 06 ngày 04/12/2026. Không thay GDPC/DPC/K-Means/FCM bằng implementation công khai. Mã tác giả chỉ chạy trong môi trường kiểm chứng riêng.

## Ecoli: chạy đúng nguồn, ghi sai khác số chiều

[UCI Ecoli](https://archive.ics.uci.edu/dataset/39/ecoli) liệt kê Sequence là ID, bảy đặc trưng số và target class. Loader [ClustPy](https://clustpy.readthedocs.io/en/latest/_modules/clustpy/data/real_uci_data.html) cũng mô tả 336×7 và bỏ cột đầu/cuối khỏi X. Nghiên cứu [Multiple Subspace Selection for Hierarchical Clustering](https://edoc.ub.uni-muenchen.de/17598/1/He_Xiao.pdf) liệt kê Ecoli 336 mẫu, bảy chiều, tám lớp trong Bảng 4.1.

Đã tải đủ 336 dòng, giữ tám lớp và bảy thuộc tính `mcg, gvh, lip, chg, aac, alm1, alm2`, không có mẫu trùng đặc trưng. ID không được mã hóa thành số; target chỉ dùng để đánh giá. dc GDPC .093, DPC dùng cùng dc theo giao thức nhóm.

Paper ghi tám chiều có thể do cách đếm cột hoặc lỗi mô tả, nhưng chưa có bằng chứng xác định nguyên nhân. Trạng thái nguồn `verified`, tương thích paper `reproduction_with_deviation`. Bảng so sánh mang ý nghĩa tham khảo; không đo được riêng tác động của một “chiều thứ tám” chưa biết là gì.

## Segment: hai partition và thuộc tính hằng

Nguồn [UCI Image Segmentation](https://archive.ics.uci.edu/dataset/50/image+segmentation) có `segmentation.data` và `segmentation.test`; đã tải cả hai. Kiểm tra schema 19 cột theo header, số dòng train=210/test=2100, không thiếu dữ liệu. Gộp **train rồi test**, giữ nguyên thứ tự trong mỗi file, không shuffle hoặc lọc mẫu.

Đã đo trên 2.310 dòng: `region-pixel-count` có đúng một giá trị 9, min=max=9, variance=0. Có 224 hàng trùng đặc trưng; giữ tất cả. [Clusterer Ensemble, Zhou và Tang](https://cs.nju.edu.cn/zhouzh/zhouzh.files/publication/kbs06.pdf) mô tả loại một thuộc tính hằng của Image Segmentation và dùng kích thước 2.310×18. Đây là cơ sở độc lập với điểm số để bỏ cột hằng, nhưng chưa chứng minh đó là preprocessing tác giả GDPC đã dùng.

Hai nhánh được định nghĩa trước khi đánh giá: `segment` bỏ đúng cột hằng, 18 chiều; `segment19` giữ cả 19 chiều. Sau min–max, cột hằng trở thành 0 nên về toán học nó đóng góp 0 vào khoảng cách Euclid. Thực nghiệm sẽ kiểm tra nhãn/điểm thực tế của cả bốn thuật toán; không lựa chọn nhánh dựa vào mức gần paper. Trạng thái `segment=shape_matched`, `segment19=reproduction_with_deviation` và là khảo sát bổ sung.

## Pendigits và Letter: hai danh tính độc lập

[UCI Pendigits](https://archive.ics.uci.edu/dataset/81/pen+based+recognition+of+handwritten+digits) có train 7.494 và test 3.498 mẫu. Đã gộp thành 10.992×16, 10 lớp, giữ mọi dòng và thứ tự train rồi test; không có mẫu trùng đặc trưng. Trạng thái `reproduction_with_deviation`, vì khác 20.000/26 trong Bảng 5. Tên trong bảng vẫn là Pendigits.

[UCI Letter Recognition](https://archive.ics.uci.edu/dataset/59/letter+recognition) có 20.000×16 và 26 chữ cái. Đã tải đủ dữ liệu, target là cột đầu; có 1.332 hàng trùng đặc trưng và không loại bỏ. Đây là nhánh `letter`, trạng thái `hypothesis_validation`, đối chiếu tham khảo với hàng Pendigits của paper nhưng không đổi tên thành Pendigits. dc GDPC và DPC .15 ở cả hai nhánh. Các tài liệu benchmark khác có thể dùng riêng train của Pendigits; điều đó không giải thích được 20.000/26. Chưa tìm được dữ liệu real-world trong lịch sử repo tác giả để chứng minh giả thuyết ghi nhầm tên.

Kiểm tra tài nguyên trước chạy cho thấy máy có tổng khoảng 7,34 GiB RAM, RAM trống dao động khoảng 0,7–0,9 GiB. Riêng ma trận float64 n² cần khoảng 0,90 GiB với 10.992 mẫu và 2,98 GiB với 20.000 mẫu, chưa tính bộ nhớ phụ. Giữ DPC `rowwise`, khoảng cách chính xác, không ma trận đầy đủ hoặc lấy mẫu con. Manifest lưu RAM trống trước từng fit và kích thước lý thuyết ma trận đầy đủ. Không báo con số peak RAM chưa đo.

## Machine: đã tìm, chưa có nhãn tám lớp đáng tin cậy

**Phát hiện bổ sung:** `machine.names` có đúng tám khoảng PRP được UCI liệt kê trong bảng phân bố. Đã dùng các khoảng này để chạy riêng một giả thuyết 209×7×8 và đối chứng 6d, gồm code nhóm và hàm tác giả. Đây là partition nguồn có cơ sở nhưng chưa được paper xác nhận; kết quả chưa khớp Bảng 6. [Quy tắc, số liệu và kết luận](MACHINE_RECONSTRUCTION.md). Các ghi chú chưa dựng nhãn bên dưới mô tả giai đoạn điều tra trước phát hiện này.

- [UCI Computer Hardware](https://archive.ics.uci.edu/dataset/29/computer+hardware) là dữ liệu hiệu năng CPU dạng hồi quy; không cung cấp nhãn tám lớp.
- Truy vấn [OpenML machine_cpu](https://www.openml.org/api/v1/json/data/list/data_name/machine_cpu) tìm được dataset 230 (209 mẫu, bảy cột tính cả target, không có lớp phân loại) và 733 (209 mẫu, sáu thuộc tính số và target hai lớp). Không phải 209×7×8 như mô tả paper. Bản metadata API đã được lưu trong evidence JSON.
- [KEEL machineCPU](https://sci2s.ugr.es/keel/dataset.php?cod=82) ghi sáu feature, 209 mẫu và target PRP hồi quy. Một nghiên cứu [Reduced Clustering Method Based on the Inversion Formula Density Estimation](https://www.mdpi.com/2227-7390/11/3/661) dùng CPU sáu chiều, bốn lớp; cũng không xác minh được nhãn tám lớp của paper GDPC.
- Đã tìm trên Kaggle và Hugging Face: thấy tài nguyên liên quan Computer Hardware hoặc hồi quy machine_cpu, chưa xác minh được phiên bản đúng tám lớp có nguồn gốc/quy tắc nhãn. Truy vấn HF `machine_cpu` trả danh sách rỗng trong lần kiểm tra API. Kết quả tìm kiếm hạn chế không phải bằng chứng không tồn tại phiên bản khác.
- Lịch sử repo, fork và issue tác giả cũng không cung cấp nhãn tám lớp.

Giữ `machine=blocked` cho Bảng 6; không phân khoảng PRP/ERP tùy ý. Chưa thực hiện nhánh metric nội tại không nhãn (đó là phần tùy chọn), nên không đưa Silhouette/DB/CH giả vào bảng chính.

## Repository và perpy

Đã kiểm tra [repo tác giả](https://github.com/yongbiaoLi/GDPC), pin commit `28b118fdb85e9f72782cf83669fba4602bfd5020`. Tám cây commit được kiểm tra chỉ chứa bảy tên file: GDPC_release.py, README.md, GDPC.pdf và bốn bộ synthetic. API fork trả 0 fork; hai issue công khai hỏi về perpy và kết quả gom một cụm, chưa tìm thấy dữ liệu/nhãn real-world. Không kết luận dữ liệu chưa từng có ở ngoài repo.

[PyPI perpy](https://pypi.org/project/perpy/) có phiên bản 0.1.14 phát hành 23/06/2021, là bản mới nhất tìm thấy trước ngày công bố paper 11/01/2022; 0.2.7 phát hành 27/04/2022. Đã tải và kiểm tra cả hai source archive, SHA-256 khớp metadata PyPI. Không biết chính xác tác giả đã dùng bản nào. Thí nghiệm code gốc chọn 0.1.14 trong `tmp/task06-author-env`, không cài vào môi trường thuật toán chính. NumPy/sklearn hiện tại vẫn là bản trên máy, không khẳng định phục hồi toàn bộ môi trường năm 2022.

`perpy.load(path, col_labels, scaling=True)` mặc định MinMaxScaler; col_labels=0 lấy cột đầu, giá trị khác lấy cột cuối. Hàm nhập file tương tác và dùng đường dẫn Windows. Đã chạy probe thực tế với cột hằng: ma trận chuẩn hóa khớp hàm min–max nhóm, max absolute difference=0. `dist` dùng Euclid; ARI/NMI/Homogeneity gọi sklearn. ACC perpy là accuracy_score không ghép nhãn, khác ACC Hungarian của nhóm. Bảng ba nguồn dùng Hungarian chung để so sánh nhãn, còn ba metric perpy gốc được lưu riêng trong JSON để đối chiếu.

## Khác biệt code gốc và implementation nhóm

| Bước | Code tác giả đã kiểm tra | Implementation nhóm |
| --- | --- | --- |
| Grouping | Điểm đầu đại diện, chọn nhóm thỏa `<dc` đầu tiên | Cùng chính sách; cách tính số học/vector hóa có thể có sai số ở biên |
| Density/threshold | size-1; lọc zero; vị trí ceil(.7*m)-1 | Cùng công thức; nhóm có xử lý trường hợp không có mật độ dương |
| Sắp nhóm | np.argsort(-rho), không chỉ định stable | Hòa theo chỉ số tạo nhóm được ghi rõ |
| Mở rộng lõi | Vừa duyệt vừa xóa phần tử core, có thể tiếp tục trong cùng lượt | Restart sau mỗi lần gộp theo diễn giải Algorithm 2 |
| Gán biên | Tìm mẫu theo thứ tự input, điều kiện <=2dc | Tìm vùng lõi theo thứ tự cụm, điều kiện <2dc |
| Lan truyền biên | `temp_r` và `r` cùng một list; điểm vừa gán có thể làm điểm nối cho nhóm sau | Không mở rộng tập lõi qua nhóm biên |
| Fallback | Chỉ gán điểm đầu nhóm; truy cập r[nest_c] với nest_c là vị trí trong danh sách tâm | Nhóm biên mật độ dương về tâm gần nhất và gán toàn nhóm |
| Noise | Khởi tạo điểm chưa gán bằng len(c); code này không phát nhãn -1 | Singleton biên không tới lõi giữ -1 theo diễn giải paper |

Những khác biệt này quan sát được từ code, không tự động chứng minh nguyên nhân cụ thể của mọi chênh lệch điểm. Không sửa GDPC nhóm để tái tạo hành vi truy cập chỉ số hoặc lan truyền biên của bản gốc.

Kiểm tra nhãn xuất ra từ năm lượt code gốc đã đo cho thấy thêm một khác biệt cụ thể: Thyroid còn 11 mẫu mang sentinel bằng số tâm (5), Ecoli còn 13 mẫu mang sentinel 3, Hayes-Roth còn 4 mẫu mang sentinel 27, Sobar-72 còn 25 mẫu mang sentinel 3. Những giá trị dương này làm metric nhìn chúng như một cụm phụ; không được tự đổi thành -1 rồi gọi đó là output nguyên bản. Zoo không còn sentinel. Bằng chứng nằm trong `author_label_diagnostics.json`, được tính từ nhãn code gốc đã lưu.

## Cách chạy đối chiếu code gốc

[Adapter](../benchmarks/author_reference.py) chỉ nạp X đã xác minh, import file gốc bằng importlib rồi gọi grouping/density/clustering; không sửa mã gốc, không chạy block main có đường dẫn hardcoded. Chỉ chuyển nhãn thành vector integer để dùng metric chung. Đây là **hàm gốc + adapter I/O**, không phải chạy end-to-end nguyên trạng script tác giả. File gốc giữ ở thư mục tmp, SHA-256 và URL commit lưu trong từng kết quả; không trộn vào src/gdpc.py.

Các lượt gốc giới hạn 90 giây mỗi subprocess. Lượt timeout bị kết thúc và không có điểm số dở dang; đây là giới hạn thời gian kiểm chứng, không phải khẳng định mã gốc không thể hoàn tất nếu chạy lâu hơn. Có năm lượt thành công trên Zoo, Thyroid, Ecoli, Hayes-Roth và Sobar-72; bốn lượt timeout trên Segment, Segment19, Pendigits, Letter. Machine giữ blocked.

Kết quả và bằng chứng: `results/author_reference/task06-20261204/`. `research_evidence.json` ghi lịch sử, package hash, OpenML và kiểm tra HTTP Molab. `perpy_probe.json` ghi phép kiểm tra min–max thật. Các file `<dataset>.json` lưu nhãn gốc, metric chung, metric perpy, trạng thái và môi trường. Bảng `author_comparison.csv` trong run chính chỉ ghép khi dataset fingerprint khớp; khác fingerprint sẽ để trống điểm code gốc.

## Molab và W&B — cập nhật 06/12/2026

Notebook 01/02 và session outputs đã export cục bộ, không có lỗi runtime trong export và không chứa đường dẫn `/Users/Mac/`. [Tài liệu Marimo](https://docs.marimo.io/guides/publishing/github/) cho biết session JSON cạnh notebook được dùng để hiển thị static preview; ngoại lệ `.gitignore` chỉ cho phép session 01–04.

Nhánh `feat/implement-phat-assigned-work` đã được push. [Preview 01](https://molab.marimo.io/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.py) và [preview 02](https://molab.marimo.io/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.py) public, hiển thị session outputs. Molab đăng ký tài khoản mới hiện qua waitlist; hosted Run All chưa xác nhận. Không thay đổi trạng thái/link 03/04.

W&B project đã xác nhận là [`datamining-gdpc/gdpc-reproduction`](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). Online 01/02 có run link trong [experiment index](experiments.md); run cuối 01 và 03/04 đang offline. API authenticated đọc được project; anonymous access trả HTTP 403. Không commit `.env` hay gửi API key vào chat.
