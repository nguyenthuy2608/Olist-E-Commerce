# **OLIST E-COMMERCE**

## **1. Problem Statement:**

Bộ dữ liệu được cung cấp bởi Olist, một tập đoàn siêu thị lớn nhất ở Brazil. Olist kết nối các doanh nghiệp nhỏ từ khắp Brazil với các kênh bán hàng một cách dễ dàng thông qua một hợp đồng duy nhất. Những người bán hàng này có thể bán sản phẩm của mình thông qua cửa hàng của Olist và vận chuyển trực tiếp đến khách hàng bằng cách sử dụng các đối tác hậu cần của Olist. 

Sau khi khách hàng mua sản phẩm từ Olist Store, người bán sẽ nhận được thông báo thực hiện đơn hàng đó. Sau khi khách hàng nhận được sản phẩm hoặc đến hạn giao hàng dự kiến, khách hàng sẽ nhận được một bản khảo sát về mức độ hài lòng qua email, nơi họ có thể đưa ra ghi chú về trải nghiệm mua hàng và viết ra một số nhận xét.

## **2. Objective:** 

Chuẩn bị một bản báo cáo về việc <mark>xác định các phân khúc khách hàng</mark>  của Olist và <mark>đề xuất các nhu cầu sản phẩm của từng cụm khách hàng</mark> đó. Bản báo cáo sẽ được team Marketing sử dụng để tối ưu hoá lại việc tiếp thị qua Ads và team Dev sẽ xây dựng các hệ thống đề xuất phù hợp hơn với nhu cầu sử dụng của khách hàng. 

## **3.🗒️ Quy trình thực hiện**

### Bước 1: Trích xuất dữ liệu (Data Extraction)
    
* Nguồn dữ liệu: Kết nối trực tiếp vào cơ sở dữ liệu **MySQL đám mây** của Olist thông qua thư viện **sqlalchemy và pymysql**.
* Thao tác: Thực hiện  các phép LEFT JOIN kết hợp **8 bảng dữ liệu** gốc (bao gồm khách hàng, đơn hàng, mặt hàng, thanh toán, đánh giá, sản phẩm, người bán và bảng dịch thuật danh mục tiếng Anh).
* Kết quả: Gom toàn bộ thông tin giao dịch thô về một tập dữ liệu nhất quán `data_raw`

### Bước 2: Làm sạch và Gộp dữ liệu (Data Cleaning & Aggregation)

* Xử lý loại bỏ việc tính trùng lặp giá trị thanh toán (double-count payment) đối với các đơn hàng chứa nhiều item hoặc thanh toán bằng nhiều hình thức kết hợp.
* Chuẩn hóa tên phương thức thanh toán ( chuyển đổi boleto thành cash).
* **Tổng hợp cấp Khách hàng** (Customer Level Aggregation): Chuyển đổi dữ liệu từ dạng giao dịch (transaction) sang dạng hồ sơ khách hàng duy nhất (customer_unique_id) với các chỉ số cốt lõi

### Bước 3: Phân tích khám phá dữ liệu (EDA)

* Kiểm tra tổng quan **phân phối dữ liệu (Distribution)**.
* Sử dụng ma trận tương quan  thông qua thư viện seaborn.heatmap để đánh giá mối quan hệ tuyến tính giữa hành vi chi tiêu, số lượng sản phẩm, số kỳ trả góp và mức độ hài lòng.

### Bước 4: Huấn luyện mô hình phân cụm (Machine Learning Modeling)

* Tiền xử lý: Sử dụng kỹ thuật **Robust Scaler** để đưa các biến hành vi (với các đơn vị khác nhau như Đô-la, Số lượng, Điểm số) về cùng một hệ quy chiếu, tránh làm sai lệch khoảng cách khoảng cách hình học của thuật toán phân cụm.
* Thuật toán tối ưu: Áp dụng phương pháp phân cụm **K-Means Clustering**.
* Xác định số cụm tối ưu: Sử dụng kết hợp Phương pháp đường cùi chỏ **(Elbow Method) và Chỉ số Calinski harabasz** để xác định số lượng phân khúc tối ưu nhất cho hoạt động kinh doanh (chọn K=4 cụm).

![alt text](figures/image-1.png)

![alt text](figures/image.png)

* Lưu trữ nhãn phân cụm vào tập dữ liệu gốc để phục vụ làm Dashboard Power BI.


### Bước 5: Thống kê đặc trưng & Đề xuất phân khúc (Segmentation & Recommendation)
* Áp dụng các **kiểm định thống kê** cho thấy tất cả 5 biến số hành vi (total_orders, total_products, total_payment, total_installments, avg_review_score) đều trả về kết quả P-value = 0.0 (p < 0.05) ở kiểm định tổng quát (ANOVA và Kruskal-Wallis). Ý nghĩa : Việc phân tách thành 4 cụm của thuật toán K-Means là hoàn toàn có cơ sở khoa học vững chắc và đạt ý nghĩa thống kê tuyệt đối. Các cụm không hề bị trùng lặp ngẫu nhiên mà thực sự tách biệt rõ rệt về mặt hành vi kinh doanh.
* Sau khi kiểm định tổng quát xác nhận "có sự khác biệt", kết quả Post-hoc và Dunn's Test sẽ chỉ ra cụ thể các cặp cụm khác biệt nhau.

* Phân tích đặc trưng của từng cụm khách hàng và đưa ra gợi ý các dòng sản phẩm, ngành hàng cho từng cụm.

