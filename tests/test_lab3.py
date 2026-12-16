import os, tempfile
from pathlib import Path
from fastapi.testclient import TestClient

# Run separately from test_api.py because the database engine is initialized on import.
def test_crud():
    with tempfile.TemporaryDirectory() as work:
        os.environ['DATABASE_URL']='sqlite:///'+str(Path(work)/'lab3.db')
        os.environ['ADMIN_EMAIL']='admin@example.com'
        os.environ['ADMIN_PASSWORD']='LabTest_2026!'
        from backend.main import app
        with TestClient(app) as c:
            login=c.post('/api/auth/login',json={'email':os.environ['ADMIN_EMAIL'],'password':os.environ['ADMIN_PASSWORD']})
            assert login.status_code==200
            headers={'Authorization':'Bearer '+login.json()['access_token']}
            def check(method,path,expected,**kwargs):
                r=c.request(method,path,headers=headers,**kwargs)
                assert r.status_code==expected,(path,r.status_code,r.text)
                print(f'{method} {path} -> {r.status_code}')
                return r.json() if r.content else None
            schema=check('GET','/openapi.json',200)
            assert '/api/assets' in schema['paths'] and 'AssetOut' in schema['components']['schemas']
            categories=check('GET','/api/categories',200)
            data={'category_id':categories[0]['id'],'inventory_no':'LAB3-001','name':'Ноутбук','status':'working','description':'Тестовий запис'}
            a=check('POST','/api/assets',201,json=data)
            key=a['id']; path=f'/api/assets/{key}'
            assert check('GET',path,200)==a
            assert a in check('GET','/api/assets?q=LAB3-001',200)
            assert a in check('GET','/api/assets?status=working',200)
            assert check('PUT',path,200,json={**data,'status':'repair'})['status']=='repair'
            check('POST','/api/assets',409,json=data)
            check('POST','/api/assets',422,json={**data,'name':''})
            check('POST','/api/assets',422,json={**data,'status':'invalid'})
            check('POST','/api/assets',404,json={**data,'category_id':999999})
            check('DELETE',path,204)
            check('GET',path,404)
