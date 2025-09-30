from fastapi import APIRouter,UploadFile,File,HTTPException
import shutil
import os
from datetime import datetime
from etl import extract,transform,load
router=APIRouter()
UPLOAD_DIR="data"
os.makedirs(UPLOAD_DIR,exist_ok=True)
@router.post("/upload-etl/")
async def upload_file(file:UploadFile=File(...)):
    """
    Uploads a CSV/Excel file->save to UPLOAD_DIR  with timestamp+Runs ETL Pipeline ->load into DB
    """
    try:
        timestamp=datetime.now().strftime("%Y%m%d-%H%M%S")
        saved_filename=f"{timestamp}_{file.filename}"
        file_path=os.path.join(UPLOAD_DIR,saved_filename)
        with open(file_path,"wb") as buffer:
            shutil.copyfileobj(file.file,buffer)
        sheet=None if file.filename.lower().endswith(".csv") else "Sheet1"
        df_raw=extract(file_path,sheet)
        df_transformed=transform(df_raw)
        print(f"🔹 Loading {len(df_transformed)} rows into DB")
        load(df_transformed)
        return{
            "message":"File uploaded successfully & ETL completed successfully",
            "saved_as":saved_filename,
            "path":file_path,
            "rows_processed":len(df_transformed),
            "columns":list(df_transformed.columns),
            "sample_data":df_transformed.head(5).to_dict(orient="records")
        }
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Error uploading file:{str(e)}")
