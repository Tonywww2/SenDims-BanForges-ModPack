// The only module allowed to hold a model credential. No key in URL, UI state or web storage.
import {ref,shallowRef} from 'vue'

const origin='https://openrouter.ai'
const api=origin+'/api/v1/'
const connected=ref(false),connecting=ref(false),remaining=ref<number|null>(null)
const authNotice=ref('')
const router='openrouter/free'
const models=shallowRef([{id:router,name:'自动选择免费模型'}])
export {connected,connecting,remaining,authNotice,models,router}
let secret='',cancelAuth:(()=>void)|undefined
const random=()=>crypto.getRandomValues(new Uint8Array(32))
const encode=(a:Uint8Array)=>btoa(String.fromCharCode(...a)).replaceAll('+','-').replaceAll('/','_').replaceAll('=','')
const exchangeChannel=(state:string)=>new BroadcastChannel('sdbf-oauth-'+state)
export function callback(){
  const u=new URL(location.href)
  if(!u.searchParams.has('code')&&!u.searchParams.has('error'))return false
  const state=u.searchParams.get('state')||'',code=u.searchParams.get('code')
  history.replaceState(null,'',u.pathname)
  if(!/^[\w-]{43}$/.test(state)||!code||code.length>2048)return true
  const ch=exchangeChannel(state)
  ch.onmessage=e=>{if(e.data==='received'){ch.close();window.close()}}
  ch.postMessage({state,code})
  setTimeout(()=>ch.close(),15000)
  return true
}
function headers(){return {Authorization:'Bearer '+secret,'Content-Type':'application/json'}}
export async function login(){
  if(connecting.value)return
  if(!window.isSecureContext||!crypto.subtle||!('BroadcastChannel'in window)){
    authNotice.value='请用新版浏览器在 HTTPS 或 localhost 打开网页。';return
  }
  const popup=window.open('about:blank','_blank','popup,width=550,height=740')
  if(!popup){authNotice.value='授权窗口被拦截。请允许本站打开弹窗后重试。';return}
  popup.opener=null
  authNotice.value=''
  connecting.value=true
  const verifier=encode(random()),state=encode(random())
  const channel=exchangeChannel(state)
  const controller=new AbortController()
  let busy=false
  const finish=(message:string)=>{
    clearTimeout(deadline)
    controller.abort();channel.close()
    try{popup.close()}catch{}
    connecting.value=false;cancelAuth=undefined;authNotice.value=message
  }
  const deadline=setTimeout(()=>finish('授权超时，请重试。'),5*60*1000)
  // Cross-Origin-Opener-Policy can mark the WindowProxy closed during sign-in.
  // A same-origin callback may still arrive, so rely on timeout / explicit cancel.
  cancelAuth=()=>finish('已取消授权。')
  channel.onmessage=async({data})=>{
    if(busy||data?.state!==state||typeof data.code!=='string'||!data.code||data.code.length>2048)return
    busy=true
    channel.postMessage('received')
    try{
      const r=await fetch(api+'auth/keys',{method:'POST',signal:controller.signal,credentials:'omit',redirect:'error',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({code:data.code,code_verifier:verifier,code_challenge_method:'S256'})})
      if(!r.ok)throw new Error()
      const result=await r.json()
      if(typeof result.key!=='string'||!result.key.trim()||controller.signal.aborted)throw new Error()
      secret=result.key
      finish('')
      connected.value=true
      void refreshQuota()
    }catch{if(!controller.signal.aborted)finish('授权码交换失败，请检查网络后重新授权。')}
  }
  try{
    const challenge=encode(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(verifier))))
    const url=new URL('/auth',origin)
    url.search=new URLSearchParams({callback_url:location.origin+location.pathname,code_challenge:challenge,
      code_challenge_method:'S256',state,key_label:'SDBF Player Assistant',expiration:'1-hour'}).toString()
    if(!controller.signal.aborted)popup.location.replace(url.href)
  }catch{finish('浏览器无法开始授权。')}
}
export function disconnect(){
  cancelAuth?.()
  secret='';connected.value=false;remaining.value=null
}
export async function refreshQuota(){
  if(!secret)return
  const keyAtStart=secret
  try{
    const r=await fetch(api+'key',{headers:headers(),credentials:'omit',redirect:'error',signal:AbortSignal.timeout(8000)})
    if(!r.ok)return
    const left=(await r.json()).data?.free_model_daily_requests?.remaining
    if(keyAtStart===secret&&Number.isFinite(left))remaining.value=left
  }catch{/* Daily counters are optional. */}
}
export async function listModels(){
  const r=await fetch(api+'models?supported_parameters=tools',{credentials:'omit',redirect:'error',signal:AbortSignal.timeout(10000)})
  if(!r.ok)throw new Error('模型列表读取失败')
  const list=(await r.json()).data
  if(!Array.isArray(list))throw new Error('模型列表不可用')
  const free=list.filter(m=>typeof m.id==='string'&&/^[\w.-]+\/[\w.:-]+:free$/.test(m.id)
    &&m.supported_parameters?.includes('tools')&&Number(m.pricing?.prompt)===0&&Number(m.pricing?.completion)===0
    &&Number(m.pricing?.request??0)===0&&Number(m.pricing?.internal_reasoning??0)===0)
  models.value=[models.value[0],...free.map(m=>({id:m.id,name:String(m.name||m.id).replace(/ \(free\)$/,'')}))]
}
export type Call={id:string;type:'function';function:{name:string;arguments:string}}
export type Message={role:'system'|'user'|'assistant'|'tool';content:string|null;tool_call_id?:string;tool_calls?:Call[]}
export async function completion(model:string,messages:Message[],tools:unknown[],signal:AbortSignal,preview:(s:string)=>void,maxTokens=1800){
  if(!secret)throw new Error('请先连接 OpenRouter。')
  if(!models.value.some(m=>m.id===model)||(model!==router&&!model.endsWith(':free')))throw new Error('该模型已不在免费列表，请重新选择。')
  const response=await fetch(api+'chat/completions',{
    method:'POST',headers:headers(),credentials:'omit',redirect:'error',signal,
    body:JSON.stringify({model,messages,stream:true,max_tokens:maxTokens,temperature:0.2,
      ...(tools.length?{tools,tool_choice:'auto'}:{}),provider:{require_parameters:true}})})
  if(!response.ok){
    if(response.status===401)disconnect()
    const errors:Record<number,string>={400:'该模型未接受本次请求，请换一个支持工具的免费模型。',401:'授权已过期，请重新连接。',402:'此账号额度不足。没有切换到付费模型。',403:'请求被拒绝，请检查模型或账号的数据策略。',404:'当前没有可用的免费模型端点。',429:'请求过于频繁或今日额度已用完，请稍后再试。'}
    throw new Error(errors[response.status]||'OpenRouter 暂时不可用（HTTP '+response.status+'）。')
  }
  if(!response.body)throw new Error('模型没有返回数据。')
  const calls:Call[]=[]
  let content='',pending='',actual='',ended=false,reason='',bytes=0
  function line(s:string){
    if(!s.startsWith('data:'))return
    const data=s.slice(5).trim()
    if(!data)return
    if(data==='[DONE]'){ended=true;return}
    const packet=JSON.parse(data)
    const choice=packet.choices?.[0]
    if(packet.error||choice?.error)throw new Error('模型处理时中断，请稍后重试。')
    if(packet.model)actual=String(packet.model).slice(0,100)
    if(!choice)return
    if(choice.finish_reason)reason=choice.finish_reason
    const d=choice.delta||{}
    if(typeof d.content==='string'){content+=d.content;preview(content)}
    for(const piece of d.tool_calls||[]){
      const n=piece.index??0
      if(!Number.isInteger(n)||n<0||n>5)throw new Error('单次请求的工具数量过多。')
      const call=calls[n]??={id:'',type:'function',function:{name:'',arguments:''}}
      if(piece.id)call.id=piece.id
      call.function.name+=piece.function?.name??''
      call.function.arguments+=piece.function?.arguments??''
      if(call.function.arguments.length>2000||call.function.name.length>50)throw new Error('工具参数过长，已停止。')
    }
  }
  const reader=response.body.pipeThrough(new TextDecoderStream()).getReader()
  try{
    while(!ended){
      const {value,done}=await reader.read()
      if(done){line(pending);break}
      bytes+=value.length
      if(bytes>1500000)throw new Error('回复过长。')
      const lines=(pending+value).split('\n')
      pending=lines.pop()||''
      lines.forEach(line)
    }
  }finally{void reader.cancel().catch(()=>{})}
  if(!ended&&!reason)throw new Error('连接提前中断，请重试。')
  const truncated=reason==='length'
  if(!truncated&&!content.trim()&&!calls.length)throw new Error('未收到有效回答，请换一个免费模型再试。')
  // A length stop can split a tool argument anywhere, even inside otherwise valid JSON.
  return {content,calls:truncated?[]:calls.filter(Boolean),model:actual||model,truncated}
}
