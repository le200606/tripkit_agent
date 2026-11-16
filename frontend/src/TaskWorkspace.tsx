import {useEffect,useRef,useState} from 'react';
import {api} from './api';
import {TaskForm} from './TaskForm';
import type {MaterialDocument,PackageResult,Task,Trip} from './types';

const labels:Record<string,string>={rail_ticket:'高铁票',flight_document:'飞机凭证',lodging_invoice:'住宿发票',lodging_detail:'住宿明细',conference_notice:'会议通知',training_notice:'培训通知',local_transport_invoice:'市内交通凭证',payment_proof:'支付凭证',other:'其他附件'};
const typeFields:Record<string,string[]>={rail_ticket:['passenger_name','travel_date','origin_station','destination_station'],flight_document:['passenger_name','travel_date','origin_location','destination_location'],lodging_invoice:['merchant_name'],lodging_detail:['guest_name','hotel_name','hotel_city','stay_start','stay_end'],conference_notice:['activity_title','activity_city','activity_start','activity_end'],training_notice:['activity_title','activity_city','activity_start','activity_end'],local_transport_invoice:['service_date','merchant_name']};
const fieldLabels:Record<string,string>={passenger_name:'乘客姓名',travel_date:'出行日期',origin_station:'出发车站',destination_station:'到达车站',origin_location:'出发机场',destination_location:'到达机场',merchant_name:'商户名称',guest_name:'入住人',hotel_name:'酒店名称',hotel_city:'酒店城市',stay_start:'入住日期',stay_end:'离店日期',activity_title:'活动名称',activity_city:'活动城市',activity_start:'活动开始日期',activity_end:'活动结束日期',service_date:'服务日期',amount:'金额',invoice_number:'发票号码',issue_date:'开票日期'};
const states:Record<string,string>={missing:'缺失',satisfied:'已满足',pending_confirmation:'待确认',optional:'可选'};
export function TaskWorkspace({initial}:{initial:Task}){
 const [task,setTask]=useState(initial),[error,setError]=useState(''),[uploading,setUploading]=useState(false);
 const [building,setBuilding]=useState(false),[downloadUrl,setDownloadUrl]=useState<string|null>(null);
 const [preview,setPreview]=useState<string|null>(null);const picker=useRef<HTMLInputElement>(null);
 const [editId,setEditId]=useState<string|null>(null),[editType,setEditType]=useState('other'),[editFields,setEditFields]=useState<Record<string,string>>({}),[assignment,setAssignment]=useState(''),[saving,setSaving]=useState(false);
 const [editingTrip,setEditingTrip]=useState(false);
 const dialogRef=useRef<HTMLDivElement>(null);
 const busy=uploading||building||saving||['queued','processing'].includes(task.batch_state);
 const edited=task.documents.find(d=>d.id===editId);
 useEffect(()=>{if(!preview&&!editId)return;
  const trigger=document.activeElement as HTMLElement|null,previousOverflow=document.body.style.overflow;document.body.style.overflow='hidden';
  const frame=requestAnimationFrame(()=>dialogRef.current?.querySelector<HTMLButtonElement>('button')?.focus());
  function keydown(e:KeyboardEvent){if(e.key==='Escape'){e.preventDefault();setPreview(null);setEditId(null);return;}if(e.key!=='Tab')return;
   const elements=Array.from(dialogRef.current?.querySelectorAll<HTMLElement>('button:not(:disabled),input:not(:disabled),select:not(:disabled),summary,a[href],iframe')||[]).filter(el=>el.offsetParent!==null);
   const first=elements[0],last=elements.at(-1);if(e.shiftKey&&document.activeElement===first){e.preventDefault();last?.focus();}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first?.focus();}}
  document.addEventListener('keydown',keydown);return()=>{cancelAnimationFrame(frame);document.body.style.overflow=previousOverflow;document.removeEventListener('keydown',keydown);if(trigger?.isConnected)trigger.focus();};
 },[preview,editId]);
 function openEditor(doc:MaterialDocument){if(!doc.recognition)return;setEditId(doc.id);setEditType(doc.recognition.material_type);setEditFields(Object.fromEntries(Object.entries(doc.recognition.fields).map(([k,v])=>[k,v??''])));setAssignment(doc.assignment_confirmation.requirement_key||task.matches.find(m=>m.document_id===doc.id)?.requirement_key||'');}
 async function modifyDocument(body:object){if(!edited||busy)return;setSaving(true);setError('');setDownloadUrl(null);try{setTask(await api<Task>('/documents/'+edited.id,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({task_id:task.id,...body})}));}catch(e){setError(String(e));}finally{setSaving(false);}}
 useEffect(()=>{if(!busy)return;let cancelled=false;
 const timer=window.setInterval(async()=>{try{const next=await api<Task>('/tasks/'+task.id);if(!cancelled)setTask(next);}catch(e){if(!cancelled)setError(String(e));}},1000);
 return()=>{cancelled=true;window.clearInterval(timer);};},[busy,task.id]);
 async function upload(files:FileList|null){if(!files||busy)return;setUploading(true);setError('');setDownloadUrl(null);const data=new FormData();for(const file of Array.from(files))data.append('files',file);
 try{await api('/tasks/'+task.id+'/documents',{method:'POST',body:data});setTask(await api<Task>('/tasks/'+task.id));}catch(e){setError(String(e));}finally{setUploading(false);if(picker.current)picker.current.value='';}}
 const c=task.completeness;
 async function generate(){setBuilding(true);setError('');setDownloadUrl(null);try{const result=await api<PackageResult>('/tasks/'+task.id+'/packages',{method:'POST'});setDownloadUrl(result.download_url);}catch(e){setError(String(e));}finally{setBuilding(false);}}
 async function saveTrip(trip:Trip){setSaving(true);setError('');try{const next=await api<Task>('/tasks/'+task.id,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(trip)});setTask(next);setDownloadUrl(null);setEditingTrip(false);}finally{setSaving(false);}}
 if(editingTrip)return <TaskForm initial={task.trip} onSubmit={saveTrip} onCancel={()=>setEditingTrip(false)}/>;
 const tripLabel=task.trip.trip_type==='training'?'培训差旅':task.trip.trip_type==='business'?'一般公务差旅':'会议差旅';
 const missing=task.requirements.filter(r=>r.required&&r.status==='missing');
 const statusTitle=building?'正在整理材料包':saving?'正在重新核对材料':busy?'正在识别本批材料':downloadUrl?'材料包已生成':c.can_package?'材料已齐全，可以打包':task.documents.length===0?'先上传本次差旅材料':c.pending_keys.length?`有 ${c.pending_keys.length} 项材料待确认`:missing.length===1?`还缺${missing[0].label}`:`还缺 ${missing.length} 项必需材料`;
 const tone=busy?'processing':c.can_package?'complete':task.documents.length===0?'empty':'attention';
 return <main><div inert={Boolean(preview||edited)}><a className="skip-link" href="#materials">跳到材料清单</a>
 <header className="page-heading"><div><p className="app-name">差旅材料核对台</p><h1>差旅材料工作台</h1><p>{task.trip.traveler_name} · {task.trip.destination_city}{tripLabel}<span className="trip-dates">{task.trip.start_date} — {task.trip.end_date}</span></p></div><div className="header-actions"><small>Demo 制度 v1</small><button className="secondary" disabled={busy} onClick={()=>{setEditId(null);setPreview(null);setEditingTrip(true);}}>修改差旅</button></div></header>
 <section className={'status-banner '+tone} role="status" aria-live="polite"><span className="status-icon" aria-hidden="true">{busy?'…':c.can_package?'✓':task.documents.length===0?'↑':'!'}</span><div><h2>{statusTitle}</h2><p>{busy?'本批材料处理中，完成后可继续操作':downloadUrl?'原件已分类整理，下载后即可查看材料清单。':c.can_package?'所有必需材料均已满足，生成按类别整理的 ZIP。':c.pending_keys.length?'已有候选材料，请对照原件修正字段或确认归属。':'上传文本 PDF，系统会按正文识别并核对本次材料。'}</p></div><span className="completion-count">{c.satisfied_total}<small> / {c.required_total} 项</small></span></section>
 {error&&<p role="alert" className="error">{error}</p>}<div className="workspace"><section id="materials" tabIndex={-1} className="checklist"><h2>本次应有材料 <strong>{c.satisfied_total}/{c.required_total}</strong></h2><p className="section-note">按本次差旅生成；可选材料不影响齐套。</p>
 {c.warnings.map((warning,i)=><p className="notice" key={'warning-'+i}>{warning}</p>)}
 {task.requirements.map(r=><article key={r.key} className={'requirement '+r.status}><div className="requirement-line"><b><span className="requirement-icon" aria-hidden="true">{r.status==='satisfied'?'✓':r.status==='optional'?'○':'!'}</span>{r.label}</b><span className="state-label">{states[r.status]}</span></div>
 {task.advice.filter(a=>a.requirement_key===r.key).map((a,i)=><div className="advice" key={i}><p>缺什么：{a.missing_what}</p><p>为什么：{a.why_needed}</p><p>怎么补：{a.how_to_supply}</p><small>依据：{a.clause_ids.join('、')}</small></div>)}</article>)}
 </section><section className="files-panel"><h2>已上传 PDF <strong>{task.documents.length}份</strong></h2><p className="section-note">保留原件，无需预先分类或重命名。</p><div className={'dropzone '+(busy?'disabled':'')} onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();void upload(e.dataTransfer.files);}}>
 <p>{busy?'本批材料处理中，完成后可继续操作':'拖入多个文本 PDF，无需分类或重命名'}</p><button disabled={busy} onClick={()=>picker.current?.click()}>选择或补充 PDF</button><input ref={picker} hidden type="file" accept="application/pdf" multiple onChange={e=>void upload(e.target.files)}/></div>
 {busy&&<p role="status">正在处理 {task.progress.completed}/{task.progress.total} 份材料</p>}
 {task.documents.length===0&&<div className="empty-files"><span aria-hidden="true">PDF</span><h3>还没有上传材料</h3><p>可一次选择多份文本 PDF，识别结果会显示在这里。</p></div>}
 {task.documents.map(d=><article key={d.id} className="document"><div className="file-heading"><span className="pdf-mark" aria-hidden="true">PDF</span><div><b>{d.original_name}</b><p>{d.recognition?labels[d.recognition.material_type]||d.recognition.material_type:d.processing_state==='failed'?'! 识别失败':d.processing_state==='completed'?'✓ 已处理':'… 正在读取与识别'}</p></div></div>
 {d.recognition&&<><p>{task.matches.filter(m=>m.document_id===d.id).map(m=>task.requirements.find(r=>r.key===m.requirement_key)?.label).join('、')||'未匹配清单项'}</p><details><summary>查看识别字段</summary>{Object.entries(d.recognition.fields).map(([k,v])=><p key={k}>{k}：{v??'未读取'}</p>)}<pre>{JSON.stringify(d.recognition.evidence,null,2)}</pre></details></>}
 {d.error&&<p className="error">{d.error}</p>}<button className="secondary" onClick={()=>setPreview(d.id)}>预览 PDF</button>{d.recognition&&<button className="secondary" style={{marginLeft:8}} onClick={()=>openEditor(d)}>核对与修正</button>}</article>)}
 </section></div><footer><div><b>{building?'正在生成材料包':busy?'材料处理中':downloadUrl?'材料包已就绪':c.can_package?'材料齐全，可生成材料包':`已满足 ${c.satisfied_total}/${c.required_total} 项必需材料`}</b><small>本项目判断材料齐套与归属，不判断最终财务报销合规性。</small></div><div className="footer-actions"><button disabled={busy||!c.can_package} onClick={()=>void generate()}>{building?'正在生成…':'生成材料包'}</button>{downloadUrl&&<a className="download-link" href={downloadUrl} download>下载材料包</a>}</div></footer></div>
 {preview&&<div ref={dialogRef} className="modal" role="dialog" aria-modal="true" aria-label="PDF原件预览"><header><h2>PDF 原件</h2><button className="secondary" onClick={()=>setPreview(null)}>关闭预览</button></header><iframe title="PDF原件预览" src={`/api/v1/documents/${preview}/content?task_id=${task.id}`}/></div>}
 {edited&&<div ref={dialogRef} className="modal document-editor" role="dialog" aria-modal="true" aria-label="材料识别与归属"><header><div><h2>核对材料</h2><p>{edited.original_name}</p></div><button className="secondary" onClick={()=>setEditId(null)}>关闭详情</button></header><div className="editor-body"><iframe title="核对PDF原件" src={`/api/v1/documents/${edited.id}/content?task_id=${task.id}`}/><section><h3>修正识别内容</h3><p>对照原件修改；字段修正后先保存，再确认归属。</p><label>材料类型<select aria-label="材料类型" disabled={busy} value={editType} onChange={e=>setEditType(e.target.value)}>{Object.entries(labels).map(([key,label])=><option key={key} value={key}>{label}</option>)}</select></label>
 {[...new Set([...(typeFields[editType]||[]),...Object.keys(editFields)])].map(key=><label key={key}>{fieldLabels[key]||key}<input aria-label={fieldLabels[key]||key} disabled={busy} value={editFields[key]??''} onChange={e=>setEditFields({...editFields,[key]:e.target.value})}/></label>)}
 <button disabled={busy} onClick={()=>void modifyDocument({material_type:editType,fields:Object.fromEntries(Object.entries(editFields).map(([key,value])=>[key,value===''?null:value]))})}>保存修正</button>
 <h3>确认材料归属</h3><p>必要字段缺失时，请先修正；归属确认不会补齐缺失内容。</p><label>对应清单项<select aria-label="对应清单项" disabled={busy} value={assignment} onChange={e=>setAssignment(e.target.value)}><option value="">请选择清单项</option>{task.matches.filter(m=>m.document_id===edited.id).map(m=><option key={m.requirement_key} value={m.requirement_key}>{task.requirements.find(r=>r.key===m.requirement_key)?.label}</option>)}</select></label>
 {edited.assignment_confirmation.requirement_key&&<p>已确认：{task.requirements.find(r=>r.key===edited.assignment_confirmation.requirement_key)?.label||edited.assignment_confirmation.requirement_key}</p>}
 <button disabled={busy||!assignment} onClick={()=>void modifyDocument({assignment_confirmation:{requirement_key:assignment}})}>确认归属</button><details><summary>查看原始识别</summary><pre>{JSON.stringify(edited.raw_recognition,null,2)}</pre></details></section></div></div>}</main>;
}
