import streamlit as st
import pandas as pd
import requests
import matplotlib.pyplot as plt
API_BASE="http://127.0.0.1:8000"
st.set_page_config(page_title="Sales Data Dashboard",layout="wide")
st.title("📊 Sales Data Dashboard")
custom_css="""
<style>
.stApp{
background:linear-gradient(135deg,#f8fbff, #e3f2fd);
}
h1,h2,h3{
color: #1a237e; 
font-weight: bold
}
.block-container{
padding-top:2rem;
}
.stPlotlyChart, .stDataFrame, .stMarkdown, .stPyplot { 
background: #ffffff; border-radius: 12px; padding: 15px; box-shadow: 0px 4px 15px rgba(0,0,0,0.1); margin-bottom: 25px; 
}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)
st.sidebar.header("⚙️Controls")
uploaded_file=st.sidebar.file_uploader("Upload Sales Data(CSV/Excel)",type=["csv","xlsx"])
if "etl_result" not in st.session_state:
    st.session_state.etl_result = None
if uploaded_file is not None:
    if st.sidebar.button("Upload and Run ETL"):
        with st.spinner("Uploading and running ETL"):
            try:
                res=requests.post(f"{API_BASE}/etl/upload-etl/",
                files={"file":(uploaded_file.name,uploaded_file.getvalue())}
                )
                if res.ok:
                    result=res.json()
                    st.session_state.etl_result = result
                    st.success(result["message"])
                    
                else:
                    st.error(f"Upload failed:{res.text}")
            except Exception as e:
                st.error(f"Error: {str(e)}")
if st.session_state.etl_result:
    etl_data = st.session_state.etl_result
    st.write(f"✅Rows Processed:{etl_data['rows_processed']}")
    st.write("📂Sample Data")
    st.dataframe(pd.DataFrame(etl_data["sample_data"]))
st.subheader("📈 Reports")
if st.sidebar.button("Load Reports"):
    try:
        df_region=pd.DataFrame(requests.get(f"{API_BASE}/reports/revenue_by_region").json())
        df_top=pd.DataFrame(requests.get(f"{API_BASE}/reports/top-products").json())
        df_monthly=pd.DataFrame(requests.get(f"{API_BASE}/reports/monthly-trend").json())
        df_avg=pd.DataFrame(requests.get(f"{API_BASE}/reports/avg-unit-price").json())
        df_year=pd.DataFrame(requests.get(f"{API_BASE}/reports/revenue-by-year").json())
        # ====================== # KPI Cards # ======================
        st.markdown("## 📊 Key Metrics")
        kpi1,kpi2,kpi3,kpi4=st.columns(4)
        with kpi1:
            st.metric("💰 Total Revenue",f"INR{df_year['TotalRevenue'].sum():,.0f}")
        with kpi2:
            st.metric("📈 Total Profit",f"INR{df_year['TotalProfit'].sum():,.0f}")
        with kpi3:
            if not df_region.empty:
                top_region=df_region.loc[df_region['TotalRevenue'].idxmax(),'Region']
                st.metric("🌍Top Region with Total Revenue",top_region)
        with kpi4:
            if not df_region.empty:
                top_region=df_region.loc[df_region['TotalProfit'].idxmax(),'Region']
                st.metric("🌍Top Region with Total Profit",top_region)
        col1,col2=st.columns(2)
        with col1:
            st.markdown("### 🌍 Revenue by Region")
            if not df_region.empty:
                fig,ax=plt.subplots()
                ax.bar(df_region["Region"],df_region["TotalRevenue"],color="steelblue")
                ax.set_xlabel("Region")
                ax.set_ylabel("Revenue")
                st.pyplot(fig)
        with col2:
            st.markdown("### 🏆 Top Products by Revenue")
            if not df_top.empty:
                fig,ax=plt.subplots()
                ax.bar(df_top["Product"],df_top["TotalRevenue"],color="darkorange")
                ax.set_xlabel("Product") 
                ax.set_ylabel("Revenue") 
                st.pyplot(fig)
        col3,col4=st.columns(2)
        with col3:
            st.markdown("### 📅 Monthly Trend")
            if not df_monthly.empty:
                fig,ax=plt.subplots()
                if(len(df_monthly)>1):
                    ax.plot(df_monthly["Month"],df_monthly["TotalRevenue"],marker="o",color="green")
                else:
                    ax.bar(df_monthly["Month"].astype(str),df_monthly["TotalRevenue"],color="green")
                ax.set_xlabel("Month")
                ax.set_ylabel("Revenue")
                st.pyplot(fig)
        with col4:
            st.markdown("### 💲 Average Unit Price by Product")
            if not df_avg.empty:
                fig,ax=plt.subplots()
                ax.bar(df_avg["Products"],df_avg["AvgUnitPrice"],color="purple")
                ax.set_xlabel("Product") 
                ax.set_ylabel("Avg Unit Price") 
                st.pyplot(fig)
        st.markdown("### 📊 Revenue by Year")
        if not df_year.empty:
            fig,ax=plt.subplots()
            if len(df_year)>1:
                ax.plot(df_year["Year"],df_year["TotalRevenue"],marker="o",color="red")
            else:
                ax.bar(df_year["Year"].astype(str),df_year["TotalRevenue"],color="red")
            ax.set_xlabel("Year")
            ax.set_ylabel("Revenue")
            st.pyplot(fig)
    except Exception as e:
        st.error(f"Failed to load reports :{str(e)}")