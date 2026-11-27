export async function api<T>(path:string, options?:RequestInit):Promise<T>{
  const r=await fetch('/api/v1'+path,options);
  if(!r.ok){const error=await r.json();const validation=Array.isArray(error.detail)?error.detail[0]?.msg:undefined;throw new Error(typeof error.detail==='string'?error.detail:error.message||validation?.replace(/^Value error, /,'')||'操作失败，请检查输入');}
  return r.json();
}
