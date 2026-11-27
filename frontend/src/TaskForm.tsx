import {useState} from 'react';
import {api} from './api';
import {CitySelector} from './CitySelector';
import type {Task,Trip} from './types';

export function TaskForm({onCreated,initial,onSubmit,onCancel}:{onCreated?:(task:Task)=>void;initial?:Trip;onSubmit?:(trip:Trip)=>Promise<void>;onCancel?:()=>void}){
 const [trip,setTrip]=useState<Trip>(initial??{traveler_name:'',trip_type:'conference',activity_title:'',origin_city:'',destination_city:'',start_date:'',end_date:'',outbound_mode:'rail',return_mode:'rail',has_lodging:true,has_local_transport:false});
 const [error,setError]=useState('');const [busy,setBusy]=useState(false);
 function field(key:keyof Trip,label:string,type='text',required=true){return <label>{label}<input required={required} type={type} value={String(trip[key])} onChange={e=>setTrip({...trip,[key]:e.target.value})}/></label>;}
 function city(key:'origin_city'|'destination_city',label:string){return <CitySelector label={label} value={trip[key]} onChange={value=>setTrip({...trip,[key]:value})}/>;}
 function mode(key:'outbound_mode'|'return_mode',label:string){return <label>{label}<select aria-label={label} value={trip[key]} onChange={e=>setTrip({...trip,[key]:e.target.value})}><option value="rail">高铁</option><option value="flight">飞机</option></select></label>;}
 return <main className="form"><p className="form-kicker">差旅材料 · 行程登记</p><h1>{initial?'修改差旅信息':'创建差旅任务'}</h1><p>{initial?'修改后将重新核对材料并清除归属确认，原始文件和内容修正保留。':'填写行程后生成清单，再上传 PDF 核对材料'}</p><form onSubmit={async e=>{e.preventDefault();if(!trip.origin_city||!trip.destination_city){setError('请选择出发城市和目的城市');return;}if(trip.origin_city===trip.destination_city){setError('出发城市和目的城市不能相同');return;}setError('');setBusy(true);try{if(onSubmit)await onSubmit(trip);else onCreated?.(await api<Task>('/tasks',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(trip)}));}catch(e){setError(String(e));}finally{setBusy(false);}}}>
 <label>差旅类型<select aria-label="差旅类型" value={trip.trip_type} onChange={e=>setTrip({...trip,trip_type:e.target.value})}><option value="conference">会议</option><option value="business">一般公务</option><option value="training">培训</option></select></label>
 {mode('outbound_mode','往程方式')}{mode('return_mode','返程方式')}
 <label><input type="checkbox" checked={trip.has_lodging} onChange={e=>setTrip({...trip,has_lodging:e.target.checked})}/>是否住宿</label>
 <label><input type="checkbox" checked={trip.has_local_transport} onChange={e=>setTrip({...trip,has_local_transport:e.target.checked})}/>是否申报市内交通</label>
 {field('traveler_name','出差人')}{field('activity_title','活动名称','text',trip.trip_type!=='business')}{city('origin_city','出发城市')}{city('destination_city','目的城市')}{field('start_date','开始日期','date')}{field('end_date','结束日期','date')}
 <p>{trip.trip_type==='business'?'一般公务':trip.trip_type==='training'?'培训差旅':'会议差旅'} · {trip.outbound_mode==='rail'&&trip.return_mode==='rail'?'高铁往返':`往程${trip.outbound_mode==='flight'?'飞机':'高铁'} / 返程${trip.return_mode==='flight'?'飞机':'高铁'}`} · {trip.has_lodging?'有住宿':'无住宿'} · {trip.has_local_transport?'已申报市内交通':'未申报市内交通'}</p><p>材料要求将根据差旅类型、交通方式和住宿情况生成</p>
 {error&&<p role="alert" className="error">{error}</p>}<div className="form-actions"><button disabled={busy}>{initial?(busy?'正在保存…':'保存修改'):(busy?'正在创建…':'创建差旅任务')}</button>{onCancel&&<button type="button" className="secondary" style={{marginLeft:8}} disabled={busy} onClick={onCancel}>返回工作台</button>}</div></form></main>;
}
