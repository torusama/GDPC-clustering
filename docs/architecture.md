# Kiến trúc dự án

Luồng xử lý:

```mermaid
flowchart TD
    A[UCI / Dữ liệu nhân tạo] --> B[Tải và xác minh dữ liệu]
    B --> C[Tiền xử lý dữ liệu]
    C --> X[Đặc trưng X]
    C --> Y[Nhãn thật y]
    X --> D[GDPC / DPC / K-Means / FCM]
    D --> E[Nhãn dự đoán và thông tin phân cụm]
    E --> F[Đánh giá và so sánh]
    Y --> F
    F --> G[Bảng kết quả / Biểu đồ]
    F --> H[Weights & Biases]
    G --> I[Google Colab / Báo cáo]
```

Nhãn thật không được truyền vào GDPC để phân cụm hoặc lựa chọn tham số dựa trên kết quả đánh giá. Nếu thuật toán đối chứng cần biết trước số cụm, phải ghi rõ điều kiện này khi so sánh.

## Cấu trúc thư mục

```text
GDPC-Reproduction/
├── README.md
├── Report.pdf
├── requirements.txt
├── .gitignore
├── configs/                         # Cấu hình dữ liệu, thuật toán và thực nghiệm
│   ├── datasets.json
│   └── experiments.json
├── paper/
│   └── paper.pdf                    # Bài báo gốc
├── data/
│   ├── raw/                         # Dữ liệu gốc
│   ├── processed/                   # Dữ liệu sau tiền xử lý
│   └── README.md                    # Nguồn, phiên bản và quy trình xử lý
├── src/
│   ├── __init__.py
│   ├── data.py                      # Tải và tiền xử lý dữ liệu
│   ├── gdpc.py                      # Thuật toán đề xuất
│   ├── dpc.py                       # Thuật toán tiền nhiệm
│   ├── kmeans.py                    # Thuật toán đối chứng K-Means
│   ├── fcm.py                       # Thuật toán đối chứng FCM
│   ├── metrics.py                   # Các độ đo và độ lệch tương đối
│   ├── visualization.py             # Trực quan hóa
│   ├── tracking.py                  # Theo dõi thực nghiệm trên W&B
│   └── utils.py                     # Tiện ích dùng chung
├── notebooks/
│   ├── 01_clustering_performance.py # Tái hiện Bảng 6
│   ├── 02_runtime_comparison.py     # Tái hiện Hình 9
│   ├── 03_ablation_study.ipynb         # Khảo sát tỷ lệ xác định nhóm lõi
│   └── 04_new_dataset.ipynb            # Thực nghiệm trên Iris
├── tests/                           # Kiểm thử thuật toán và dữ liệu
├── results/                         # Số liệu thực nghiệm và đối chiếu
└── figures/                         # Biểu đồ do nhóm tự tạo
```

Các thuật toán cung cấp giao diện thống nhất, chẳng hạn `fit(X)` và `fit_predict(X)`, để notebook sử dụng chung các thành phần mà không sao chép mã nguồn.

Giao diện và quy ước phát triển: [BASE.md](BASE.md). Chi tiết thuật toán và giao thức hiện hành: [experimental_protocol.md](experimental_protocol.md).
