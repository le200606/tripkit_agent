import {useEffect,useId,useRef,useState} from 'react';
import regions from './regions.json';

const provinces=regions.map(p=>({...p,children:[...p.children].sort((a,b)=>a.name.localeCompare(b.name,'zh-Hans-u-co-pinyin'))}));
const normalize=(name:string)=>name.trim().replace(/市$/,'');

export function CitySelector({label,value,onChange}:{label:string;value:string;onChange:(value:string)=>void}){
 const id=useId(),root=useRef<HTMLDivElement>(null),trigger=useRef<HTMLButtonElement>(null);
 const selected=provinces.find(p=>p.children.some(c=>normalize(c.name)===normalize(value)));
 const city=selected?.children.find(c=>normalize(c.name)===normalize(value));
 const [open,setOpen]=useState(false),[provinceCode,setProvinceCode]=useState(selected?.code||'');
 const active=provinces.find(p=>p.code===provinceCode);
 useEffect(()=>{
  if(!open)return;
  function outside(e:PointerEvent){if(!root.current?.contains(e.target as Node))setOpen(false);}
  document.addEventListener('pointerdown',outside);
  root.current?.querySelectorAll<HTMLButtonElement>('[aria-pressed="true"]').forEach(button=>button.scrollIntoView({block:'nearest'}));
  return()=>document.removeEventListener('pointerdown',outside);
 },[open]);
 function close(){setOpen(false);trigger.current?.focus();}
 function arrow(e:React.KeyboardEvent<HTMLDivElement>){
  if(e.key==='Escape'){e.stopPropagation();e.preventDefault();close();}
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){
   if(e.target===trigger.current){e.preventDefault();setOpen(true);requestAnimationFrame(()=>root.current?.querySelector<HTMLButtonElement>('.province-list button[aria-pressed="true"], .province-list button')?.focus());return;}
   const target=e.target as HTMLElement;
   const buttons=Array.from(target.parentElement?.querySelectorAll<HTMLButtonElement>('button')||[]);
   const index=buttons.indexOf(target as HTMLButtonElement);
   if(index>=0){e.preventDefault();buttons[(index+(e.key==='ArrowDown'?1:-1)+buttons.length)%buttons.length]?.focus();}
  }
  if(e.key==='ArrowRight'&&(e.target as HTMLElement).closest('.province-list')){e.preventDefault();root.current?.querySelector<HTMLButtonElement>('.city-list button')?.focus();}
  if(e.key==='ArrowLeft'&&(e.target as HTMLElement).closest('.city-list')){e.preventDefault();root.current?.querySelector<HTMLButtonElement>('.province-list button[aria-pressed="true"]')?.focus();}
 }
 return <div className="city-control" ref={root} onKeyDown={arrow}>
  <label id={id+'-label'} htmlFor={id}>{label}</label>
  <div className="city-input-row"><button ref={trigger} id={id} type="button" role="combobox" aria-label={label} aria-required="true" aria-haspopup="dialog" aria-expanded={open} aria-controls={open?id+'-panel':undefined} className={'city-trigger '+(!value?'placeholder':'')} onClick={()=>{setProvinceCode(selected?.code||'');setOpen(!open);}}>
   <span>{value?(selected&&city?(selected.name===city.name?city.name:`${selected.name} / ${city.name}`):value):`请选择${label}`}</span><span aria-hidden="true">⌄</span>
  </button>{value&&<button className="city-clear" type="button" aria-label={'清空'+label} onClick={()=>{onChange('');setOpen(false);trigger.current?.focus();}}>×</button>}</div>
  {open&&<div id={id+'-panel'} className="city-panel" role="dialog" aria-label={label+'选择'}>
   <div className="city-panel-heading"><span>省级地区</span><span>城市 / 地区</span></div>
   <div className="city-columns"><div className="province-list" aria-label="省级地区">{provinces.map(p=><button key={p.code} type="button" aria-label={p.name} aria-pressed={p.code===provinceCode} onClick={()=>setProvinceCode(p.code)}><span className="province-initial" aria-hidden="true">{p.pinyin[0].toUpperCase()}</span><span>{p.name}</span><span aria-hidden="true">›</span></button>)}</div>
   <div className="city-list" aria-label="城市或地区">{active?active.children.map(c=><button key={c.code} type="button" aria-pressed={selected?.code===active.code&&city?.code===c.code} onClick={()=>{onChange(normalize(c.name));close();}}>{c.name}</button>):<p>请先选择省级地区</p>}</div></div>
  </div>}
 </div>;
}
