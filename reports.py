from utils.db import get_session,SalesData
import pandas as pd
from sqlalchemy import func,desc,text
#ORM Style reports 
""" Total Revenue & Profit grouped by Region (ORM style) """
def revenue_by_region(session,latest_time):
    """Total Revenue & Profit grouped by region(ORM Style)"""
    results=(
        session.query(
            SalesData.Region,
            func.sum(SalesData.Revenue).label("TotalRevenue"),
            func.sum(SalesData.Profit).label("TotalProfit")

        )
        .filter(SalesData.UploadTime==latest_time)
        .group_by(SalesData.Region)
        .order_by(desc(func.sum(SalesData.Profit)))
        .all()
    )
    df=pd.DataFrame(results,columns=['Region','TotalRevenue','TotalProfit'])
    return df
def top_products_by_revenue(session,latest_time,top_n=5):
    """top N products by revenue"""
    results=(
        session.query(
            SalesData.Product,
            func.sum(SalesData.Revenue).label("TotalRevenue"),
            func.sum(SalesData.Profit).label("TotalProfit")

        )
        .filter(SalesData.UploadTime==latest_time)
        .group_by(SalesData.Product)
        .order_by(desc(func.sum(SalesData.Revenue)))
        .limit(top_n)
        .all()
        
    )
    df=pd.DataFrame(results,columns=['Product','TotalRevenue','TotalProfit'])
    return df
def monthly_trend(session,latest_time):
    results=(
        session.query(
            SalesData.Year,
            SalesData.Month,
            SalesData.Quarter,
            func.sum(SalesData.Revenue).label("TotalRevenue"),
            func.sum(SalesData.Profit).label("TotalProfit")

        )
        .filter(SalesData.UploadTime==latest_time)
        .group_by(SalesData.Year,SalesData.Month,SalesData.Quarter)
        .order_by(SalesData.Year,SalesData.Month,SalesData.Quarter)
        .all()
    )
    df=pd.DataFrame(results,columns=['Year','Month','Quarter','TotalRevenue','TotalProfit'])
    return df
def avg_unit_price_by_product(session):
    """Avg Unit Price per Product (RAW (SQL))"""
    sql=text("""SELECT Product,AVG(UnitPrice) AS AvgUnitPrice
    FROM sales_data
    WHERE UploadTime=(SELECT MAX(UploadTime) FROM sales_data)
    GROUP BY Product
    ORDER BY AvgUnitPrice DESC
    """)
    results=session.execute(sql).fetchall()
    df=pd.DataFrame(results,columns=["Products","AvgUnitPrice"])
    return df
def revenue_by_year(session):
    """Total Revenue &Profit per year (RAW SQL)"""
    sql=text("""
        SELECT Year,
                SUM(Revenue) AS TotalRevenue,
                SUM(Profit) AS TotalProfit
        FROM sales_data
        WHERE UploadTime=(SELECT MAX(UploadTime) FROM sales_data)
            GROUP BY Year
           ORDER BY Year
             
        """)
    results = session.execute(sql).fetchall()
    df = pd.DataFrame(results, columns=["Year", "TotalRevenue", "TotalProfit"])
    return df
if __name__=="__main__":
    session=get_session()
    latest_time=session.query(func.max(SalesData.UploadTime)).scalar()
    print("\n==Revenue by Region (ORM)==")
    print(revenue_by_region(session,latest_time))
    print("\n")
    print("\n==Top 5 products by Revenue==")
    print(top_products_by_revenue(session,latest_time,top_n=5))
    print("\n📈 Monthly Trend Analysis (ORM)")
    print("\n")
    print(monthly_trend(session,latest_time))
    print("\n== Avg Unit Price by Product (Raw SQL) ==")
    print(avg_unit_price_by_product(session))
    print("\n")
    print("\n== Total Revenue by Year (Raw SQL) ==")
    print(revenue_by_year(session))
    session.close()
