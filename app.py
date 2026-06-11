import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# Cấu hình trang ứng dụng
st.set_page_config(page_title="Hệ Thống Phát Hiện Giao Dịch Gian Lận", layout="wide", page_icon="🛡️")

# 1. Khởi tạo hoặc Load Model bằng Cache để tăng tốc ứng dụng
MODEL_PATH = "model_rf_gian_lan.pkl"
DATA_PATH = "dataset1.csv"  # Đảm bảo file dữ liệu nằm cùng thư mục hoặc cập nhật path

@st.cache_resource
def load_or_train_model():
    # Kiểm tra nếu mô hình đã được train và lưu trước đó
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        return model
    else:
        # Nếu chưa có, tiến hành huấn luyện tự động từ dữ liệu gốc
        if os.path.exists(DATA_PATH):
            df = pd.read_csv(DATA_PATH)
            X = df.drop(columns=['default'])
            y = df['default']
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_split_size=0.2, random_state=42)
            
            # Khởi tạo RandomForestClassifier (model3 trong notebook)
            model = RandomForestClassifier(random_state=42)
            model.fit(X_train, y_train)
            
            # Lưu lại model
            joblib.dump(model, MODEL_PATH)
            return model
        else:
            st.error("Không tìm thấy tệp dữ liệu huấn luyện 'dataset1.csv' để khởi tạo mô hình!")
            return None

model3 = load_or_train_model()

# Tiêu đề ứng dụng web
st.title("🛡️ Ứng Dụng Nhận Diện & Phát Hiện Giao Dịch Gian Lận")
st.markdown("---")

# Điều hướng giao diện bằng Sidebar
menu = ["Tổng quan dữ liệu", "Dự báo giao dịch đơn lẻ", "Dự báo hàng loạt (File)"]
choice = st.sidebar.selectbox("Chức năng hệ thống", menu)

# --- TAB 1: TỔNG QUAN DỮ LIỆU ---
if choice == "Tổng quan dữ liệu":
    st.subheader("📊 Phân tích & Thống kê Tập dữ liệu Huấn luyện")
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
        st.dataframe(df.head(10))
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Tổng số lượng bản ghi huấn luyện", len(df))
        with col2:
            st.metric("Số lượng thuộc tính đặc trưng", len(df.columns) - 1)
            
        st.write("##### Thống kê mô tả chi tiết:")
        st.sidebar.markdown("Dữ liệu phân tích dựa trên file `dataset1.csv`")
        st.write(df.describe())
    else:
        st.info("Vui lòng bổ sung file 'dataset1.csv' để xem số liệu thống kê tổng quan.")

# --- TAB 2: DỰ BÁO ĐƠN LẺ ---
elif choice == "Dự báo giao dịch đơn lẻ":
    st.subheader("🔍 Kiểm tra rủi ro một giao dịch bất kỳ")
    st.write("Vui lòng nhập đầy đủ các thông số kỹ thuật của giao dịch dưới đây:")

    # Tạo form nhập liệu động cho 14 biến đặc trưng (X_1 đến X_14)
    input_data = {}
    
    # Chia giao diện input thành 2 cột cho gọn gàng
    col1, col2 = st.columns(2)
    
    # Giá trị mẫu trích xuất từ dữ liệu thực tế của bạn để làm mặc định
    sample_values = [0.025, 0.191, 0.160, 0.214, 0.297, 0.424, 2.662, 1.838, 25.83, -0.434, 0.353, 4.236, 82.31, 0.840]
    
    for i in range(1, 15):
        feature_name = f"X_{i}"
        default_val = sample_values[i-1]
        
        if i <= 7:
            with col1:
                input_data[feature_name] = st.number_input(f"Đặc trưng {feature_name}", value=float(default_val), format="%.6f")
        else:
            with col2:
                input_data[feature_name] = st.number_input(f"Đặc trưng {feature_name}", value=float(default_val), format="%.6f")

    # Nút bấm kích hoạt dự báo
    if st.button("Kiểm tra mức độ rủi ro", type="primary"):
        if model3 is not None:
            # Chuyển đổi dữ liệu input thành DataFrame đúng cấu trúc đặc trưng
            features_df = pd.DataFrame([input_data])
            
            # Thực hiện dự báo nhãn và xác suất
            prediction = model3.predict(features_df)[0]
            prediction_proba = model3.predict_proba(features_df)[0]
            
            st.markdown("### Kết quả phân tích từ Hệ thống:")
            if prediction == 1:
                st.error(f"🚨 CẢNH BÁO: Giao dịch này có dấu hiệu GIAN LẬN!")
                st.metric("Độ tin cậy cảnh báo gian lận", f"{prediction_proba[1]*100:.2f}%")
            else:
                st.success(f"✅ AN TOÀN: Giao dịch bình thường, không phát hiện rủi ro.")
                st.metric("Độ an toàn dự kiến", f"{prediction_proba[0]*100:.2f}%")
        else:
            st.error("Mô hình chưa sẵn sàng. Không thể thực hiện dự báo.")

