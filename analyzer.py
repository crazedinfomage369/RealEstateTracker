"""
Module: analyzer.py
Author: crazedinfomage369
Description: SP4 & SP5 - MarketAnalyzer Class with ML Prediction, Scatter, Heatmap, Pie Charts, Advanced Comparisons, and HTML Export.
"""
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from database import DatabaseManager
from sklearn.linear_model import LinearRegression
import warnings

# Tắt mấy cảnh báo lặt vặt của Pandas/Sklearn cho terminal sạch sẽ
warnings.filterwarnings('ignore')

class MarketAnalyzer:
    def __init__(self):
        self.db = DatabaseManager("real_estate_v4.db")
        self.df_raw = pd.DataFrame()
        self.df_display = pd.DataFrame()

    def format_price(self, price):
        return "Negotiable" if pd.isna(price) or price == 0 else f"{price:.2f} Billion VND"

    def format_price_per_m2(self, price):
        return "N/A" if pd.isna(price) or price == 0 else f"{price:.1f} Mil/m²"

    def load_and_clean_data(self):
        df = self.db.export_for_analysis()
        if df.empty: return False

        # Drop null values and filter out extreme outliers based on logic
        df = df.dropna(subset=['total_price', 'area'])
        df = df[(df['area'] >= 15) & (df['area'] <= 500)]
        df = df[(df['total_price'] >= 2.0) & (df['total_price'] <= 150.0)]
        df = df[(df['price_per_m2'] >= 15.0) & (df['price_per_m2'] <= 2000.0)]

        self.df_raw = df.copy()

        # Format dataframe for UI display
        df_disp = df.copy()
        df_disp['Formatted Area'] = df_disp['area'].apply(lambda x: f"{x:,.1f} m²")
        df_disp['Total Price'] = df_disp['total_price'].apply(self.format_price)
        df_disp['Price/m²'] = df_disp['price_per_m2'].apply(self.format_price_per_m2)
        
        self.df_display = df_disp[['title', 'type', 'district', 'Formatted Area', 'Total Price', 'Price/m²', 'listing_date', 'full_address', 'link']]
        self.df_display.columns = ['Title', 'Type', 'District', 'Area', 'Total Price', 'Unit Price', 'Listing Date', 'Full Address', 'Link']
        return True

    def build_dashboard(self):
        st.set_page_config(page_title="Hanoi Real Estate Analyzer", layout="wide")
        st.title("🏡 Hanoi Real Estate Market Dashboard")
        st.markdown("Automated Data Collection and Analysis Project (TEC004/01) - **Advanced Visualizations & ML**")

        if not self.load_and_clean_data():
            st.warning("Database is empty! Please run the Web Scraper first.")
            return

        # --- MARKET OVERVIEW ---
        st.header("📊 Market Overview")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Tracked Properties", len(self.df_raw))
        col2.metric("Avg. Price/Property", self.format_price(self.df_raw['total_price'].mean()))
        col3.metric("Avg. Area", f"{self.df_raw['area'].mean():.1f} m²")
        col4.metric("Avg. Unit Price", self.format_price_per_m2(self.df_raw['price_per_m2'].mean()))

        # --- MATPLOTLIB & SEABORN CHARTS ---
        st.header("📈 In-Depth Analysis")
        
        # Hàng biểu đồ 1
        col_chart1, col_chart2 = st.columns(2)
        with col_chart1:
            st.subheader("Price & Area Correlation (Scatter Plot)")
            st.write("Identifies market outliers (e.g. extremely high price for small area).")
            fig1, ax1 = plt.subplots(figsize=(8, 5))
            sns.scatterplot(data=self.df_raw, x='area', y='total_price', hue='type', palette='viridis', alpha=0.7, ax=ax1)
            ax1.set_xlabel("Area (m²)")
            ax1.set_ylabel("Total Price (Billion VND)")
            st.pyplot(fig1)

        with col_chart2:
            st.subheader("Property Type Distribution (Pie Chart)")
            st.write("Percentage breakdown of Apartments, Houses, and Land.")
            fig2, ax2 = plt.subplots(figsize=(8, 5))
            type_counts = self.df_raw['type'].value_counts()
            ax2.pie(type_counts, labels=type_counts.index, autopct='%1.1f%%', startangle=90, colors=sns.color_palette("pastel"))
            ax2.axis('equal') 
            st.pyplot(fig2)

        st.divider()
        
        # Hàng biểu đồ 2
        col_chart3, col_chart4 = st.columns(2)
        with col_chart3:
            st.subheader("Average Price by District (Bar Chart)")
            fig3, ax3 = plt.subplots(figsize=(8, 5))
            district_avg = self.df_raw.groupby('district')['price_per_m2'].mean().sort_values(ascending=True).tail(10)
            district_avg.plot(kind='barh', ax=ax3, color='coral')
            ax3.set_xlabel("Unit Price (Million VND/m²)")
            ax3.set_ylabel("District")
            st.pyplot(fig3)

        with col_chart4:
            st.subheader("Data Correlation (Heatmap)")
            fig4, ax4 = plt.subplots(figsize=(8, 5))
            corr_data = self.df_raw[['total_price', 'price_per_m2', 'area']].corr()
            sns.heatmap(corr_data, annot=True, cmap="YlGnBu", ax=ax4)
            st.pyplot(fig4)

        st.divider()

        # Hàng biểu đồ 3: CÁC BIỂU ĐỒ SO SÁNH MỚI THÊM
        col_chart5, col_chart6 = st.columns(2)
        with col_chart5:
            st.subheader("District vs. Overall Market")
            st.write("Compare Top 10 districts against the city's average unit price.")
            fig5, ax5 = plt.subplots(figsize=(8, 5))
            
            # Tính trung bình toàn thị trường và top 10 quận
            overall_avg = self.df_raw['price_per_m2'].mean()
            top_districts = self.df_raw.groupby('district')['price_per_m2'].mean().sort_values(ascending=False).head(10)
            
            sns.barplot(x=top_districts.index, y=top_districts.values, palette="Blues_r", ax=ax5)
            # Kẻ đường line trung bình toàn khu vực
            ax5.axhline(overall_avg, color='red', linestyle='--', linewidth=2, label=f'Overall Avg ({overall_avg:.1f} Mil/m²)')
            
            ax5.set_xticklabels(ax5.get_xticklabels(), rotation=45, ha='right')
            ax5.set_xlabel("District")
            ax5.set_ylabel("Unit Price (Mil VND/m²)")
            ax5.legend()
            st.pyplot(fig5)

        with col_chart6:
            st.subheader("Price Spread by Property Type")
            st.write("Boxplot visualizing price distribution across different property types.")
            fig6, ax6 = plt.subplots(figsize=(8, 5))
            
            sns.boxplot(data=self.df_raw, x='type', y='price_per_m2', palette="Set2", ax=ax6)
            ax6.set_xlabel("Property Type")
            ax6.set_ylabel("Unit Price (Mil VND/m²)")
            st.pyplot(fig6)

        # --- MACHINE LEARNING: MULTIPLE LINEAR REGRESSION ---
        st.header("🤖 AI Price Prediction (Multiple Linear Regression)")
        st.write("Predict property price based on Area, Type, and District using Scikit-Learn.")
        
        # Prepare data for ML
        ml_df = self.df_raw[['total_price', 'area', 'type', 'district']].dropna()
        
        if not ml_df.empty:
            X_raw = ml_df[['area', 'type', 'district']]
            y = ml_df['total_price']
            
            # One-Hot Encoding for categorical variables
            X_encoded = pd.get_dummies(X_raw, columns=['type', 'district'])
            
            # Train model
            model = LinearRegression()
            model.fit(X_encoded, y)
            
            pred_col1, pred_col2 = st.columns([1, 2])
            with pred_col1:
                input_area = st.number_input("Enter Property Area (m²):", min_value=15.0, max_value=500.0, value=50.0, step=5.0)
                input_type = st.selectbox("Select Property Type:", ml_df['type'].unique())
                input_district = st.selectbox("Select District:", ml_df['district'].unique())
                
                # Predict logic
                if st.button("Dự Đoán Giá Nhờ AI 🚀"):
                    input_data = pd.DataFrame({'area': [input_area], 'type': [input_type], 'district': [input_district]})
                    input_encoded = pd.get_dummies(input_data, columns=['type', 'district'])
                    
                    # Align columns with training data (fill missing One-Hot columns with 0)
                    input_encoded = input_encoded.reindex(columns=X_encoded.columns, fill_value=0)
                    
                    predicted_price = model.predict(input_encoded)[0]
                    predicted_price = max(0, predicted_price)
                    
                    st.success(f"**Predicted Value:** {self.format_price(predicted_price)}")
                    st.info(f"*(Model Score R²: {model.score(X_encoded, y):.2f})*")
                
            with pred_col2:
                # Plot area vs price specifically for chosen district and type
                fig_pred, ax_pred = plt.subplots(figsize=(8, 3))
                subset = ml_df[(ml_df['type'] == input_type) & (ml_df['district'] == input_district)]
                
                if not subset.empty:
                    ax_pred.scatter(subset['area'], subset['total_price'], color='lightgray', alpha=0.7, label=f'Actual ({input_type}, {input_district})')
                    # Draw a simple 1D trend line just for visual reference of this subset
                    if len(subset) > 1:
                        m_sub, c_sub = np.polyfit(subset['area'], subset['total_price'], 1)
                        ax_pred.plot(subset['area'], m_sub*subset['area'] + c_sub, color='red', alpha=0.5, label='Local Trend')
                else:
                    ax_pred.scatter(ml_df['area'], ml_df['total_price'], color='lightgray', alpha=0.3, label='All Market Data')
                
                # We plot the predicted point only if the button was clicked and predicted_price exists
                if 'predicted_price' in locals():
                    ax_pred.scatter([input_area], [predicted_price], color='blue', s=150, marker='*', label='Your Prediction')
                    
                ax_pred.set_xlabel("Area (m²)")
                ax_pred.set_ylabel("Price (Billion VND)")
                ax_pred.legend()
                st.pyplot(fig_pred)
        else:
            st.warning("Not enough clean data to train the AI model.")

        # --- CLEAN DATA TABLE ---
        st.divider()
        st.header("🗄️ Interactive Property List")
        districts = ["All"] + sorted([str(d) for d in self.df_display['District'].dropna().unique()])
        selected_district = st.selectbox("Filter by District:", districts)
        
        df_show = self.df_display if selected_district == "All" else self.df_display[self.df_display['District'] == selected_district]
        st.dataframe(df_show, height=400)

        # --- HTML EXPORT ---
        st.markdown("---")
        st.subheader("📥 Xuất Báo Cáo HTML")
        st.caption("Xuất toàn bộ dữ liệu bảng hiện tại ra file HTML chuyên nghiệp để nộp báo cáo.")
        
        html_table = df_show.to_html(index=False)
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Báo cáo Dữ liệu Bất Động Sản</title>
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #f8f9fa; }}
                h2 {{ color: #2c3e50; text-align: center; text-transform: uppercase; }}
                table {{ border-collapse: collapse; width: 100%; margin-top: 20px; box-shadow: 0 0 20px rgba(0, 0, 0, 0.15); }}
                th, td {{ border: 1px solid #dddddd; padding: 12px 15px; text-align: left; }}
                th {{ background-color: #009879; color: #ffffff; font-weight: bold; position: sticky; top: 0; }}
                tr {{ background-color: #ffffff; border-bottom: 1px solid #dddddd; }}
                tr:nth-of-type(even) {{ background-color: #f3f3f3; }}
                tr:last-of-type {{ border-bottom: 2px solid #009879; }}
                tr:hover {{ background-color: #f5f5f5; cursor: pointer; }}
            </style>
        </head>
        <body>
            <h2>Báo cáo Cập nhật Dữ liệu Bất Động Sản Hà Nội</h2>
            {html_table}
        </body>
        </html>
        """
        
        st.download_button(
            label="Tải báo cáo (Định dạng HTML) 🌐",
            data=html_template,
            file_name="Bao_Cao_BDS_HaNoi.html",
            mime="text/html"
        )

if __name__ == "__main__":
    app = MarketAnalyzer()
    app.build_dashboard()