from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base 
from sqlalchemy.orm import sessionmaker, relationship

db_url = "postgresql://neondb_owner:npg_khWwdC5psJ9l@ep-silent-sound-anyr4j84-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
engine = create_engine(db_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class State(Base):
    __tablename__ = "State"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True)
    name = Column(String)
    districts = relationship("District", back_populates="state")

class District(Base):
    __tablename__ = "District"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, index=True)
    name = Column(String)
    stateId = Column(Integer, ForeignKey("State.id"))
    state = relationship("State", back_populates="districts")
    subdistricts = relationship("SubDistrict", back_populates="district")

class SubDistrict(Base):
    __tablename__ = "SubDistrict"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, index=True)
    name = Column(String)
    districtId = Column(Integer, ForeignKey("District.id"))
    district = relationship("District", back_populates="subdistricts")
    villages = relationship("Village", back_populates="subdistrict")

class Village(Base):
    __tablename__ = "Village"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, index=True)
    name = Column(String)
    subDistrictId = Column(Integer, ForeignKey("SubDistrict.id"))
    subdistrict = relationship("SubDistrict", back_populates="villages")
    
