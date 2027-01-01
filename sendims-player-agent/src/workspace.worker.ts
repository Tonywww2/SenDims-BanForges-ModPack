import {unzipSync} from 'fflate'
import {aliases,isAllowed,RELEASE,SOURCES,type Hit,type Mount,type Origin,type Recipe,type Request,type Workspace} from './types'
import {directory,readEntry,type Entry} from './jars'

type Doc = {id:string;path:string;origin:Origin;text:string;lower:string}
const docs=new Map<string,Doc>(), jars=new Map<string,File>()
const names=new Map<string,Set<string>>()
const registered=new Map<string,Doc>()
const active=new Map<number,AbortController>()
const jarIndexes=new Map<File,Entry[]>()
const jarDocs=new Map<string,Doc>()
let seq=0,loaded=false,skipped=0,total=0,scanned=0
const warnings=new Set<string>()
const decoder=new TextDecoder()
const safe=(s:string)=>s.replaceAll('\r','').replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\u202a-\u202e\u2066-\u2069]/g,'')
const mask=(s:string)=>safe(s).split('\n').map(line=>
  /(?:passw(?:or)?d|private[ _-]?key|access[ _-]?token|api[ _-]?key|client[ _-]?secret|webhook|authorization\s*:|sk-or-|gh[pousr]_|[a-z]:[\\/]users[\\/]|\/(?:Users|home)\/[^/]+\/)/i.test(line)?'（已隐藏敏感行）':line
).join('\n')
function register(path:string,body:string,origin:Origin){
  const value=origin==='local'||origin==='jar'?mask(body):safe(body)
  const doc={id:'F'+ ++seq,path,text:value,lower:value.toLowerCase(),origin}
  docs.set(doc.id,doc)
  return doc
}
function lang(doc:Doc) {
  if(!doc.path.endsWith('/lang/zh_cn.json'))return
  try{
    const obj=JSON.parse(doc.text.replace(/^\s*\/\/[^\n]*/gm,'').replace(/,\s*}\s*$/,'}'))
    for(const [k,v] of Object.entries(obj)){
      if(typeof v!=='string'||v.length>60||!v)continue
      const m=/^(?:block|item|entity|effect|slash_art|special_effect|fluid|biome)\.([\w-]+)\.([\w/-]+)$/.exec(k)
      const name=v.replace(/§./g,'').trim().toLowerCase()
      if(!name)continue
      if(!names.has(name))names.set(name,new Set())
      names.get(name)!.add(m?m[1]+':'+m[2]:k)
    }
  }catch{warnings.add('部分语言文件格式不标准，仍可查原文。')}
}
async function loadPublic(key:keyof typeof SOURCES){
  const {rev,hash}=SOURCES[key]
  const res=await fetch(new URL('./data/'+key+'-'+rev.slice(0,8)+'.zip',self.location.origin+new URL('../',self.location.href).pathname))
  if(!res.ok)throw new Error('公开资料加载失败，请检查站点的 data 目录。')
  const buf=await res.arrayBuffer()
  const actual=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',buf)),x=>x.toString(16).padStart(2,'0')).join('')
  if(actual!==hash)throw new Error('公开资料校验失败，请刷新页面。')
  const files=unzipSync(new Uint8Array(buf))
  for(const [path,bytes] of Object.entries(files)){
    const doc=register(path,decoder.decode(bytes),key)
    lang(doc)
  }
}
async function addFile(path:string,file:File){
  if(!isAllowed(path))return
  if(path.startsWith('mods/')){
    if(jars.size<800&&file.size<512e6)jars.set(path.slice(5),file)
    else skipped++
    return
  }
  if(file.size>1500000||total+file.size>50e6||docs.size>=10000){skipped++;return}
  total+=file.size
  const doc=register(path,await file.text(),'local')
  lang(doc)
}
async function walk(folder:FileSystemDirectoryHandle,prefix=''){
  const roots=['kubejs','config','mods']
  const directories=['kubejs/server_scripts','kubejs/startup_scripts','kubejs/client_scripts','kubejs/common_scripts',
    'kubejs/mixin_scripts','kubejs/data','kubejs/assets','config/ftbquests/quests']
  for await(const child of (folder as FileSystemDirectoryHandle & {values():AsyncIterable<FileSystemHandle>}).values()){
    const path=prefix+child.name
    if(child.kind==='file'){
      if(isAllowed(path)) await addFile(path,await (child as FileSystemFileHandle).getFile())
    }else if(roots.includes(path)||directories.some(p=>p.startsWith(path+'/')||path===p||path.startsWith(p+'/'))){
      if(path.startsWith('kubejs/assets/')&&!/^kubejs\/assets\/[\w.-]+(?:\/lang)?$/.test(path))continue
      if(!path.startsWith('mods/')&&path.split('/').length<16&&!child.name.startsWith('.'))await walk(child as FileSystemDirectoryHandle,path+'/')
    }
  }
}
async function mount(m:Mount):Promise<Workspace>{
  const local=!!(m.directory||m.files)
  if(local){
    if(m.directory)await walk(m.directory)
    else for(const item of m.files||[])await addFile(item.path,item.file)
  }else await loadPublic('pack')
  const version=[...docs.values()].find(d=>d.path==='config/sdbf_version.txt')?.text.trim()
  if(!version||!/^([\w.-]){1,40}$/.test(version)||![...docs.values()].some(d=>d.path.startsWith('kubejs/'))){
    throw new Error('请选择含 config/sdbf_version.txt 和 kubejs 的游戏根目录。')
  }
  if(version===RELEASE)await loadPublic('sendims')
  else warnings.add('实例与公开版不同，未混用公开版特供源码。')
  if(local&&!jars.size)warnings.add('没有可用的顶层 JAR，无法核对模组资源。')
  if(skipped)warnings.add('受大小或数量限制，跳过 '+skipped+' 个文件。')
  return {local,version,files:docs.size,jars:jars.size,warnings:[...warnings]}
}
function getJarDoc(filename:string,path:string){
  return jarDocs.get(filename+'!/'+path)
}
async function entries(file:File){
  if(!jarIndexes.has(file))jarIndexes.set(file,await directory(file))
  return jarIndexes.get(file)!
}
async function inspect(file:File,e:Entry){
  const prev=getJarDoc(file.name,e.path)
  if(prev)return prev
  if(jarDocs.size>=1500||scanned+e.size>48000000)throw new Error('本次 JAR 读取达到上限，请重新选择目录。')
  const raw=await readEntry(file,e)
  scanned+=e.size
  const path=file.name+'!/'+e.path
  const doc=register(path,raw,'jar')
  jarDocs.set(path,doc)
  lang(doc)
  return doc
}
async function loadLanguages(signal:AbortSignal){
  if(!jars.size||loaded)return
  let errors=0
  for(const file of jars.values()){
    signal.throwIfAborted()
    try{
      for(const item of await entries(file))if(item.path.endsWith('/lang/zh_cn.json'))await inspect(file,item)
    }catch{errors++}
  }
  if(errors)warnings.add(errors+' 个 JAR 未完成语言检查。')
  signal.throwIfAborted()
  loaded=true
}
function shaped(doc:Doc,pos:number):Recipe|undefined{
  if(!doc.path.endsWith('.js'))return
  const start=doc.text.lastIndexOf('event.shaped(',pos)
  if(start<0||pos-start>1000||doc.text.slice(doc.text.lastIndexOf('\n',start)+1,start).trim())return
  const chunk=doc.text.slice(start,start+1100)
  const m=/^event\.shaped\(\s*['"]([\w.-]+:[\w./-]+)['"]\s*,\s*\[([^\]]{1,90})\]\s*,\s*\{([^}]{1,790})\}\s*\)\s*\.id\(\s*['"]([\w:./-]+)['"]\s*\)/.exec(chunk)
  if(!m||start+m[0].length<=pos)return
  const shape=m[2].split(',').map(s=>s.trim()).filter(Boolean).map(s=>/^["']([A-Za-z ]{1,3})["']$/.exec(s)?.[1]||'')
  if(!shape.length||shape.length>3||!shape[0]||shape.some(s=>s.length!==shape[0].length))return
  const keys:Record<string,string>={}
  for(const pair of m[3].split(',').filter(s=>s.trim())){
    const part=/^\s*([a-zA-Z])\s*:\s*["']([#\w.-]+:[\w./-]+)["']\s*$/.exec(pair)
    if(!part)return
    keys[part[1]]=part[2]
  }
  if([...shape.join('')].some(c=>c!==' '&&!keys[c]))return
  return {shape,keys,output:m[1],id:m[4]}
}
function excerpt(d:Doc,position:number,before=2,after=4):Hit{
  let a=position,b=position
  for(let i=0;i<=before&&a>0;i++)a=d.text.lastIndexOf('\n',a-1)
  a=Math.max(a+1,0)
  if(position===0)a=0
  for(let i=0;i<=after;i++){
    b=d.text.indexOf('\n',b+(i?1:0))
    if(b<0){b=d.text.length;break}
  }
  if(b-a>1450){a=Math.max(a,position-300);b=Math.min(b,a+1450)}
  registered.set(d.id,d)
  return {file:d.id,path:d.path,origin:d.origin,line:d.text.slice(0,a).split('\n').length,text:d.text.slice(a,b).trimEnd()}
}
function resolve(s:string){
  const result=new Set<string>([s])
  const expand=(id:string)=>{
    result.add(id.toLowerCase())
    if(id.includes(':')){
      const tail=id.split(':').slice(1).join(':').toLowerCase()
      if(tail.includes('_')){result.add(tail);result.add(tail.replaceAll('_',''))}
    }
  }
  const phrase=s.replace(/[？?！。， ]/g,'')
  for(const [name,id] of Object.entries(aliases)){
    if(phrase.includes(name)||s===id){result.add(name);expand(id)}
  }
  for(const [name,ids] of names){
    if(name!==s && (name.length<3||!phrase.includes(name)))continue
    for(const id of ids){if(result.size<14)expand(id)}
  }
  for(const word of s.match(/[a-z0-9_.-]+:[a-z0-9_./-]+/g)||[])expand(word)
  if(result.size===1&&s.length>3){
    const word=phrase.replace(/^(?:请问|如何|怎么|请问一下)/,'').replace(/(?:怎么|如何|哪里|在哪|需要|为什么|是什么|能不能).*$/,'')
    if(word.length>=2)result.add(word)
  }
  return [...result].filter(Boolean).slice(0,16)
}
async function search(req:Request,signal:AbortSignal){
  const s=String(req.query||'').trim().toLowerCase().slice(0,120)
  if(!s)throw new Error('请输入检索词。')
  if(req.tool==='resolve_name'||req.tool==='lookup')await loadLanguages(signal)
  const terms=resolve(s)
  const results:{hit:Hit;rank:number}[]=[]
  const scope=req.tool==='resolve_name'?'language':req.scope
  for(const d of docs.values()){
    const path=d.path.toLowerCase(),java=path.endsWith('.java')
    if(scope==='language'&&!path.includes('/lang/'))continue
    if(scope==='pack'&&(d.origin==='sendims'||d.origin==='jar'))continue
    if(scope==='sendims'&&d.origin!=='sendims')continue
    if(scope==='quest'&&!path.includes('quest'))continue
    if(scope==='recipe'&&!path.includes('/recipes/'))continue
    const positions=new Set<number>()
    let rank=0
    for(const term of terms){
      const i=d.lower.indexOf(term)
      if(i>=0){positions.add(i);rank=Math.max(rank,term.includes(':')?13:term===s?10:6)}
      if((java||term.length>=3)&&path.includes(term)){rank=Math.max(rank,12);if(i<0)positions.add(0)}
    }
    if(!positions.size)continue
    if(path.endsWith('remove.js')||path.endsWith('replace.js'))rank+=12
    if(path.includes('/recipes/'))rank+=7
    if(path.includes('/mixin/')||path.endsWith('.mixins.json'))rank+=5
    if(path.includes('quests/chapters/'))rank+=3
    if(path.includes('/lang/'))rank+=scope==='language'?10:1
    let pick=[...positions].sort((a,b)=>a-b)[0]
    if(java&&d.lower.includes('@mixin(')&&(!pick||pick<d.lower.indexOf('@mixin(')))pick=d.lower.indexOf('@mixin(')
    let recipe:Recipe|undefined
    // An item can be consumed before it is defined in the very same file.
    if(path.endsWith('.js')&&path.includes('/recipes/')){
      for(const match of d.text.matchAll(/^[ \t]*event\.shaped\(\s*['"]([\w./:-]+)['"]/gm)){
        const out=match[1]
        const index=match.index!+match[0].lastIndexOf(out)
        const definition=shaped(d,index)
        if(definition&&(terms.includes(definition.output)||terms.includes(definition.id)||terms.includes(out.split(':')[1]))){
          pick=index
          recipe=definition
          rank+=18
          break
        }
      }
    }
    const hit=excerpt(d,pick,java?1:2,java?14:recipe?12:9)
    if(recipe)hit.recipe=recipe
    results.push({hit,rank})
  }
  const off=Math.max(0,Math.min(500,Number(req.offset)||0))
  const hits=results.sort((a,b)=>b.rank-a.rank).slice(off,off+(req.tool==='lookup'?9:5)).map(r=>r.hit)
  return {hits,note:'检索词 '+terms.join(' / ')+'，命中 '+results.length+' 个文件，当前从第 '+(off+1)+' 个起。名称别名只作线索。'+[...warnings].join(' ')}
}
async function jarSearch(req:Request){
  const jar=String(req.jar||'').trim().toLowerCase(),q=String(req.query||'').trim().toLowerCase()
  if(!jars.size)return {hits:[],note:'公开模式没有第三方 JAR。需关联本机实例。'}
  if(jar.length<2||q.length<2)throw new Error('需要指定 JAR 文件名关键词和资源路径关键词。')
  const hits:Hit[]=[]
  const matches=[...jars.keys()].filter(k=>k.toLowerCase().includes(jar))
  if(matches.length>5)return {hits,note:'请缩小 JAR 范围。候选 '+matches.slice(0,5).join('、')}
  for(const k of matches){
    const file=jars.get(k)!
    for(const item of await entries(file)){
      if(!item.path.toLowerCase().includes(q))continue
      const doc=await inspect(file,item)
      hits.push(excerpt(doc,0,0,15))
      if(hits.length===4)break
    }
    if(hits.length===4)break
  }
  return {hits,note:'只检查文本资源路径，最多四个条目。未执行 Java。匹配文件 '+(matches.join('、')||'无')}
}
async function run(req:Request,signal:AbortSignal){
  if(req.tool==='read_lines'){
    const d=registered.get(String(req.file))
    if(!d)throw new Error('仅可读取先前检索命中的文件编号。')
    const start=Math.max(1,Math.floor(Number(req.start)||1)),lines=d.text.split('\n')
    if(start>lines.length)throw new Error('起始行超过文件长度。')
    const position=lines.slice(0,start-1).reduce((a,v)=>a+v.length+1,0)
    return {hits:[excerpt(d,position,0,23)],note:'文件共 '+lines.length+' 行。片段最多 24 行、1450 字符。'}
  }
  if(req.tool==='jar_resource')return jarSearch(req)
  if(!['search','resolve_name','lookup'].includes(req.tool))throw new Error('仅允许只读调查工具。')
  return search(req,signal)
}
self.onmessage=async({data})=>{
  if(data.cancel){active.get(data.cancel)?.abort();return}
  const controller=new AbortController()
  active.set(data.id,controller)
  try{
    const out=data.mount?await mount(data.mount):await run(data.request,controller.signal)
    self.postMessage({id:data.id,out})
  }catch(e){
    const message=e instanceof Error&&/[\u4e00-\u9fff]/.test(e.message)?e.message:'读取失败，请检查目录授权、文件格式和浏览器支持。'
    self.postMessage({id:data.id,error:message})
  }finally{active.delete(data.id)}
}
