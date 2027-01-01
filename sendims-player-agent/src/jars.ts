// Inspect a classic ZIP directory, then inflate just one bounded text entry.
// Never load a class or unpack a JAR into the host filesystem.
export type Entry = {path:string;method:number;offset:number;packed:number;size:number;crc:number}
const text = new TextDecoder('utf-8',{fatal:true})
const view=async (file:Blob,at:number,n:number)=>new DataView(await file.slice(at,at+n).arrayBuffer())
const allowed=/^(?:assets\/[\w.-]+\/lang\/zh_cn\.json|data\/[\w.-]+\/(?:recipes|loot_tables|tags|forge\/biome_modifier|worldgen)\/[\w/.-]+\.json|META-INF\/mods\.toml|fabric\.mod\.json|[\w.-]*mixins?[\w.-]*\.json)$/
const failure=()=>new Error('JAR 的 ZIP 目录不受支持或已损坏')
export async function directory(file:File){
  const tail=await view(file,Math.max(0,file.size-65557),65557)
  let end=tail.byteLength-22
  while(end>=0 && (tail.getUint32(end,true)!==0x06054b50||end+22+tail.getUint16(end+20,true)!==tail.byteLength))end--
  if(end<0)throw failure()
  const length=tail.getUint32(end+12,true),start=tail.getUint32(end+16,true)
  if(length>12*1024*1024||start+length>file.size||tail.getUint16(end+10,true)===65535)throw failure()
  const index=await view(file,start,length)
  const entries:Entry[]=[]
  for(let i=0;i<length;){
    if(i+46>length||index.getUint32(i,true)!==0x02014b50)throw failure()
    const n=index.getUint16(i+28,true),method=index.getUint16(i+10,true)
    const path=text.decode(new Uint8Array(index.buffer,i+46,n))
    const packed=index.getUint32(i+20,true),size=index.getUint32(i+24,true)
    if(allowed.test(path)&&!path.includes('..')&&(method===0||method===8)&&!(index.getUint16(i+8,true)&1)&&size<=2000000&&packed<=2100000){
      entries.push({path,method,packed,size,offset:index.getUint32(i+42,true),crc:index.getUint32(i+16,true)})
    }
    i+=46+n+index.getUint16(i+30,true)+index.getUint16(i+32,true)
  }
  return entries
}
const crcTable=Uint32Array.from({length:256},(_,v)=>{
  for(let i=0;i<8;i++)v=(v>>>1)^((v&1)?0xedb88320:0)
  return v
})
export async function readEntry(file:File,e:Entry){
  const h=await view(file,e.offset,30)
  if(h.getUint32(0,true)!==0x04034b50)throw failure()
  const start=e.offset+30+h.getUint16(26,true)+h.getUint16(28,true)
  if(start+e.packed>file.size)throw failure()
  const raw=file.slice(start,start+e.packed).stream()
  const reader=(e.method===8?raw.pipeThrough(new DecompressionStream('deflate-raw')):raw).getReader()
  const bytes=new Uint8Array(e.size)
  let n=0,crc=0xffffffff
  for(;;){
    const chunk=await reader.read()
    if(chunk.done)break
    if(n+chunk.value.length>e.size){await reader.cancel();throw failure()}
    for(const byte of chunk.value)crc=(crc>>>8)^crcTable[(crc^byte)&255]
    bytes.set(chunk.value,n)
    n+=chunk.value.length
  }
  if(n!==e.size||((crc^0xffffffff)>>>0)!==e.crc)throw failure()
  return text.decode(bytes)
}
