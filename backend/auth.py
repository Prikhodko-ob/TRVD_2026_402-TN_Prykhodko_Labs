import os, secrets
from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from .db import User, Role, get_db
from .services import save
from .schemas import UserOut
SECRET=os.getenv('JWT_SECRET') or secrets.token_urlsafe(48)
PH=PasswordHasher()
bearer=HTTPBearer(auto_error=False)
def role_of(db,user): return db.get(Role,user.role_id).name
def public(db,user): return UserOut(id=user.id,email=user.email,display_name=user.display_name,role=role_of(db,user))
def register(db,data):
    role=db.scalar(select(Role).where(Role.name=='employee'))
    return save(db,User(email=str(data.email).lower(),display_name=data.display_name,password_hash=PH.hash(data.password),role_id=role.id))
def login(db,data):
    u=db.scalar(select(User).where(User.email==str(data.email).lower()))
    try:
        if not u or not PH.verify(u.password_hash,data.password): raise VerificationError('invalid')
    except (VerificationError,InvalidHashError): raise HTTPException(401,'Невірна пошта або пароль')
    t=jwt.encode({'sub':str(u.id),'role':role_of(db,u),'exp':datetime.now(timezone.utc)+timedelta(minutes=30)},SECRET,algorithm='HS256')
    return {'access_token':t,'user':public(db,u)}
def current(credentials: HTTPAuthorizationCredentials|None=Depends(bearer),db=Depends(get_db)):
    try:
        if not credentials: raise ValueError()
        payload=jwt.decode(credentials.credentials,SECRET,algorithms=['HS256'],options={'require':['sub','exp']})
        u=db.get(User,int(payload['sub']))
        if not u: raise ValueError()
        return u
    except (jwt.InvalidTokenError,ValueError,TypeError):
        raise HTTPException(401,'Потрібен дійсний токен',headers={'WWW-Authenticate':'Bearer'})
def require(*roles):
    def check(u=Depends(current),db=Depends(get_db)):
        if role_of(db,u) not in roles: raise HTTPException(403,'Недостатньо прав')
        return u
    return check
