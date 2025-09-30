import pandas as pd
from datetime import datetime
from utils.db import SalesData,get_session
def extract(path:str,sheet_name:str=None)->pd.DataFrame:
    """Reads a raw sales data from CSV/Excel into a a DataFrame
         If CSV → ignores sheet_name
    -    If Excel → if sheet_name given, use it; else load first sheet 
     """
    if path.lower().endswith(".csv"):
        df=pd.read_csv(path)
    else:
        if sheet_name:
            df=pd.read_excel(path,sheet_name=sheet_name)
        else:
            df=pd.read_excel(path)
    print(f"Extracted {len(df)} rows from {path}")
    return df 
def transform(df:pd.DataFrame)->pd.DataFrame:
    """Cleans and transforms raw sales data"""
    print("\n Data Types before Transformation:")
    print(df.dtypes)
    print("\n missing values before cleaning")
    print(df.isna().sum())
    df["Region"]=df["Region"].fillna("Unknown")
    df["Product"]=df["Product"].fillna("Unknown")
    df["Units"]=df["Units"].fillna(0)
    df["UnitPrice"]=df["UnitPrice"].fillna(df["UnitPrice"].median())
    df["Date"]=pd.to_datetime(df["Date"],errors="coerce")
    df["Date"] = df["Date"].fillna(datetime.today())
    #to_datetime ensures consistent date type
    #errors="coerce" prevents ETL pipeline from breaking when bad date is present fills with NaT or 
    df["Year"]=df["Date"].dt.year
    df["Month"]=df["Date"].dt.month
    df["Quarter"]=df["Date"].dt.quarter
    before=len(df)
    print("The length of DataFrame Before removing duplicates",before)
    df.drop_duplicates(inplace=True)
    after=len(df)
    print("The length of DataFrame after removing duplicates",after)
    print(f"Removed{before-after}Duplicate Rows ")
    df["Units"]=df["Units"].apply(lambda x:abs(x) if x<0 else x)
    df["UnitPrice"]=df["UnitPrice"].apply(lambda x:abs(x) if x<0 else x)
    df["Revenue"]=df["Units"]*df["UnitPrice"]
    df["Profit"]=df["Revenue"]*0.2
    df["ProfitMargin"]=df["Profit"]/df["Revenue"]
    df["MarginCategory"]=df["ProfitMargin"].apply(lambda x:"HighMargin" if x>0.25 else "LowMargin")
    summary=df.groupby("Region")[["Revenue","Profit"]].sum().reset_index()
    print("summary of grouping by region",summary)
    df["ProfitMargin"]=df["ProfitMargin"].fillna(0)
    print("Data Types after Transformation:")
    print(df.dtypes)
    print("\n missing values after cleaning")
    print(df.isna().sum())
    print("Transformation Completed")
    return df 
def load(df):
    """Load transformed DataFrame into sales_data table via ORM"""
    session=get_session()
    try:
        for _,row in df.iterrows():
            record=SalesData(
                Date=row["Date"],
                Region=row["Region"],
                Product=row["Product"],
                Units=row["Units"],
                UnitPrice=row["UnitPrice"],
                Cost=row["Cost"],
                Year=row["Year"],
                Month=row["Month"],
                Quarter=row["Quarter"],
                Revenue=row["Revenue"],
                Profit=row["Profit"],
                ProfitMargin=row["ProfitMargin"],
                MarginCategory=row["MarginCategory"]
            )
            session.add(record)
        session.commit()
        print(f"✅{len(df)} rows into  sales_data table using ORM")
    except Exception as e:
        session.rollback()
        print(f"❌Error while Loading data:{e}")
    finally:
        session.close()