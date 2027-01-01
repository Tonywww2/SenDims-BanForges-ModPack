<script setup lang="ts">
import {computed, nextTick, onMounted, reactive, ref, shallowRef, watch} from 'vue'
import {ArrowUp, ArrowUpRight, BookOpen, Box, Check, ChevronDown, ChevronRight, CircleQuestionMark, ExternalLink,
  FolderOpen, Globe, HardDrive, LoaderCircle, Menu, MessageSquareText, Moon, PanelLeftClose, PanelLeftOpen,
  Plus, Search, ShieldCheck, SlidersHorizontal, Sparkles, Square, Sun, Trash2, Unplug, X} from '@lucide/vue'
import ForgeScene from './ForgeScene.vue'
import Valley from './Valley.vue'
import Answer from './Answer.vue'
import {authNotice,callback,connected,connecting,disconnect,listModels,login,models,refreshQuota,remaining,router} from './openrouter'
import {investigate,investigationLimits as limits,type Approval,type Decision} from './agent'
import {WorkspaceClient,filterFiles} from './workspace'
import {RELEASE,SOURCES,type Chat,type Evidence,type Mount,type Turn,type Settings,type Workspace} from './types'
import {saveChat,loadHistory,forget,clearHistory} from './history'

const isCallback=callback()
const panels={account:'连接 OpenRouter',workspace:'资料工作区',settings:'对话设置',help:'使用指南',models:'选择免费模型',review:'确认发送给模型的资料',erase:'清除本机记录'}
type Panel=keyof typeof panels
const currentPanel=ref<Panel>('account')
const modal=ref<HTMLDialogElement>()
const input=ref<HTMLTextAreaElement>(),scroller=ref<HTMLElement>(),folder=ref<HTMLInputElement>()
const dark=ref(false),collapsed=ref(false),mobileOpen=ref(false)
const settings=reactive<Settings>({world:'默认配置',hint:false,review:false,model:router})
const worldList:Settings['world'][]=['默认配置','单人世界','多人服务器']
const chats=ref<Chat[]>([]),currentId=ref(''),save=ref(false)
const draft=ref(''),lookup=ref(false),busy=ref(false),loading=ref(false),syncError=ref('')
const space=ref<Workspace>(),pendingStart=ref(false)
const active=computed(()=>chats.value.find(c=>c.id===currentId.value))
const shown=computed(()=>chats.value.filter(c=>c.local===!!space.value?.local&&c.version===(space.value?.version||RELEASE)))
const title=computed(()=>space.value?.local?'本机实例':'公开工作区')
const notice=ref(''),modelState=ref(''),modelName=computed(()=>models.value.find(m=>m.id===settings.model)?.name||'自动选择免费模型')
const pending=shallowRef<{items:Evidence[];note:string;resolve:(ok:boolean)=>void}>()
const approval=shallowRef<{prompt:Approval;choose:(decision:Decision)=>void}>()
const hasPicker=typeof (window as any).showDirectoryPicker==='function'
let client:WorkspaceClient,controller:AbortController|undefined,noticeTimer:number
function toast(text:string){notice.value=text;clearTimeout(noticeTimer);noticeTimer=window.setTimeout(()=>notice.value='',4300)}
function open(panel:Panel){
  mobileOpen.value=false
  currentPanel.value=panel
  if(!modal.value?.open)modal.value?.showModal()
  nextTick(()=>modal.value?.scrollTo(0,0))
  if(panel==='models'&&models.value.length===1)void fetchModels()
  if(panel==='account'&&connected.value)void refreshQuota()
}
function close(){if(pending.value)decide(false);else modal.value?.close()}
function decide(ok:boolean){
  const p=pending.value;pending.value=undefined;modal.value?.close()
  p?.resolve(ok)
}
function review(items:Evidence[],note:string,signal:AbortSignal){
  return new Promise<boolean>(resolve=>{
    const cancel=()=>decide(false)
    pending.value={items,note,resolve:ok=>{signal.removeEventListener('abort',cancel);resolve(ok)}}
    signal.addEventListener('abort',cancel,{once:true})
    open('review')
  })
}
async function fetchModels(){
  modelState.value='正在核对免费模型…'
  try{
    await listModels()
    if(!models.value.some(m=>m.id===settings.model))settings.model=router
    modelState.value='仅列出支持工具的免费选项。供应情况由 OpenRouter 决定。'
  }catch{modelState.value='列表读取失败，仍可试用自动路由。'}
}
function selectModel(id:string){settings.model=id;close()}
function changeChat(id=''){
  if(busy.value)return
  currentId.value=id;draft.value='';mobileOpen.value=false
  nextTick(()=>{resizeBox();scrollEnd();if(!id)input.value?.focus()})
}
function scrollEnd(){
  nextTick(()=>{if(scroller.value)scroller.value.scrollTop=scroller.value.scrollHeight})
}
function resizeBox(){
  if(!input.value)return
  input.value.style.height='auto'
  input.value.style.height=Math.min(135,input.value.scrollHeight)+'px'
}
async function remove(id:string){
  if(busy.value)return
  chats.value=chats.value.filter(c=>c.id!==id)
  if(currentId.value===id)changeChat()
  try{await forget(id)}catch{toast('本地记录删除失败。')}
}
async function erase(){
  try{await clearHistory()}catch{toast('浏览器存储不可用，请在浏览器设置中清除本站数据。')}
  chats.value=[];changeChat();close()
}
function persist(c:Chat){
  if(!save.value||c.local)return
  saveChat(c).catch(()=>toast('浏览器不允许保存记录，当前对话仍可使用。'))
}
function remember(){
  save.value=!save.value
  try{localStorage.setItem('sdbf-keep',save.value?'yes':'no')}catch{toast('偏好设置仅在本页有效。')}
  if(save.value&&active.value&&!busy.value)persist(active.value)
}
async function mount(data:Mount={}){
  if(busy.value||loading.value)return
  loading.value=true;syncError.value=''
  const candidate=new WorkspaceClient()
  try{
    const info=await candidate.open(data)
    client?.close();client=candidate
    if(space.value){
      chats.value=chats.value.filter(c=>!c.local)
      changeChat()
      toast(info.local?'已关联本机实例，发出资料前会逐次确认。':'已切换到公开工作区。')
    }
    space.value=info
    if(modal.value?.open&&currentPanel.value==='workspace')close()
  }catch(e){
    candidate.close();syncError.value=e instanceof Error?e.message:'无法读取文件。'
  }finally{loading.value=false}
}
async function chooseFolder(){
  if(!hasPicker)return folder.value?.click()
  try{
    const directory=await (window as any).showDirectoryPicker({mode:'read'})
    await mount({directory})
  }catch(e){if(!(e instanceof DOMException&&e.name==='AbortError'))syncError.value='目录授权失败，可以改用文件夹选择。'}
}
async function chosen(){
  const picker=folder.value
  if(!picker?.files?.length)return
  const files=filterFiles(picker.files);picker.value=''
  await mount({files})
}
function stop(){controller?.abort()}
function switchScreen(){
  if(matchMedia('(max-width: 780px)').matches)mobileOpen.value=!mobileOpen.value
  else collapsed.value=!collapsed.value
}
function ask(q=draft.value,onlySearch=lookup.value){
  if(!q.trim()){input.value?.focus();return}
  if(loading.value||busy.value)return
  if(!space.value){open('workspace');return}
  if(!onlySearch&&!connected.value){
    draft.value=q;lookup.value=false;pendingStart.value=true;open('account');return
  }
  void submit(q.trim().slice(0,1200),onlySearch)
}
async function submit(question:string,onlySearch:boolean){
  const env=space.value!
  lookup.value=onlySearch
  if(!active.value){
    currentId.value=crypto.randomUUID()
    chats.value.unshift({id:currentId.value,title:question.slice(0,36),version:env.version,local:env.local,updated:Date.now(),turns:[]})
  }
  const chat=active.value!
  const prior=chat.turns.slice()
  const turn=reactive<Turn>({question,lookup:onlySearch,world:settings.world,hint:settings.hint&&!onlySearch,
    status:'running',answer:'',trace:[],evidence:[]})
  chat.updated=Date.now()
  chats.value.sort((a,b)=>b.updated-a.updated)
  chat.turns.push(turn)
  const id=new AbortController()
  controller=id;busy.value=true;draft.value='';pendingStart.value=false
  const startDeadline=()=>window.setTimeout(()=>id.abort('timeout'),180000)
  let deadline=startDeadline()
  async function waitForApproval(prompt:Approval){
    id.signal.throwIfAborted()
    clearTimeout(deadline)
    notice.value=''
    turn.status='waiting'
    const decision=await new Promise<Decision>((resolve,reject)=>{
      function cancel(){
        approval.value=undefined
        reject(id.signal.reason)
      }
      function choose(value:Decision){
        id.signal.removeEventListener('abort',cancel)
        approval.value=undefined
        resolve(value)
      }
      approval.value={prompt,choose}
      id.signal.addEventListener('abort',cancel,{once:true})
    })
    id.signal.throwIfAborted()
    turn.status='running'
    deadline=startDeadline()
    return decision
  }
  nextTick(resizeBox);scrollEnd()
  const unwatch=watch(()=>[turn.answer,turn.trace.length],()=>{
    const el=scroller.value
    if(el&&el.scrollHeight-el.scrollTop-el.clientHeight<185)scrollEnd()
  })
  try{
    await investigate(client,env,{...settings},turn,prior,id.signal,review,waitForApproval)
    id.signal.throwIfAborted()
    turn.status='done'
  }catch(error){
    if(turn.status==='waiting'&&id.signal.aborted){
      turn.status='stopped'
      turn.trace.push('已选择到此为止，未追加请求')
      return
    }
    const aborted=id.signal.aborted||error instanceof DOMException&&error.name==='AbortError'
    turn.status=aborted?'stopped':'failed'
    turn.error=aborted?(id.signal.reason==='timeout'?'调查超时，已停止。':'调查已停止。'):
      error instanceof TypeError?'无法连接模型服务，请检查网络后重试。':
      error instanceof SyntaxError?'模型返回格式异常，请更换免费模型重试。':
      error instanceof Error?error.message:'调查失败，请重试。'
    if(turn.answer)turn.error+=' 上方为未完成的回答。'
  }finally{
    clearTimeout(deadline);unwatch();controller=undefined;busy.value=false
    if(pending.value)decide(false)
    persist(chat)
    if(!onlySearch)void refreshQuota()
  }
}
function keyEnter(e:KeyboardEvent){
  if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){
    e.preventDefault();if(!busy.value)ask()
  }
}
watch(connected,v=>{
  if(v){
    if(currentPanel.value==='account')close()
    toast('已连接 OpenRouter。'+(pendingStart.value?'请确认问题后发送。':''))
    pendingStart.value=false
  }
})
watch(dark,v=>{document.documentElement.classList.toggle('dark',v);try{localStorage.setItem('sdbf-theme',v?'dark':'light')}catch{}})
onMounted(async()=>{
  if(isCallback)return
  try{
    dark.value=localStorage.getItem('sdbf-theme')==='dark'
    save.value=localStorage.getItem('sdbf-keep')==='yes'
  }catch{}
  void mount()
  if(save.value){
    try{
      const saved=await loadHistory()
      chats.value.push(...saved.filter(c=>!c.local&&c.version===RELEASE&&Array.isArray(c.turns)))
      chats.value.sort((a,b)=>b.updated-a.updated)
    }catch{toast('无法读取本机历史记录。')}
  }
})
</script>

