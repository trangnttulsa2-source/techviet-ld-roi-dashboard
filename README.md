# TechViet L&D ROI Dashboard

Dashboard online tự động bằng Python Streamlit cho Capstone Learning & Development ROI tại TechViet Corporation.

## 1. Chức năng chính

- Upload file Excel mới trực tiếp trên dashboard.
- Nếu chưa upload, app dùng file mặc định trong thư mục `data/LD_ROI_Data.xlsx`.
- Tự nhận diện sheet chứa dữ liệu L&D ROI dựa trên các cột như `Training_Record_ID`, `Employee_ID`, `Department`, `Program_Name`, `Training_ROI_Pct`.
- Tự động làm sạch dữ liệu: chuẩn hóa cột, chuyển số bị đọc dạng text, xử lý ngày `Training_Date`, xử lý dữ liệu rỗng.
- Sidebar slicer/filter tương tác theo Year, Quarter, Department, Position Level, Category, Program, Provider, Completion Status, Employee ID/Name.
- KPI, biểu đồ, insight, recommendation tự cập nhật khi upload file hoặc đổi slicer.
- Download dữ liệu đã lọc ra Excel.
- Download Executive Insight Summary dạng Excel hoặc CSV.
- Cảnh báo khi file thiếu cột quan trọng.

## 2. Cấu trúc phân tích

Dashboard được thiết kế theo storytelling 4 cấp độ:

1. **The Outcome / Descriptive Analytics**: tổng đầu tư, tổng lợi ích, ROI, benefit per 1 VND, completion rate, satisfaction, knowledge gain, performance improvement.
2. **The Process / Diagnostic Analytics**: ROI drivers, cost vs ROI scatter, learning efficiency, correlation matrix, Pareto chart, box plot, ranking ROI/Benefit.
3. **The Insight / Predictive Analytics**: Linear Regression dự báo benefit, High Performer model, budget forecast, retention/engagement proxy.
4. **The Action / Prescriptive Analytics**: What-if scenario, Training Optimization Matrix, Smart Recommendation Engine.

## 3. Cách tạo folder project

Tạo folder theo cấu trúc sau:

```text
techviet_ld_roi_streamlit/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── LD_ROI_Data.xlsx
```

## 4. Cách đặt file Excel mặc định

Đặt file Excel dữ liệu gốc vào thư mục `data/` và đổi tên thành:

```text
data/LD_ROI_Data.xlsx
```

Nếu bạn không muốn đổi tên file, hãy sửa biến `DEFAULT_DATA_PATH` trong `app.py`.

## 5. Cách chạy local

Mở Terminal/CMD tại folder project, sau đó chạy:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Trình duyệt sẽ mở dashboard tại địa chỉ thường là:

```text
http://localhost:8501
```

## 6. Cách deploy lên Streamlit Cloud từ GitHub

1. Tạo repository mới trên GitHub.
2. Upload toàn bộ project gồm `app.py`, `requirements.txt`, `README.md` và folder `data/`.
3. Vào https://streamlit.io/cloud.
4. Chọn **New app**.
5. Chọn repository GitHub vừa tạo.
6. Chọn branch, ví dụ `main`.
7. Ở mục **Main file path**, nhập:

```text
app.py
```

8. Bấm **Deploy**.

## 7. Cách update dữ liệu

Có 2 cách:

### Cách 1: Upload trực tiếp trên dashboard

- Mở dashboard.
- Ở sidebar, chọn **Upload file Excel mới**.
- App sẽ tự đọc file, làm sạch dữ liệu và cập nhật toàn bộ KPI/chart/insight.

### Cách 2: Update file mặc định trên GitHub

- Thay file trong `data/LD_ROI_Data.xlsx` bằng file Excel mới.
- Commit và push lên GitHub.
- Streamlit Cloud sẽ tự redeploy hoặc bạn bấm **Reboot app**.

## 8. Lưu ý dữ liệu

Dashboard hoạt động tốt nhất khi file Excel có các cột sau:

```text
Training_Record_ID, Employee_ID, Employee_Name, Department, Position_Level,
Years_of_Service, Monthly_Salary_VND, Program_ID, Program_Name,
Program_Category, Training_Year, Training_Quarter, Training_Date,
Duration_Hours, Cost_Per_Person_VND, Provider, Completion_Status,
Pre_Test_Score, Post_Test_Score, Knowledge_Gain, Satisfaction_Score,
Performance_Before, KPI_Achievement_Before_Pct, Revenue_Before_VND,
Performance_After, KPI_Achievement_After_Pct, Revenue_After_VND,
Performance_Improvement, Revenue_Increase_VND,
Estimated_Annual_Benefit_VND, Training_ROI_Pct
```

Nếu thiếu cột, app vẫn cố chạy các phần còn đủ dữ liệu và sẽ hiển thị cảnh báo ở đầu dashboard.
