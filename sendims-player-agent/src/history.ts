import type {Chat} from './types'
const name='sdbf-public-conversations'
function useStore<T>(mode:IDBTransactionMode,action:(s:IDBObjectStore)=>IDBRequest<T>){
  return new Promise<T>((resolve,reject)=>{
    const open=indexedDB.open(name,1)
    open.onerror=()=>reject(open.error)
    open.onupgradeneeded=()=>open.result.createObjectStore('chats',{keyPath:'id'})
    open.onsuccess=()=>{
      const db=open.result,tx=db.transaction('chats',mode)
      const request=action(tx.objectStore('chats'))
      tx.oncomplete=()=>{db.close();resolve(request.result)}
      tx.onabort=()=>{db.close();reject(tx.error)}
    }
  })
}
export const loadHistory=()=>useStore<Chat[]>('readonly',s=>s.getAll())
export const saveChat=(chat:Chat)=>useStore('readwrite',s=>s.put(JSON.parse(JSON.stringify(chat))))
export const forget=(id:string)=>useStore('readwrite',s=>s.delete(id))
export const clearHistory=()=>useStore('readwrite',s=>s.clear())
