from fastapi import APIRouter,HTTPException
from utils.db import get_session,SalesData
from reports import revenue_by_region,top_products_by_revenue,monthly_trend,avg_unit_price_by_product,revenue_by_year
from sqlalchemy import func
router=APIRouter()
@router.get("/revenue_by_region")
def api_revenue_by_region():
    try:
        session=get_session()
        latest_time=session.query(func.max(SalesData.UploadTime)).scalar()
        df=revenue_by_region(session,latest_time)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))
    finally:
        session.close()
@router.get("/top-products")
def api_top_products(top_n:int=5):
    try:
        session=get_session()
        latest_time=session.query(func.max(SalesData.UploadTime)).scalar()
        df=top_products_by_revenue(session,latest_time,top_n)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))
    finally:
        session.close()
@router.get("/monthly-trend")
def api_monthly_trend():
    try:
        session=get_session()
        latest_time=session.query(func.max(SalesData.UploadTime)).scalar()
        df=monthly_trend(session,latest_time)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))
    finally:
        session.close()
@router.get("/avg-unit-price")
def api_avg_unit_price():
    try:
        session=get_session()
        df=avg_unit_price_by_product(session)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))
    finally:
        session.close()
@router.get("/revenue-by-year")
def api_revenue_by_year():
    try:
        session=get_session()
        df=revenue_by_year(session)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))
    finally:
        session.close()


