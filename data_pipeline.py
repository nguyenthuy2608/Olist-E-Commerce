import pandas as pd
from sqlalchemy import create_engine
import numpy as np
from sklearn.preprocessing import RobustScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans

def extract_raw_data() -> pd.DataFrame:
    # 1. Cấu hình kết nối MySQL
    USER = "Student"
    PASSWORD = "AVNS_dwgsC3LoE8OqosbRA-Y"
    HOST = "mindxsql-20xx-mindxdata-20xx.g.aivencloud.com"
    PORT = "24464"
    DB_NAME = "Olist"

    connection_string = f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB_NAME}"
    engine = create_engine(connection_string)

    # 2. Bước 1 & 2: Trích xuất và làm sạch dữ liệu thanh toán (Payments)
    query_payments = """
    SELECT 
        order_id,
        payment_type,
        payment_value,
        SUM(payment_value) OVER(PARTITION BY order_id) as total_payment,
        MAX(payment_installments) OVER(PARTITION BY order_id) as total_installments
    FROM olist_order_payments_dataset
    """
    df_payments_raw = pd.read_sql(query_payments, engine)

    df_payments_clean = (
        df_payments_raw.sort_values(by=["order_id", "payment_value"], ascending=[True, False])
        .drop_duplicates(subset=["order_id"], keep="first")
        .drop(columns=["payment_value"])
        .rename(columns={"payment_type": "payment_type_main"})
    )

    # 3. Bước 3: Trích xuất thông tin Đơn hàng và Khách hàng (Orders & Customers)
    query_orders = """
    SELECT
        o.order_id,
        c.customer_unique_id,
        c.customer_state,
        c.customer_city,
        STR_TO_DATE(o.order_purchase_timestamp , '%%Y-%%m-%%d %%H:%%i:%%s') as order_purchase_timestamp,
        STR_TO_DATE(o.order_delivered_customer_date , '%%Y-%%m-%%d %%H:%%i:%%s') as order_delivered_date,
        o.order_status
    FROM olist_orders_dataset o
    LEFT JOIN olist_customers_dataset c ON o.customer_id = c.customer_id
    """
    df_orders = pd.read_sql(query_orders, engine)

    # Khớp bảng Customers và Payments bằng Pandas
    df_customer = pd.merge(df_orders, df_payments_clean, on="order_id", how="left")

    # 4. Trích xuất thông tin Sản phẩm và Đánh giá (Products & Reviews)
    query2 = """
    SELECT
        oi.order_id,
        oi.product_id,
        oi.order_item_id,
        COALESCE(pct.product_category_name_english, 'others') AS product_category_name,
        oi.price,
        r.review_score_avg
    FROM
        olist_order_items_dataset oi
    LEFT JOIN olist_products_dataset p ON oi.product_id = p.product_id
    LEFT JOIN product_category_name_translation pct ON p.product_category_name = pct.product_category_name
    LEFT JOIN (
        SELECT 
            order_id,
            AVG(review_score) AS review_score_avg
        FROM olist_order_reviews_dataset
        GROUP BY order_id
    ) r ON oi.order_id = r.order_id
    """
    df_product = pd.read_sql(query2, engine)

    # 5. Tổng hợp dữ liệu (Merge Inner)
    data = pd.merge(df_customer, df_product, on=['order_id'], how='inner')

    # 6. Mapping Group tên danh mục hàng hóa (Category Mapping)
    category_mapping_7 = {
        # Home & Living
        'bed_bath_table': 'Home & Living', 'furniture_decor': 'Home & Living',
        'housewares': 'Home & Living', 'office_furniture': 'Home & Living',
        'furniture_living_room': 'Home & Living', 'kitchen_dining_laundry_garden_furniture': 'Home & Living',
        'furniture_bedroom': 'Home & Living', 'furniture_mattress_and_upholstery': 'Home & Living',
        'home_confort': 'Home & Living', 'home_comfort_2': 'Home & Living', 'la_cuisine': 'Home & Living',
        'flowers': 'Home & Living', 'small_appliances': 'Home & Living', 'home_appliances': 'Home & Living',
        'home_appliances_2': 'Home & Living', 'small_appliances_home_oven_and_coffee': 'Home & Living',
        'air_conditioning': 'Home & Living', 'baby': 'Home & Living', 'pet_shop': 'Home & Living',
        # Electronics & Technology
        'computers_accessories': 'Electronics & Technology', 'telephony': 'Electronics & Technology',
        'electronics': 'Electronics & Technology', 'computers': 'Electronics & Technology',
        'fixed_telephony': 'Electronics & Technology', 'audio': 'Electronics & Technology',
        'tablets_printing_image': 'Electronics & Technology', 'consoles_games': 'Electronics & Technology',
        'cine_photo': 'Electronics & Technology',
        # Health & Personal Care
        'health_beauty': 'Health & Personal Care','perfumery': 'Health & Personal Care', 'diapers_and_hygiene': 'Health & Personal Care',
        # Fashion & Accessories
        'watches_gifts': 'Fashion & Accessories', 'fashion_bags_accessories': 'Fashion & Accessories',
        'luggage_accessories': 'Fashion & Accessories', 'fashion_shoes': 'Fashion & Accessories',
        'fashion_male_clothing': 'Fashion & Accessories', 'fashio_female_clothing': 'Fashion & Accessories',
        'fashion_underwear_beach': 'Fashion & Accessories', 'fashion_sport': 'Fashion & Accessories',
        'fashion_childrens_clothes': 'Fashion & Accessories', 
        # Leisure & Entertainment
        'sports_leisure': 'Leisure & Entertainment',
        'toys': 'Leisure & Entertainment', 'musical_instruments': 'Leisure & Entertainment',
        'music': 'Leisure & Entertainment', 'dvds_blu_ray': 'Leisure & Entertainment',
        'cds_dvds_musicals': 'Leisure & Entertainment', 'cool_stuff': 'Leisure & Entertainment',
        'party_supplies': 'Leisure & Entertainment', 'art': 'Leisure & Entertainment',
        'arts_and_craftmanship': 'Leisure & Entertainment', 'stationery': 'Leisure & Entertainment',
        'books_general_interest': 'Leisure & Entertainment', 'books_technical': 'Leisure & Entertainment',
        'books_imported': 'Leisure & Entertainment', 
        # Home Improvement & Tools
        'garden_tools': 'Home Improvement & Tools',
        'costruction_tools_garden': 'Home Improvement & Tools', 'construction_tools_lights': 'Home Improvement & Tools',
        'home_construction': 'Home Improvement & Tools', 'construction_tools_construction': 'Home Improvement & Tools',
        'costruction_tools_tools': 'Home Improvement & Tools', 'construction_tools_safety': 'Home Improvement & Tools',
        'signaling_and_security': 'Home Improvement & Tools', 'security_and_services': 'Home Improvement & Tools','auto': 'Home Improvement & Tools', 
        # Food & Beverage
        'food': 'Food & Beverage', 'food_drink': 'Food & Beverage',
        'drinks': 'Food & Beverage',
        # Others 
        'agro_industry_and_commerce': 'Others', 'industry_commerce_and_business': 'Others',
        'market_place': 'Others', 'christmas_supplies': 'Others', 'others': 'Others'
    }
    data['category_name'] = data['product_category_name'].map(category_mapping_7)

    # 7. Mapping Vùng miền (Region Mapping)
    region_map = {
        # North:
        'AC': 'North', 'AP': 'North', 'AM': 'North', 'PA': 'North', 'RO': 'North', 'RR': 'North', 'TO': 'North',
        # Northeast:
        'AL': 'Northeast', 'BA': 'Northeast', 'CE': 'Northeast', 'MA': 'Northeast', 'PB': 'Northeast', 
        'PE': 'Northeast', 'PI': 'Northeast', 'RN': 'Northeast', 'SE': 'Northeast',
        # Central-West:
        'DF': 'Central-West', 'GO': 'Central-West', 'MT': 'Central-West', 'MS': 'Central-West',
        # Southeast:
        'ES': 'Southeast', 'MG': 'Southeast', 'RJ': 'Southeast', 'SP': 'Southeast',
        # South:
        'PR': 'South', 'RS': 'South', 'SC': 'South'
    }
    data['region'] = data['customer_state'].map(region_map)
    
    # Sắp xếp lại cột region lên vị trí thứ 3 như notebook ban đầu
    cols = data.columns.tolist()
    if 'region' in cols:
        cols.insert(2, cols.pop(cols.index('region')))  
        data = data[cols]

    return data



