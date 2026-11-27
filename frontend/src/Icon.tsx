type IconName = 'check' | 'minus' | 'question' | 'upload' | 'file' | 'clock' | 'alert';
const paths: Record<IconName, string> = {
 check:'M4 8l3 3 5-6', minus:'M4 8h8', question:'M6 5.5a2 2 0 114 0c0 1.5-2 1.5-2 3M8 11.5v.5',
 upload:'M8 10V2m-3 3l3-3 3 3M3 10v3h10v-3',
 file:'M9 2H3v12h10V6L9 2zm0 0v4h4M5 9h6M5 11h4',
 clock:'M8 4v4l2 2M14 8A6 6 0 112 8a6 6 0 0112 0',
 alert:'M8 5v4m0 2v.5M8 2L1 14h14L8 2z',
};
export function Icon({name}:{name:IconName}){
 return <svg className="icon" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name]}/></svg>;
}
