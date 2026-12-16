const BASE = 'http://' + location.hostname + ':8000/api';
export const session = {
  get token(){return sessionStorage.getItem('asset_token')||''},
  set(token){sessionStorage.setItem('asset_token',token)},
  clear(){sessionStorage.removeItem('asset_token')}
};
export async function api(path,method='GET',body){
  const headers={'Content-Type':'application/json'};
  if(session.token) headers.Authorization='Bearer '+session.token;
  let r;
  try { r=await fetch(BASE+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)}); }
  catch { throw Error('Не вдалося підключитися до API'); }
  if(r.status===401 && path!=='/auth/login'){session.clear();window.dispatchEvent(new Event('session-expired'));}
  if(r.status===204)return null;
  let data;
  try {data=await r.json();} catch {throw Error('Некоректна відповідь сервера ('+r.status+')');}
  if(!r.ok)throw Error(Array.isArray(data.detail)?data.detail.map(x=>x.msg).join('; '):data.detail||'Помилка сервера');
  return data;
}