def get_clean_data(data: pd.DataFrame) -> pd.DataFrame:

    # Payment mapping
    data["payment_type_main"] = data["payment_type_main"].replace("boleto", "cash")

    # Remove double-count payment
    total_payment_per_order = (
        data
        .drop_duplicates(subset=["order_id"])
        [
            [
                "order_id",
                "customer_unique_id",
                "total_payment",
                "total_installments"
            ]
        ]
    )

    total_payment_per_customer = (
        total_payment_per_order
        .groupby("customer_unique_id")["total_payment"]
        .sum()
        .reset_index()
    )

    # Customer level aggregation
    df = (
        data
        .groupby("customer_unique_id")
        .agg(
            customer_state=("customer_state", "first"),
            city=("customer_city", "first"),
            region=("region", "first"), 
            order_purchase_timestamp=("order_purchase_timestamp", "min"),
            total_orders=("order_id", "nunique"),
            total_products=("product_id", "count"),
            total_installments=("total_installments", "sum"),
            total_product_value=("price", "sum"),
            categories=(
                "category_name",
                lambda x: ", ".join(x.dropna().unique())
            ),
            payment_types=(
                "payment_type_main",
                lambda x: ", ".join(x.dropna().unique())
            ),
            avg_review_score=(
                "review_score_avg",
                "mean"
            )
        )
        .reset_index()
    )

    # Merge payment
    df = df.merge(
        total_payment_per_customer,
        on="customer_unique_id",
        how="left"
    )

    # Number of categories
    df["total_categories"] = (
        df["categories"]
        .apply(
            lambda x: len(x.split(", "))
            if pd.notna(x)
            else 0
        )
    )

    return df

