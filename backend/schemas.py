from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field
class Register(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=2, max_length=100)
class Login(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
class UserOut(BaseModel):
    id: int
    email: str
    display_name: str
    role: str
class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    user: UserOut
class RoleChange(BaseModel):
    role: Literal['employee', 'technician', 'admin']
class AssetIn(BaseModel):
    category_id: int = Field(gt=0)
    inventory_no: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=120)
    status: Literal['working', 'repair', 'retired'] = 'working'
    description: str = Field(default='', max_length=2000)
class AssetOut(AssetIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
class AssignmentIn(BaseModel):
    asset_id: int
    user_id: int
class AssignmentOut(AssignmentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    assigned_at: str
    returned_at: str | None
class IncidentIn(BaseModel):
    assignment_id: int
    description: str = Field(min_length=3, max_length=2000)
class IncidentOut(IncidentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    created_at: str
class IncidentChange(BaseModel):
    status: Literal['new','in_progress','closed']
