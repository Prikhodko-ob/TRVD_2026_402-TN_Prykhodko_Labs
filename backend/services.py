from datetime import datetime, timezone
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from .db import Asset, Category, Assignment, Incident, User, Role

def now(): return datetime.now(timezone.utc).isoformat()
def find(db, model, key):
    item = db.get(model, key)
    if item is None: raise HTTPException(404, 'Запис не знайдено')
    return item
def save(db, item):
    db.add(item)
    try: db.commit(); db.refresh(item)
    except IntegrityError:
        db.rollback(); raise HTTPException(409, 'Конфлікт даних або дубль')
    return item
def active(db, key):
    return db.scalar(select(Assignment).where(Assignment.asset_id==key, Assignment.returned_at.is_(None)))
def assets(db, user, role, q='', status='', category_id=None):
    stmt = select(Asset)
    if role == 'employee':
        stmt = stmt.join(Assignment).where(Assignment.user_id==user.id, Assignment.returned_at.is_(None))
    if q: stmt = stmt.where(or_(Asset.name.ilike('%'+q+'%'), Asset.inventory_no.ilike('%'+q+'%')))
    if status: stmt = stmt.where(Asset.status==status)
    if category_id: stmt = stmt.where(Asset.category_id==category_id)
    return stmt.order_by(Asset.id)
def write_asset(db, data, key=None):
    find(db, Category, data.category_id)
    item = find(db, Asset, key) if key is not None else Asset()
    if key is not None and data.status=='retired' and active(db,key):
        raise HTTPException(409,'Спочатку поверніть обладнання')
    for k,v in data.model_dump().items(): setattr(item,k,v)
    return save(db,item)
def delete_asset(db,key):
    item=find(db,Asset,key)
    if db.scalar(select(Assignment.id).where(Assignment.asset_id==key).limit(1)):
        raise HTTPException(409,'Обладнання має історію призначень')
    db.delete(item); db.commit()
def assign(db,data):
    item=find(db,Asset,data.asset_id); find(db,User,data.user_id)
    if item.status!='working' or active(db,item.id): raise HTTPException(409,'Обладнання недоступне для видачі')
    return save(db,Assignment(**data.model_dump(),assigned_at=now()))
def incident(db,data,user):
    a=find(db,Assignment,data.assignment_id)
    if a.user_id!=user.id or a.returned_at: raise HTTPException(403,'Потрібне власне активне призначення')
    return save(db,Incident(**data.model_dump(),created_at=now()))