<template>
<div v-if="isCallback" class="return-page"><img src="/forge.svg" width="48" alt=""><h2>返回千界万锻助手</h2><p>请回到发起授权的标签页查看连接状态。若未自动关闭，可手动关闭此窗口。</p></div>
<div v-else class="layout" :class="{collapsed,mobileOpen}">
  <div v-if="mobileOpen" class="scrim" @click="mobileOpen=false"></div>
  <aside aria-label="对话导航">
    <div class="brand"><img src="/forge.svg" width="37" height="37" alt=""><div>千界万锻<small>SEN DIMS</small></div>
      <button aria-label="关闭菜单" class="icon mobile" @click="mobileOpen=false"><X/></button>
    </div>
    <button class="primary new" :disabled="busy" @click="changeChat()"><Plus/>新对话</button>
    <button class="nav" @click="open('workspace')" :disabled="busy"><FolderOpen/>资料工作区<ChevronRight class="tail"/></button>
    <button class="nav" :disabled="busy" @click="open('settings')"><SlidersHorizontal/>对话设置</button>
    <div class="side-title">最近对话</div>
    <div class="history">
      <div v-for="c in shown" :key="c.id" class="recent" :class="{active:currentId===c.id}">
        <button :title="c.title" :disabled="busy" @click="changeChat(c.id)"><MessageSquareText/><span>{{c.title}}</span></button>
        <button aria-label="删除此对话" class="erase" :disabled="busy" @click="remove(c.id)"><Trash2/></button>
      </div>
      <p v-if="!shown.length" class="empty">还没有对话</p>
    </div>
    <Valley/>
    <div class="side-foot"><button @click="open('help')"><CircleQuestionMark/>使用指南</button><button class="icon" aria-label="切换明暗主题" @click="dark=!dark"><Sun v-if="dark"/><Moon v-else/></button></div>
  </aside>
  <main>
    <header>
      <button class="icon" aria-label="切换侧栏" @click="switchScreen"><Menu class="mobile"/><PanelLeftOpen v-if="collapsed" class="desktop"/><PanelLeftClose v-else class="desktop"/></button>
      <button class="source-select" :disabled="busy" @click="open('workspace')">
        <HardDrive v-if="space?.local"/><Box v-else/><b>{{title}}</b>
        <span>{{space?.version||RELEASE}}</span><ChevronDown/>
      </button>
      <div class="grow"></div>
      <button class="icon header-settings" aria-label="对话设置" :disabled="busy" @click="open('settings')"><SlidersHorizontal/></button>
      <button class="account" :class="{online:connected}" @click="pendingStart=false;open('account')" :disabled="busy">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12h4c7 0 6-7 12-7h4m-4-3 4 3-4 3M6 12c7 0 6 7 12 7h4m-4-3 4 3-4 3"/></svg>
        <template v-if="connected">已连接<span v-if="remaining!==null"> · 余 {{remaining}} 次</span></template>
        <template v-else>{{connecting?'授权中':'连接 OpenRouter'}}</template>
      </button>
    </header>
    <div class="page" ref="scroller" :class="{conversation:!!active}">
      <div v-if="!active" class="welcome">
        <ForgeScene/>
        <h1>今天卡在哪一步？</h1>
        <p>我是千界万锻玩家助手。查配方、理任务、问机制，每条线索都有出处。</p>
      </div>
      <div v-else class="conversation-inner">
        <div class="chat-top"><span>{{title}} · {{active.version}}</span><span v-if="space?.local">本机对话不落盘</span></div>
        <Answer v-for="(turn,i) in active.turns" :key="active.id+i" :turn="turn" :busy="busy||loading" @ask="ask"/>
      </div>
      <section class="compose-area">
        <div v-if="syncError&&!space" class="warn">{{syncError}} <button @click="mount()">重试</button></div>
        <div v-if="space?.local" class="local-note"><ShieldCheck :size="15"/>本机只读 · 发送文件片段前会请你确认</div>
        <div v-if="approval" class="composer continuation" :class="{investigation:approval.prompt.kind==='investigation'}">
          <div v-if="approval.prompt.kind==='investigation'" role="status">
            <strong>本轮调查已达上限，是否继续？</strong>
            <p class="usage">模型请求 {{approval.prompt.requests}} / {{limits.requests}} · 工具调用 {{approval.prompt.tools}} / {{limits.tools}}</p>
            <p class="quiet">继续调查最多再用 {{limits.requests}} 次模型请求和 {{limits.tools}} 次工具调用。直接总结只用 1 次模型请求，不再检索。</p>
          </div>
          <div v-else role="status">
            <strong>本次输出已达上限，是否继续？</strong>
            <p class="quiet">继续回答会使用 1 次免费模型请求，沿用已有资料。再次达到上限时会重新询问。</p>
          </div>
          <div class="continuation-actions">
            <button :class="approval.prompt.kind==='investigation'?'flat':'outline'" @click="stop">到此为止</button>
            <button v-if="approval.prompt.kind==='investigation'" class="outline" @click="approval.choose('summarize')">直接总结</button>
            <button class="primary" @click="approval.choose('continue')">{{approval.prompt.kind==='investigation'?'批准继续调查':'批准继续'}}<ArrowUpRight :size="16"/></button>
          </div>
        </div>
        <div v-show="!approval" class="composer">
          <textarea v-model="draft" ref="input" aria-label="你的问题" :placeholder="lookup?'输入物品名、注册 ID 或类名…':active?'继续追问…':'想了解什么？比如「花园火石怎么做？」'" rows="1" maxlength="1200" @input="resizeBox" @keydown="keyEnter"></textarea>
          <div class="tools">
            <div class="segment">
              <button :aria-pressed="!lookup" :disabled="busy" @click="lookup=false"><Sparkles/>AI 问答</button>
              <button :aria-pressed="lookup" :disabled="busy" @click="lookup=true"><Search/>查资料</button>
            </div>
            <button class="model" v-if="!lookup" :disabled="busy" :aria-label="modelName" @click="open('models')"><span :class="{desktop:settings.model===router}">{{modelName}}</span><span v-if="settings.model===router" class="mobile">免费模型</span><ChevronDown/></button>
            <span class="quiet desktop" v-else>仅浏览器内检索</span>
            <div class="grow"></div>
            <button v-if="busy" class="send" aria-label="停止调查" @click="stop"><Square fill="currentColor" :size="16"/></button>
            <button v-else class="send" :disabled="loading||!draft.trim()" aria-label="发送问题" @click="ask()"><LoaderCircle v-if="loading" class="spin"/><ArrowUp v-else/></button>
          </div>
        </div>
        <div class="pref-note" v-if="settings.hint||settings.world!=='默认配置'"><button @click="open('settings')" :disabled="busy">{{settings.world}} · {{settings.hint?'只要提示':'直接解答'}} <SlidersHorizontal :size="13"/></button></div>
        <p class="footer-note">{{!active&&!connected?'查资料无需登录，AI 问答使用你的 OpenRouter 额度。':'回答依据当前工作区，实际玩法以游戏和服务器配置为准。'}}</p>
      </section>
    </div>
  </main>
  <div class="toast" role="status" v-if="notice">{{notice}}</div>
  <input ref="folder" type="file" webkitdirectory multiple hidden @change="chosen">
  <dialog ref="modal" @cancel.prevent="close" @click.self="close">
    <div class="panel">
      <div class="panel-title"><h2>{{currentPanel==='account'&&connected?'OpenRouter 账户':panels[currentPanel]}}</h2><button class="icon" aria-label="关闭" @click="close"><X/></button></div>
      <template v-if="currentPanel==='account'">
        <template v-if="connected">
          <p class="connected"><Check/>已连接 · {{remaining===null?'免费额度以账户页面为准':'今日剩余 '+remaining+' 次免费模型请求'}}</p>
          <p>一次调查可能使用多次请求。断开仅清除本页密钥，若要彻底撤销授权，请到 <a href="https://openrouter.ai/settings/keys" target="_blank" rel="noreferrer">OpenRouter 密钥管理 <ExternalLink/></a> 删除相应密钥。</p>
          <button class="outline" @click="disconnect();close();toast('已清除本页授权。')"><Unplug/>断开连接</button>
        </template>
        <template v-else>
          <p>使用你自己的 OpenRouter 账号授权。本站只选择免费模型，每轮调查最多发起 {{limits.requests}} 次模型请求、调用 {{limits.tools}} 次工具。达到上限后，继续调查或续写都需要你批准。额度不足时会停止。</p>
          <div class="callout"><ShieldCheck/><div>授权密钥只在本页内存中使用，刷新后需重新连接。请确认授权页的有效期与额度。密钥本身可能具有消费权限。</div></div>
          <p>发送问题后，近期对话与相关证据会交给 OpenRouter 及其模型提供商处理。请勿输入敏感信息。<a href="https://openrouter.ai/docs/guides/privacy/provider-logging" target="_blank" rel="noreferrer">数据政策 <ExternalLink/></a></p>
          <p v-if="authNotice" role="alert" class="warn">{{authNotice}}</p>
          <button class="primary" @click="connecting?disconnect():login()"><LoaderCircle class="spin" v-if="connecting"/>{{connecting?'等待授权 · 取消':'前往 OpenRouter 授权'}}<ArrowUpRight v-if="!connecting"/></button>
          <button v-if="pendingStart&&draft.trim()&&!connecting" class="outline" @click="close();ask(draft,true)">仅查资料，暂不连接</button>
        </template>
      </template>
      <template v-if="currentPanel==='workspace'">
        <p>当前使用 <b>{{title}} · {{space?.version||RELEASE}}</b>。{{space?space.files.toLocaleString()+' 份文本，'+space.jars+' 个本机 JAR。':''}}</p>
        <p v-if="syncError" class="warn">{{syncError}}</p>
        <div class="callout" v-if="loading"><LoaderCircle class="spin"/>正在读取允许的资料…</div>
        <template v-else>
          <button class="choice" :class="{selected:space&&!space.local}" @click="space&&!space.local?close():mount()"><Globe/><span>公开工作区 · {{RELEASE}}<small>整合包脚本、任务、部分配置与特供源码。不含第三方 JAR。</small></span><Check v-if="space&&!space.local"/></button>
          <button class="choice" :class="{selected:space?.local}" @click="chooseFolder"><HardDrive/><span>{{space?.local?'重新关联':'关联本机实例'}}<small>选择包含 kubejs、config 和 mods 的游戏根目录。</small></span><ChevronRight/></button>
          <button v-if="hasPicker" class="text-link" @click="folder?.click()">改用兼容文件夹选择器</button>
          <p v-for="w in space?.warnings" :key="w" class="warn">{{w}}</p>
          <p>浏览器会请求目录读取权限。本站只检索脚本、任务、指定配置及 JAR 文本，不读取存档、日志或账号文件。仅查资料时不会发送问题或文件给模型。切换实例会清除本机对话。</p>
          <div class="links"><a v-for="s in SOURCES" :key="s.repo" :href="'https://github.com/Tonywww2/'+s.repo+'/tree/'+s.rev" target="_blank" rel="noreferrer">{{s.repo}} · {{s.rev.slice(0,8)}} <ExternalLink/></a></div>
        </template>
      </template>
      <template v-if="currentPanel==='settings'">
        <h3>游戏环境</h3>
        <div class="option-row"><button v-for="w in worldList" :key="w" :aria-pressed="settings.world===w" @click="settings.world=w">{{w}}</button></div>
        <button class="setting" role="switch" :aria-checked="settings.hint" @click="settings.hint=!settings.hint"><span>只要提示<small>新问题只给线索，默认折叠配方和出处。</small></span><i/></button>
        <button class="setting" role="switch" :aria-checked="settings.review||space?.local" :disabled="space?.local" @click="settings.review=!settings.review"><span>发送资料前确认<small>本机实例始终需要逐次确认。</small></span><i/></button>
        <button class="setting" role="switch" :aria-checked="save" @click="remember"><span>在这台设备保存公开版对话<small>仅保存在浏览器。关闭后不再写入，已有记录可手动清除。</small></span><i/></button>
        <button class="danger" @click="open('erase')"><Trash2/>清除对话记录</button>
        <button class="primary" @click="close">完成</button>
      </template>
      <template v-if="currentPanel==='erase'">
        <p>这会删除当前页面和本浏览器中此站点保存的全部对话，无法撤销。</p>
        <button class="primary" @click="erase">确认清除</button><button class="outline" @click="close">取消</button>
      </template>
      <template v-if="currentPanel==='models'">
        <p>{{modelState||'选择支持工具调用的免费模型。'}}</p>
        <button v-for="m in models" :key="m.id" class="choice" :class="{selected:m.id===settings.model}" @click="selectModel(m.id)"><Sparkles/><span>{{m.name}}<small>{{m.id}}</small></span><Check v-if="m.id===settings.model"/></button>
        <button class="text-link" @click="fetchModels">刷新可用模型</button>
      </template>
      <template v-if="currentPanel==='review'&&pending">
        <p>以下摘要与文件片段将随本轮问题及近几轮对话发给模型。请检查是否包含私人内容。</p>
        <p class="quiet">{{pending.note}}</p>
        <div v-for="e in pending.items" :key="e.id" class="source"><b>{{e.id}} · {{e.path}} · L{{e.line}}</b><pre>{{e.text}}</pre><pre v-if="e.recipe">{{JSON.stringify(e.recipe)}}</pre></div>
        <button class="primary" @click="decide(true)">允许发送本批资料</button><button class="outline" @click="decide(false)">停止调查</button>
      </template>
      <template v-if="currentPanel==='help'">
        <p><b>查资料</b> 在浏览器里搜索中文名、注册 ID、任务和类名，不需要登录。</p>
        <p><b>AI 问答</b> 需要连接自己的 OpenRouter 账号。它会按问题调用检索工具，并给出带文件依据的回答。一次问题可能消耗多次请求。</p>
        <p>每轮调查最多发起 {{limits.requests}} 次模型请求、调用 {{limits.tools}} 次工具。任一项用完时，点「批准继续调查」可沿用已有证据再查一轮。点「直接总结」只用 1 次模型请求，点「到此为止」不再发起请求。</p>
        <p>回答达到输出上限时，点「批准继续」可追加 1 次模型请求，接着原文写。点「到此为止」会保留已生成的内容，结束本轮调查。</p>
        <p><b>本机实例</b> 适合核对玩家实际安装的版本。浏览器按需读取 JAR 内语言、配方与数据，不运行模组或反编译 Java。缺少底层实现时请核对同版源码。</p>
        <p>插图和物品图标仅作示意。配方图只展示能从脚本直接解析的简单有序合成。服务器改动、加载结果和实际掉落仍需独立核实。</p>
        <button class="primary" @click="close();lookup=true;input?.focus()" :disabled="busy||loading">转到查资料</button>
      </template>
    </div>
  </dialog>
</div>
</template>
