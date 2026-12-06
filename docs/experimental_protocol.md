# Giao thức thực nghiệm

## Phạm vi và bổ sung gỡ phụ thuộc

Theo bảng phân công `paper/TASK.xlsx`, An phụ trách DPC, notebook 01/03/04 và tích hợp; Phát phụ trách dữ liệu, GDPC, K-Means/FCM/đánh giá, notebook 02 và báo cáo. Task 06 có kết quả mới được ghi riêng với các batch cũ. An đã bàn giao và xác minh bằng chứng 03/04; hai archive này không thay thế các notebook source. Xem [EXPERIMENT01.md](EXPERIMENT01.md), [EXPERIMENT03_04.md](EXPERIMENT03_04.md), và [remaining work](REMAINING_WORK.md) để xem giới hạn và bước xuất bản còn thiếu.

## Dữ liệu và đánh giá

Cập nhật Task 06 theo yêu cầu mở rộng: Ecoli và Pendigits đúng nguồn UCI được chạy với sai khác đã công bố; Segment gộp train/test và bỏ duy nhất cột hằng đã kiểm tra. Bản `segment19` và Letter được chạy riêng dưới `supplemental_datasets`; Letter chỉ kiểm chứng giả thuyết, không thay thế Pendigits. Machine giữ blocked vì chưa có nhãn tám lớp đã xác minh. Xem [điều tra](TASK06_INVESTIGATION.md). Các ghi chú blocked trước đó cho Ecoli/Segment/Pendigits mô tả giai đoạn cũ và đã được quyết định này thay thế.

Loader giữ thứ tự, ID và target không nằm trong X. Min–max theo cột, cột hằng thành 0 là lựa chọn nhóm, chưa có bằng chứng đó là preprocessing tác giả. Mọi thuật toán dùng cùng X. Dataset blocked cần opt-in exploratory và không được báo là tái hiện chính xác. Không chia biến hồi quy Machine thành lớp; không thay Pendigits bằng Letter Recognition.

**Bổ sung điều tra Machine:** nhánh chính không tự chia PRP để lấp ô thiếu. Một nhánh độc lập đã kiểm chứng tám khoảng PRP có sẵn trong `machine.names` UCI, có số mẫu khớp bảng nguồn; không chọn quantile hoặc điều chỉnh ngưỡng theo điểm. Nhãn này được ghi là partition nguồn suy ra, chưa xác nhận là nhãn paper. Kết quả 7d/6d và metric nội tại nằm ngoài bảng chính; xem [MACHINE_RECONSTRUCTION.md](MACHINE_RECONSTRUCTION.md).

ACC dùng Hungarian một đối một trên cụm không nhiễu, mọi điểm nhiễu tính sai và mẫu số là toàn bộ n. ARI/NMI/Homogeneity dùng mọi mẫu, -1 là nhóm dự đoán riêng. NMI arithmetic. Tham chiếu 0 cho relative error null, vẫn báo absolute error.

## GDPC

Input order, first eligible group; grouping < dc. Density=size-1; threshold từ mật độ dương giảm dần tại ceil(core_ratio*n)-1. Core >= threshold, mặc định ratio .7. Mở rộng lõi theo Algorithm 2 với key-to-any-core-sample <=2dc, restart sau mỗi lần thêm. Tie dùng thứ tự tạo. Boundary <2dc, không mở rộng lõi; nhóm biên mật độ dương còn lại về tâm gần nhất, singleton còn lại là noise. Không có core thì toàn noise. Những quy tắc hòa và lựa chọn dấu bất đẳng thức này là diễn giải của nhóm.

## DPC bổ sung

Cutoff density đếm lân cận <dc, loại chính mẫu. Sắp mật độ giảm dần, hòa theo input index. Delta là khoảng cách tới mẫu đứng trước gần nhất; vì vậy mật độ bằng nhau dùng tổng thứ tự đã công bố thay cho điều kiện nghiêm ngặt. Root có delta=max distance. Tâm gồm density root, sau đó gamma=rho*delta giảm dần (hòa mật độ rồi index). Gán nhãn theo parent trong thứ tự density. Đây là chính sách đối chứng tự động của nhóm, không khẳng định chính sách tác giả GDPC. Workspace khoảng cách O(n), thời gian O(n²).

## Tham số

Experiment 01 dùng dc GDPC từ registry, ratio .7; DPC dùng cùng dc như điều kiện nhóm. Baseline biết trước số lớp; GDPC không nhận y hoặc số cụm. K-Means k-means++, n_init=10, max_iter=300, tol=1e-4, Lloyd. FCM m=2, max_iter=300, tol=1e-5. Seed 42.

Experiment 02 dùng Two Moons noise=.05, shuffle=true, seed=42, min–max, dc=.1, ratio=.7, DPC hai cụm. Đây là lựa chọn nhóm vì Figure 9 không cung cấp đủ tham số. Mỗi kích thước dùng cùng dữ liệu ở mọi lần; 1 warm-up và 5 repeat, model mới mỗi lần, thứ tự thuật toán luân phiên. Mean và sample std ddof=1, không tính warm-up. Timer chỉ fit_predict, bao gồm khoảng cách và chọn tâm tự động, loại tải/chuẩn hóa/metrics/plot/tracking. Ghi số cụm/nhiễu/ACC/ARI/NMI để nhận biết cấu hình suy biến.

## Bằng chứng và xuất bản

CSV lưu kết quả thật; JSON manifest lưu cấu hình/môi trường/fingerprint và source revision. Dòng bị chặn hoặc lỗi không có runtime giả. Figure 9 mặc định so sánh định tính; không tạo thời gian nguồn từ chiều cao cột như số chính xác. Tracking disabled mặc định, offline được phép không có tài khoản. Colab/W&B cần liên kết thực và kiểm tra truy cập công khai trước khi đánh dấu hoàn thành.