# --- TAB 3: DỰ BÁO HÀNG LOẠT ---
elif choice == "Dự báo hàng loạt (File)":
    st.subheader("📁 Tải file danh sách giao dịch lên hệ thống")
    st.write("Hệ thống hỗ trợ xử lý hàng loạt các giao dịch được tổng hợp qua file Excel (.xlsx) hoặc CSV (.csv).")
    
    uploaded_file = st.file_uploader("Chọn file dữ liệu mới (Chứa các cột từ X_1 đến X_14)", type=["xlsx", "csv"])
    
    if uploaded_file is not None:
        try:
            # Đọc file dựa theo định dạng upload
            if uploaded_file.name.endswith('.csv'):
                df_new = pd.read_csv(uploaded_file)
            else:
                df_new = pd.read_excel(uploaded_file)
                
            st.write("##### Dữ liệu tải lên nhận diện ban đầu:")
            st.dataframe(df_new.head())
            
            # Kiểm tra xem file có đủ 14 đặc trưng không
            required_cols = [f"X_{i}" for i in range(1, 15)]
            missing_cols = [col for col in required_cols if col not in df_new.columns]
            
            if missing_cols:
                st.error(f"File upload thiếu các cột thông số bắt buộc: {missing_cols}")
            else:
                if st.button("Tiến hành chạy phân tích hàng loạt", type="primary"):
                    if model3 is not None:
                        # Chỉ lấy đúng 14 cột đưa vào model dự báo tránh lỗi dư thừa cột
                        X_inference = df_new[required_cols]
                        
                        # Dự báo hàng loạt
                        preds = model3.predict(X_inference)
                        preds_proba = model3.predict_proba(X_inference)[:, 1] # Xác suất xảy ra gian lận
                        
                        # Gán kết quả mới vào DataFrame hiển thị
                        df_new['Kết_Quả_Dự_Báo'] = preds
                        df_new['Xác_Suất_Gian_Lận'] = preds_proba
                        df_new['Trạng_Thái'] = df_new['Kết_Quả_Dự_Báo'].map({0: "An toàn", 1: "Nguy cơ gian lận"})
                        
                        st.write("##### Kết quả phân tích:")
                        st.dataframe(df_new)
                        
                        # Đếm số lượng rủi ro phát hiện
                        fraud_count = (preds == 1).sum()
                        st.warning(f"Hệ thống phát hiện **{fraud_count}** giao dịch có dấu hiệu nghi ngờ gian lận trong file của bạn.")
                        
                        # Xuất file kết quả cho người dùng tải xuống
                        output_csv = df_new.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Tải xuống file kết quả (CSV)",
                            data=output_csv,
                            file_name="ket_qua_du_bao_gian_lan.csv",
                            mime="text/csv"
                        )
                    else:
                        st.error("Mô hình chưa sẵn sàng.")
        except Exception as e:
            st.error(f"Đã xảy ra lỗi khi xử lý tệp: {e}")
