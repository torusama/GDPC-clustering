# Experiment 01: kết quả và phân tích

Run: `20261204T081418108652`. 0 thành công, 32 bị chặn, 0 lỗi.

Các trường hợp bị chặn giữ ô số liệu trống. Chưa tái hiện đầy đủ cả tám dataset.

## Độ phủ dữ liệu

| Dataset | Trạng thái | Giới hạn |
| --- | --- | --- |
| zoo | blocked | <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: certificate has expired (_ssl.c:1006)> |
| thyroid | blocked | <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: certificate has expired (_ssl.c:1006)> |
| ecoli | blocked | ecoli is blocked for paper reproduction: UCI lists 7 features; do not use sequence identifier as a feature without evidence. |
| machine | blocked | machine is blocked for paper reproduction: Regression dataset; original 8-class labeling is unknown. |
| hayes_roth | blocked | <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: certificate has expired (_ssl.c:1006)> |
| sobar_72 | blocked | <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: certificate has expired (_ssl.c:1006)> |
| segment | blocked | segment is blocked for paper reproduction: Verify combined splits and feature selection. |
| pendigits | blocked | pendigits is blocked for paper reproduction: UCI has 10992 samples and 10 classes. Letter Recognition matches paper counts, but is not a confirmed substitute. |

## Chênh lệch quan sát được

| Dataset | Thuật toán | Metric | Paper | Chạy lại | Sai lệch tuyệt đối | Sai lệch tương đối (%) |
| --- | --- | --- | --- | --- | --- | --- |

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
