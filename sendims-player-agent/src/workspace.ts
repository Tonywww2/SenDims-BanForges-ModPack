import {isAllowed, type Hit,type Mount,type Request,type Workspace} from './types'
export type Results = {hits:Hit[];note:string}
export class WorkspaceClient{
  private worker=new Worker(new URL('./workspace.worker.ts',import.meta.url),{type:'module'})
  private next=0
  private callbacks=new Map<number,{resolve:(value:any)=>void;reject:(e:Error)=>void}>()
  constructor(){
    this.worker.onmessage=({data})=>{
      const task=this.callbacks.get(data.id)
      if(!task)return
      this.callbacks.delete(data.id)
      if(data.error)task.reject(new Error(data.error))
      else task.resolve(data.out)
    }
    this.worker.onerror=()=>this.close('工作区无法启动，请检查浏览器是否支持 Web Worker。')
  }
  private send<T>(msg:object,signal?:AbortSignal){
    return new Promise<T>((resolve,reject)=>{
      if(signal?.aborted)return reject(signal.reason)
      const id=++this.next
      const cancel=()=>{this.callbacks.delete(id);this.worker.postMessage({cancel:id});reject(signal?.reason)}
      signal?.addEventListener('abort',cancel,{once:true})
      const clear=()=>signal?.removeEventListener('abort',cancel)
      this.callbacks.set(id,{resolve:v=>{clear();resolve(v)},reject:e=>{clear();reject(e)}})
      try{this.worker.postMessage({id,...msg})}
      catch{this.callbacks.delete(id);clear();reject(new Error('此浏览器不支持目录授权，请改用文件夹选择。'))}
    })
  }
  open(mount:Mount={}){return this.send<Workspace>({mount})}
  query(request:Request,signal:AbortSignal){return this.send<Results>({request},signal)}
  close(message='工作区已切换'){
    this.worker.terminate()
    for(const cb of this.callbacks.values())cb.reject(new Error(message))
    this.callbacks.clear()
  }
}
export function filterFiles(files:FileList){
  return Array.from(files,file=>({file,path:file.webkitRelativePath.split('/').slice(1).join('/')})).filter(f=>isAllowed(f.path))
}
