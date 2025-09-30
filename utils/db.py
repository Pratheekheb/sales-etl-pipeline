from sqlalchemy import Column,Integer,Float,String,Date,create_engine,DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
Base=declarative_base()
class SalesData(Base):
    __tablename__="sales_data"
    id = Column(Integer, primary_key=True, autoincrement=True)
    Date = Column(Date, nullable=False)
    Region = Column(String(50))
    Product = Column(String(50))
    Units = Column(Float)
    UnitPrice = Column(Float)
    Cost = Column(Integer)
    Year = Column(Integer)
    Month = Column(Integer)
    Quarter = Column(Integer)
    Revenue = Column(Float)
    Profit = Column(Float)
    ProfitMargin = Column(Float)
    MarginCategory = Column(String(20))
    UploadTime = Column(DateTime, default=datetime.utcnow)
def get_session():
    #connectionw ith the database
    engine=create_engine("mysql+pymysql://root:Lambu%40pulvo01@localhost:3306/ETL_PIPELINE")
    Base.metadata.create_all(engine)
    Session=sessionmaker(bind=engine)
    return Session()