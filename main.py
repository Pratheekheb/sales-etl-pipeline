import uvicorn
def main():
    raw_path="data/sales_raw_dirty.csv"
    sheet=None
    
    
if __name__ == "__main__":
    uvicorn.run("app:app",host="127.0.0.1",port=8000,reload=True)