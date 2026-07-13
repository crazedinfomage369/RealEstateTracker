"""
Module: analyzer.py
Author: crazedinfomage369
Description: SP4 & SP5 - MarketAnalyzer Class with ML Prediction, Scatter, Heatmap, and Pie Charts.
"""
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from database import DatabaseManager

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

        # --- MACHINE LEARNING: PRICE PREDICTION ---
        st.header("🤖 AI Price Prediction (Linear Regression)")
        st.write("Predict property price based on area size in Hanoi using historical market trends.")
        
        pred_col1, pred_col2 = st.columns([1, 2])
        with pred_col1:
            input_area = st.number_input("Enter Property Area (m²):", min_value=15.0, max_value=500.0, value=50.0, step=5.0)
            
            X = self.df_raw['area'].values
            Y = self.df_raw['total_price'].values
            m, c = np.polyfit(X, Y, 1) 
            predicted_price = (m * input_area) + c
            
            st.success(f"**Predicted Value:** {self.format_price(predicted_price)}")
            st.info(f"*(Based on market trend: {m:.3f} Billion/m²)*")
            
        with pred_col2:
            fig_pred, ax_pred = plt.subplots(figsize=(8, 3))
            ax_pred.scatter(X, Y, color='lightgray', alpha=0.5, label='Actual Data')
            ax_pred.plot(X, m*X + c, color='red', label='Trend Line')
            ax_pred.scatter([input_area], [predicted_price], color='blue', s=100, label='Your Prediction')
            ax_pred.set_xlabel("Area (m²)")
            ax_pred.set_ylabel("Price (Billion VND)")
            ax_pred.legend()
            st.pyplot(fig_pred)

        # --- CLEAN DATA TABLE ---
        st.header("🗄️ Interactive Property List")
        districts = ["All"] + sorted([str(d) for d in self.df_display['District'].dropna().unique()])
        selected_district = st.selectbox("Filter by District:", districts)
        
        df_show = self.df_display if selected_district == "All" else self.df_display[self.df_display['District'] == selected_district]
        st.dataframe(df_show, use_container_width=True, height=400)

if __name__ == "__main__":
    app = MarketAnalyzer()
    app.build_dashboard()