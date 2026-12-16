import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from .db import Base, engine, Session, get_db, Role, User, Category, Asset, Assignment, Incident
from .schemas import *
from . import services as s, auth as a
@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    with Session() as db:
        for name in ['employee','technician','admin']:
            if not db.scalar(select(Role).where(Role.name==name)): db.add(Role(name=name))
        for name in ['Комп’ютери','Ноутбуки','Монітори','Периферія']:
            if not db.scalar(select(Category).where(Category.name==name)): db.add(Category(name=name))
        db.commit()
        email=os.getenv('ADMIN_EMAIL'); password=os.getenv('ADMIN_PASSWORD')
        if email and password and len(password)>=8 and not db.scalar(select(User).where(User.email==email.lower())):
            role=db.scalar(select(Role).where(Role.name=='admin'))
            s.save(db,User(email=email.lower(),display_name='Адміністратор',password_hash=a.PH.hash(password),role_id=role.id))
    yield
app=FastAPI(title='IT Asset Manager',version='1.0.0',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:3000','http://127.0.0.1:3000'],allow_methods=['*'],allow_headers=['Authorization','Content-Type'])
admin=a.require('admin'); staff=a.require('admin','technician')
@app.post('/api/auth/register',response_model=UserOut,status_code=201)
def register(data:Register,db=Depends(get_db)): return a.public(db,a.register(db,data))
@app.post('/api/auth/login',response_model=Token)
def login(data:Login,db=Depends(get_db)): return a.login(db,data)
@app.get('/api/auth/me',response_model=UserOut)
def me(u=Depends(a.current),db=Depends(get_db)): return a.public(db,u)
@app.get('/api/categories',response_model=list[CategoryOut])
def categories(db=Depends(get_db)): return db.scalars(select(Category).order_by(Category.id)).all()
@app.get('/api/assets',response_model=list[AssetOut])
def assets(q:str='',status:str='',category_id:int|None=None,offset:int=0,limit:int=100,u=Depends(a.current),db=Depends(get_db)):
    return db.scalars(s.assets(db,u,a.role_of(db,u),q,status,category_id).offset(max(0,offset)).limit(max(1,min(limit,100)))).all()
@app.get('/api/assets/{key}',response_model=AssetOut)
def detail(key:int,u=Depends(a.current),db=Depends(get_db)):
    item=db.scalar(s.assets(db,u,a.role_of(db,u)).where(Asset.id==key))
    if not item: raise HTTPException(404,'Запис не знайдено')
    return item
@app.post('/api/assets',response_model=AssetOut,status_code=201)
def create(data:AssetIn,u=Depends(staff),db=Depends(get_db)): return s.write_asset(db,data)
@app.put('/api/assets/{key}',response_model=AssetOut)
def update(key:int,data:AssetIn,u=Depends(staff),db=Depends(get_db)): return s.write_asset(db,data,key)
@app.delete('/api/assets/{key}',status_code=204)
def delete(key:int,u=Depends(admin),db=Depends(get_db)): s.delete_asset(db,key); return Response(status_code=204)
@app.get('/api/users',response_model=list[UserOut])
def users(u=Depends(staff),db=Depends(get_db)): return [a.public(db,x) for x in db.scalars(select(User)).all()]
@app.put('/api/users/{key}/role',response_model=UserOut)
def change_role(key:int,data:RoleChange,u=Depends(admin),db=Depends(get_db)):
    if key==u.id: raise HTTPException(409,'Не можна змінити власну роль')
    target=s.find(db,User,key); target.role_id=db.scalar(select(Role).where(Role.name==data.role)).id
    return a.public(db,s.save(db,target))
@app.get('/api/assignments',response_model=list[AssignmentOut])
def assignments(u=Depends(a.current),db=Depends(get_db)):
    stmt=select(Assignment)
    if a.role_of(db,u)=='employee': stmt=stmt.where(Assignment.user_id==u.id)
    return db.scalars(stmt.order_by(Assignment.id)).all()
@app.post('/api/assignments',response_model=AssignmentOut,status_code=201)
def assign(data:AssignmentIn,u=Depends(staff),db=Depends(get_db)): return s.assign(db,data)
@app.put('/api/assignments/{key}/return',response_model=AssignmentOut)
def return_asset(key:int,u=Depends(staff),db=Depends(get_db)):
    item=s.find(db,Assignment,key)
    if item.returned_at: raise HTTPException(409,'Вже повернуто')
    item.returned_at=s.now(); return s.save(db,item)
@app.get('/api/incidents',response_model=list[IncidentOut])
def incidents(u=Depends(a.current),db=Depends(get_db)):
    stmt=select(Incident)
    if a.role_of(db,u)=='employee': stmt=stmt.join(Assignment).where(Assignment.user_id==u.id)
    return db.scalars(stmt.order_by(Incident.id)).all()
@app.post('/api/incidents',response_model=IncidentOut,status_code=201)
def incident(data:IncidentIn,u=Depends(a.current),db=Depends(get_db)): return s.incident(db,data,u)
@app.put('/api/incidents/{key}',response_model=IncidentOut)
def change_incident(key:int,data:IncidentChange,u=Depends(staff),db=Depends(get_db)):
    item=s.find(db,Incident,key); item.status=data.status; return s.save(db,item)