## **4.✅ Kết quả phân tích**

| Phân cụm (Cluster) | Đặc điểm hành vi cốt lõi | Ngành hàng trọng tâm | Sản phẩm gợi ý cụ thể |
| :--- | :--- | :--- | :--- |
| **Nhóm 0: Khách hàng "Mới"**<br>*(Thử nghiệm & Giải trí)* | <ul><li>Chi tiêu rất ít (`total_payment = 0.05`)</li><li>Không sử dụng trả góp</li><li>Ưu tiên sản phẩm nhỏ gọn, giá rẻ để thử nghiệm dịch vụ</li></ul> | <ul><li>**Leisure & Entertainment (Chủ lực - 0.21)**</li><li>Home & Living (0.29)</li><li>Fashion & Accessories (0.09)</li></ul> | Sách truyện (`books_general_interest`), văn phòng phẩm (`stationery`), đồ chơi (`toys`), quà tặng (`cool_stuff`), đồ trang trí (`furniture_decor`), đồ bếp nhỏ (`housewares`). |
| **Nhóm 1: Khách hàng "Bất mãn"**<br>*(Cần lấy lại niềm tin)* | <ul><li>Mức độ hài lòng cực thấp (`avg_review_score = -3.20`)</li><li>Chi tiêu rất hạn chế</li><li>Cần gợi ý sản phẩm ít lỗi, thương hiệu lớn để xoa dịu</li></ul> | <ul><li>**Home & Living (Chủ lực - 0.33)**</li><li>Electronics & Technology (0.18)</li><li>Health & Personal Care (0.11)</li></ul> | Bộ chăn ga gối nệm (`bed_bath_table`), đồ gia dụng cơ bản (`housewares`), cáp sạc/tai nghe từ brand lớn (`audio`), nước hoa (`perfumery`), mỹ phẩm uy tín (`health_beauty`). |
| **Nhóm 2: Khách hàng "VIP"**<br>*(Chi tiêu bạo, Đồ cao cấp)* | <ul><li>Chi tiêu cực khủng (đạt mức `11.64`)</li><li>Chuộng trả góp dài hạn (`total_installments = 2.31`)</li><li>Yêu cầu khắt khe về chất lượng và công nghệ</li></ul> | <ul><li>Home & Living (0.27)</li><li>**Electronics & Tech (Chủ lực - 0.22)**</li><li>Fashion & Accessories (0.12)</li></ul> | Điện thoại cao cấp (`telephony`), laptop (`computers`), máy chơi game (`consoles_games`), sofa (`furniture_living_room`), tủ lạnh/máy giặt thông minh, đồng hồ hiệu (`watches_gifts`). |
| **Nhóm 3: Khách hàng "Thân thiết"**<br>*(Nghiện mua sắm gia đình)* | <ul><li>Tần suất mua cao nhất (`total_orders = 0.13`)</li><li>Nghiện trả góp chia nhỏ nhất (đạt `3.14`)</li><li>Thích chia nhỏ chi phí để mua sắm toàn diện</li></ul> | <ul><li>**Home & Living (Chủ lực tuyệt đối - 0.38)**</li><li>Leisure & Entertainment (0.18)</li><li>Health (0.14) & Fashion (0.13)</li></ul> | Máy pha cà phê (`small_appliances_...`), đồ chăm sóc thú cưng (`pet_shop`), đồ em bé (`baby`), dụng cụ thể thao (`sports_leisure`), giày dép (`fashion_shoes`), tã giấy (`diapers_and_hygiene`). |

## **5.📊 Dashboard Power BI**
**Page 1: Executive Overview Dashboard**

![alt text](<figures/page 1.png>)

**Page 2: Product Performance Dashboard**

![alt text](<figures/page 2.png>)

**Page 3: Customer Segmentation Dashboard**

![alt text](<figures/page 3.png>)

## 📁 Các file có trong dự án này

`data_pipeline.py`: Mã nguồn Python đóng gói toàn bộ quy trình xử lý dữ liệu khép kín (End-to-End Data Pipeline) cho bài toán phân khúc khách hàng.

`EDA.ipynb`: Notebook trực quan hóa phân phối biến số, phân tích ma trận tương quan heatmap để tìm ra mối liên hệ bản chất giữa các chỉ số hành vi trước khi đưa vào mô hình phân cụm.

`training model.ipynb`: Notebook chuẩn hóa dữ liệu, xử lý features để triển khai thuật toán K-Means Clustering, tối ưu hóa số cụm bằng Elbow Method & Calinski harabasz và gán nhãn cụm cho tập dữ liệu.

`data_raw__with_cluster`: Bộ dữ liệu thô ban đầu nhưng có gắn nhãn cụm, phục vụ làm Dashboard Power BI. 

`segmentation & recomendation.ipynb`: Notebook phân tích chuyên sâu các phân khúc khách hàng, sử dụng các phép kiểm định thống kê, bóc tách hành vi mua sắm ngành hàng chi tiết của 4 cụm để đề xuất chiến lược Marketing Ads cho team Marketing. 

`Olist_Dashboard.pbix`: Báo cáo trực quan hóa dữ liệu (Dashboard)

`README.md`: file Readme báo cáo tóm tắt dự án. 

## Thứ tự thực hiện 
1. `EDA.ipynb`
2. `training model.ipynb`
3. `segmentation & recomendation.ipynb`