def get_clean_data_from_pipeline() -> pd.DataFrame:
    """
    Hàm mới thiết lập pipeline : Gọi trực tiếp dữ liệu thô từ bộ nhớ 
    và xử lý làm sạch.
    """
    df_raw = extract_raw_data()
    
    df_clean = get_clean_data(df_raw)
    
    return df_clean


def train_kmeans_pipeline() -> pd.DataFrame:
    """
    Pipeline tự động lấy dữ liệu đã làm sạch, xử lý đặc trưng, 
    chạy mô hình K-Means với k=4 tối ưu và gán nhãn cụm.
    Trả về DataFrame cuối cùng để sẵn sàng đem đi phân tích.
    """
    # 1. Gọi dữ liệu đã làm sạch từ pipeline trước đó
    df = get_clean_data_from_pipeline()
    
    # 2. Tính toán khoảng cách ngày (Recency)
    today = pd.to_datetime('2018-12-31')
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
    df['days_diff'] = (today - df['order_purchase_timestamp']).dt.days

    # 3. One-Hot Encoding cho  'categories'
    # Chuyển thành list các category để đếm chính xác. Tách các category, loại bỏ khoảng trắng thừa và tạo một Series mới chứa tất cả category của tất cả khách hàng (có thể có trùng lặp) để đếm chính xác số lượng mỗi category xuất hiện.
    all_categories = df['categories'].fillna('').str.split(',').explode().str.strip() 
    # Tạo encoding cho tất cả categories bằng get_dummies
    # Xử lý chuẩn hóa chuỗi: thay ', ' bằng ',' và strip khoảng trắng
    clean_series = df['categories'].fillna('').str.replace(', ', ',').str.strip()
    dummies = clean_series.str.get_dummies(sep=',')
    # Loại bỏ khoảng trắng thừa ở tên cột và gộp các cột trùng tên (nếu có)
    dummies.columns = dummies.columns.str.strip()
    dummies = dummies.groupby(level=0, axis=1).max()
    # Ghép vào dataframe chính
    # Sử dụng pd.concat với axis=1. 
    # Cả hai đều đã được reset_index nên sẽ khớp hoàn toàn.
    df = pd.concat([df, dummies], axis=1)

    # 4 One-Hot Encoding cho 'payment_types'
    # Chuyển thành list các payment types để đếm chính xác
    all_payment_types = df['payment_types'].str.split(',').explode().str.strip()
    # Tạo encoding cho tất cả payment types bằng get_dummies
    # Lưu ý: sep=',' giúp tách trực tiếp chuỗi, nhưng ta cần xử lý khoảng trắng
    #Dùng strip() để xóa khoảng trắng thừa ở hai đầu chuỗi (nếu có)
    clean_series = df['payment_types'].str.replace(', ', ',').str.strip()
    dummies = clean_series.str.get_dummies(sep=',')
    # Loại bỏ khoảng trắng ở tên cột nếu có (do dấu phẩy thường đi kèm khoảng trắng: "cat1, cat2")
    dummies.columns = dummies.columns.str.strip()
    # Gộp các cột trùng tên sau khi strip (nếu có)
    dummies = dummies.groupby(level=0, axis=1).max()
    #  Ghép vào dataframe chính
    df= pd.concat([df, dummies], axis=1)

    # 5 Encoding cho 'region'
    #encoding region = one hot encoding = số
    region_dummies = pd.get_dummies(df['region'], drop_first=False, dtype=int) 
    df = pd.concat([df, region_dummies], axis=1)

    # 6 Xử lý khuyết thiếu và tạo Flag cho 'avg_review_score'
    # Nếu avg_review_score không bị trống (notna) -> Trả về True (1), ngược lại False (0)
    df["has_provided_review"] = df["avg_review_score"].notna().astype(int)
    # Sau khi đã gắn flag 0/1, điền khuyết cho cột điểm số gốc 
    # để tránh thuật toán Machine Learning bị lỗi do dữ liệu NaN. điền NaN bằng điểm 0 :
    df["avg_review_score"] = df["avg_review_score"].fillna(0)

    # 7 Chuẩn hóa dữ liệu (Scaling) cho các cột số
    scaler = RobustScaler()
    df_scaled = df.copy()
    numerical_cols = ['total_orders', 'total_payment', 'total_categories', 'total_installments', 'days_diff', 'avg_review_score', 'total_product_value', 'total_products']
    df_scaled[numerical_cols] = scaler.fit_transform(df[numerical_cols])


    # 8 Lọc và chuẩn bị các đặc trưng (features) đưa vào mô hình như trong notebook
    df_scaled.drop(columns=['customer_unique_id', 'customer_state','city','region','order_purchase_timestamp', 'categories', 'payment_types', 'total_products', 'total_product_value'], inplace=True)

    X = np.asarray(df_scaled, dtype=float) # đảm bảo X là numpy array và có dtype float
    # 9 K-MEANS CLUSTERING (GOM CỤM VỚI K=4 TỐI ƯU)
    kmeans_4k = KMeans(n_clusters=4, random_state=42, n_init=10)
    df_scaled['Cluster_4'] = kmeans_4k.fit_predict(X)

    # gán nhãn cụm vào DataFrame gốc để tiện phân tích sau này
    df['Cluster_4'] = kmeans_4k.labels_
    
    return df_scaled, df





