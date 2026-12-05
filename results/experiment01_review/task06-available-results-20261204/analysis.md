# Experiment 01: kết quả và phân tích

Run: `20261204T085555358899`. 36 thành công, 4 bị chặn, 0 lỗi.

Các trường hợp bị chặn giữ ô số liệu trống. Chưa tái hiện đầy đủ cả tám dataset.

## Độ phủ dữ liệu

| Dataset | Trạng thái | Giới hạn |
| --- | --- | --- |
| zoo | loaded |  |
| thyroid | loaded |  |
| ecoli | loaded |  |
| machine | blocked | machine is blocked for paper reproduction: Regression dataset; original 8-class labeling is unknown. |
| hayes_roth | loaded |  |
| sobar_72 | loaded |  |
| segment | loaded |  |
| pendigits | loaded |  |
| segment19 | loaded |  |
| letter | loaded |  |

## Chênh lệch quan sát được

| Dataset | Thuật toán | Metric | Paper | Chạy lại | Sai lệch tuyệt đối | Sai lệch tương đối (%) |
| --- | --- | --- | --- | --- | --- | --- |
| letter | gdpc | homogeneity | 0.69527 | 0.05132 | 0.64395 | 92.618 |
| letter | fcm | nmi | 0.57868 | 0.01251 | 0.56617 | 97.838 |
| letter | fcm | homogeneity | 0.53033 | 0.00878 | 0.52155 | 98.344 |
| letter | gdpc | nmi | 0.60201 | 0.08981 | 0.51220 | 85.082 |
| letter | gdpc | ari | 0.50352 | 0.00092 | 0.50260 | 99.816 |
| thyroid | dpc | ari | 0.52063 | 0.04785 | 0.47278 | 90.809 |
| letter | fcm | ari | 0.43647 | 0.00302 | 0.43345 | 99.308 |
| letter | dpc | ari | 0.55422 | 0.13673 | 0.41749 | 75.329 |
| zoo | kmeans | ari | 0.42069 | 0.82842 | 0.40773 | 96.920 |
| zoo | dpc | homogeneity | 0.32649 | 0.69952 | 0.37303 | 114.254 |
| thyroid | fcm | nmi | 0.34344 | 0.66150 | 0.31806 | 92.610 |
| letter | dpc | homogeneity | 0.69383 | 0.40146 | 0.29237 | 42.139 |

## Cách giải thích

- perpy 0.1.14/0.2.7 có Min–Max mặc định; chưa xác nhận toàn bộ file và preprocessing tác giả dùng cho Bảng 6.
- DPC biết trước số lớp, dùng dc của GDPC theo giao thức nhóm và chọn root rồi gamma; paper không công bố cùng quy tắc tâm này.
- GDPC không được ép số cụm về số lớp. Xem n_clusters và n_noise cùng metric; thứ tự mẫu và quy tắc hòa có thể ảnh hưởng kết quả.
- K-Means/FCM dùng seed 42 và tham số đã ghi. Khởi tạo, số lần khởi tạo và điều kiện hội tụ của tác giả chưa được xác nhận.
- ACC dùng Hungarian và tính điểm nhiễu là sai. ARI/NMI/Homogeneity giữ toàn bộ mẫu, coi -1 là một nhóm dự đoán riêng.
- Đây là các nguyên nhân khả dĩ, chưa phải bằng chứng thực nghiệm tách riêng ảnh hưởng từng nguyên nhân. Không dò dc hoặc seed bằng nhãn thật.
- ACC chỉ là độ đo bổ sung, không có số tác giả để tính sai lệch. Tham chiếu bằng 0 chỉ có sai lệch tuyệt đối.
- NMI Ecoli/FCM in thành 054486 trong PDF: giữ raw text, không đoán thành 0.54486.
- W&B offline là bản ghi cục bộ; chưa có URL W&B/Molab công khai. Không coi export HTML là đã xuất bản.

Mỗi lần fit lưu nhãn, tâm và metadata; manifest ghi cấu hình, nguồn dữ liệu, fingerprint, môi trường và hash code.
Runtime chỉ bao quanh fit_predict; không dùng thời gian bảng này làm phép tái hiện Bảng 7 hoặc Hình 9.
