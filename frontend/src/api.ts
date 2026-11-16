export async function api<T>(path:string, options?:RequestInit):Promise<T>{
  const r=await fetch('/api/v1'+path,options);
  if(!r.ok){const error=await r.json();throw new Error(typeof error.detail==='string'?error.detail:error.message||'操作失败，请检查输入');}
  return r.json();
}
