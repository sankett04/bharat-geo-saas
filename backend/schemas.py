from pydantic import BaseModel
from typing import List, Optional

class BaseGeo(BaseModel):
    id: int
    code: str
    name: str

    class Config:
        from_attributes = True 

class StateSchema(BaseGeo):
    pass

class DistrictSchema(BaseGeo):
    stateId: int

class SubDistrictSchema(BaseGeo):
    districtId: int

class VillageSchema(BaseGeo):
    subDistrictId: int

# Update this to match the JOIN query labels
class VillageDetail(BaseModel):
    village_name: str
    sub_district_name: str
    district_name: str
    state_name: str

    class Config:
        from_attributes = True