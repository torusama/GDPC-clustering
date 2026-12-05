# Experiment 01: kết quả và phân tích

Run: `20261204T081516972606`. 16 thành công, 16 bị chặn, 0 lỗi.

Các trường hợp bị chặn giữ ô số liệu trống. Chưa tái hiện đầy đủ cả tám dataset.

## Độ phủ dữ liệu

| Dataset | Trạng thái | Giới hạn |
| --- | --- | --- |
| zoo | loaded |  |
| thyroid | loaded |  |
| ecoli | blocked | ecoli is blocked for paper reproduction: UCI lists 7 features; do not use sequence identifier as a feature without evidence. |
| machine | blocked | machine is blocked for paper reproduction: Regression dataset; original 8-class labeling is unknown. |
| hayes_roth | loaded |  |
| sobar_72 | loaded |  |
| segment | blocked | segment is blocked for paper reproduction: Verify combined splits and feature selection. |
| pendigits | blocked | pendigits is blocked for paper reproduction: UCI has 10992 samples and 10 classes. Letter Recognition matches paper counts, but is not a confirmed substitute. |

## Chênh lệch quan sát được

| Dataset | Thuật toán | Metric | Paper | Chạy lại | Sai lệch tuyệt đối | Sai lệch tương đối (%) |
| --- | --- | --- | --- | --- | --- | --- |
| thyroid | dpc | ari | 0.52063 | 0.04785 | 0.47278 | 90.809 |
| zoo | kmeans | ari | 0.42069 | 0.82842 | 0.40773 | 96.920 |
| zoo | dpc | homogeneity | 0.32649 | 0.69952 | 0.37303 | 114.254 |
| thyroid | fcm | nmi | 0.34344 | 0.66150 | 0.31806 | 92.610 |
| thyroid | dpc | nmi | 0.47818 | 0.19408 | 0.28410 | 59.413 |
| zoo | fcm | ari | 0.36469 | 0.64061 | 0.27592 | 75.659 |
| zoo | kmeans | homogeneity | 0.63305 | 0.89599 | 0.26294 | 41.535 |
| thyroid | fcm | ari | 0.44130 | 0.69267 | 0.25137 | 56.962 |
| zoo | dpc | nmi | 0.42223 | 0.66749 | 0.24526 | 58.086 |
| sobar_72 | fcm | ari | 0.26671 | 0.03709 | 0.22962 | 86.093 |
| thyroid | dpc | homogeneity | 0.40368 | 0.17543 | 0.22825 | 56.543 |
| zoo | kmeans | nmi | 0.64396 | 0.87147 | 0.22751 | 35.330 |

## Cách giải thích

- Min–max theo cột là lựa chọn nhóm; paper chưa công bố đủ preprocessing để xác nhận tương đương.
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
