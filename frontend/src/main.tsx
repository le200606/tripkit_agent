import {useEffect,useRef,useState} from 'react';
import {createRoot} from 'react-dom/client';
import {TaskForm} from './TaskForm';
import {TaskWorkspace} from './TaskWorkspace';
import {api} from './api';
import type {Task} from './types';
import './styles.css';
function App(){const[task,setTask]=useState<Task|null>(null),[loading,setLoading]=useState(location.pathname.startsWith('/tasks/')),[error,setError]=useState('');
 const currentPath=useRef(location.pathname);currentPath.current=location.pathname;
 useEffect(()=>{let request:AbortController|undefined;
  function load(){request?.abort();setError('');const id=location.pathname.match(/^\/tasks\/([^/]+)$/)?.[1];
   if(!id){setTask(null);setLoading(false);return;}
   const current=request=new AbortController();setLoading(true);
   api<Task>('/tasks/'+id,{signal:current.signal}).then(next=>{if(!current.signal.aborted)setTask(next);})
    .catch(e=>{if(!current.signal.aborted)setError(String(e));})
    .finally(()=>{if(!current.signal.aborted)setLoading(false);});}
  function onNavigation(){if(location.pathname!==currentPath.current)load();}
  load();window.addEventListener('popstate',onNavigation);
  return()=>{request?.abort();window.removeEventListener('popstate',onNavigation);};},[]);
 if(loading)return <main>正在读取任务…</main>;if(error)return <main role="alert">{error}</main>;
 return task?<TaskWorkspace key={task.id} initial={task} onReturnCreate={()=>{history.pushState(null,'','/');window.dispatchEvent(new PopStateEvent('popstate'));}}/>:<TaskForm onCreated={t=>{history.pushState(null,'','/tasks/'+t.id);setTask(t);}}/>;
}createRoot(document.getElementById('root')!).render(<App/>);
