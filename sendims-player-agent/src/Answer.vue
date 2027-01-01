<script setup lang="ts">
import {computed,ref} from 'vue'
import {ArrowRight,BookOpen,Check,ChevronDown,Copy,ExternalLink,Grid3X3,LoaderCircle,Pause,RefreshCw,Search} from '@lucide/vue'
import {shortName,sourceLink,type Turn} from './types'
import Pixel from './Pixel.vue'

const props=defineProps<{turn:Turn; busy:boolean}>()
const emit=defineEmits<{ask:[question:string,lookup:boolean]}>()
const t=computed(()=>props.turn)
const recipe=computed(()=>t.value.evidence.find(e=>e.recipe)?.recipe)
const counts=computed(()=>{
  const r=recipe.value
  const result=new Map<string,number>()
  if(r)for(const c of r.shape.join('')){
    const id=r.keys[c];if(id)result.set(id,(result.get(id)||0)+1)
  }
  return result
})
const reveal=ref(false)
const sourceArea=ref<HTMLDetailsElement>()
const fileDetails=ref<HTMLDetailsElement[]>([])
const copied=ref('')
function openSource(token:string){
  const i=t.value.evidence.findIndex(e=>'['+e.id+']'===token)
  const target=fileDetails.value.find(el=>el.dataset.id===t.value.evidence[i]?.id)
  if(!sourceArea.value||!target)return
  sourceArea.value.open=true
  target.open=true
  target.scrollIntoView({behavior:'smooth',block:'center'})
}
async function copy(){
  try{
    await navigator.clipboard.writeText(t.value.answer+'\n'+t.value.evidence.map(e=>'['+e.id+'] '+e.path+' L'+e.line).join('\n'))
    copied.value='已复制'
  }catch{copied.value='复制失败，请手动选择'}
  setTimeout(()=>copied.value='',2000)
}
</script>

<template>
<article class="turn">
  <div class="question">{{t.question}}</div>
  <div class="by"><img src="/forge.svg" width="26" height="26" alt=""><strong>{{t.lookup?'资料检索':'千界万锻助手'}}</strong><span>{{t.model||t.world}}</span></div>
  <div class="answer">
    <details v-if="t.trace.length" class="trace">
      <summary><LoaderCircle v-if="t.status==='running'" class="spin" :size="14"/><Pause v-else-if="t.status==='waiting'" :size="14"/><Check v-else-if="t.status==='done'" :size="14"/><Search v-else :size="14"/>{{t.status==='running'||t.status==='waiting'?t.trace.at(-1):t.status==='done'?'查看调查过程':'调查记录'}}<ChevronDown :size="14"/></summary>
      <ol><li v-for="(s,i) in t.trace" :key="i">{{s}}</li></ol>
    </details>
    <div v-if="t.answer" class="answer-text"><template v-for="(s,i) in t.answer.split(/(\[E\d+\]|\*\*[^*\n]+\*\*|`[^`\n]+`)/g)" :key="i"><button class="cite" v-if="t.evidence.some(e=>'['+e.id+']'===s)" @click="openSource(s)">{{s.slice(1,-1)}}</button><strong v-else-if="s.startsWith('**')&&s.endsWith('**')">{{s.slice(2,-2)}}</strong><code v-else-if="s.startsWith('`')&&s.endsWith('`')">{{s.slice(1,-1)}}</code><template v-else>{{s}}</template></template></div>
    <p v-if="t.error" class="warn">{{t.error}}</p>
    <p v-else-if="t.status==='stopped'" class="quiet">{{t.answer.trim()?'已停止续写，以上是未完成的回答。':'已结束本轮调查，未追加请求。'}}</p>
    <p v-if="t.world==='多人服务器'&&!t.lookup" class="quiet">仅核对可见资料，专服配置可能不同。</p>
    <button v-if="t.hint&&!reveal&&t.evidence.length" class="flat" @click="reveal=true">展开完整资料</button>
    <template v-if="!t.hint||reveal">
      <section class="recipe" v-if="recipe">
        <div class="recipe-label"><Grid3X3 :size="16"/>工作台 · {{shortName(recipe.output)}} <small>脚本中的有序配方</small></div>
        <div class="recipe-body">
          <div class="matrix">
            <div class="cells" :style="{gridTemplateColumns:'repeat('+recipe.shape[0].length+',1fr)'}">
              <div v-for="(c,i) in recipe.shape.join('')" :key="i" class="cell" :title="recipe.keys[c]?shortName(recipe.keys[c]):'空格'" :aria-label="recipe.keys[c]?shortName(recipe.keys[c]):'空格'">
                <Pixel v-if="c!==' '" :item="recipe.keys[c]"/>
              </div>
            </div>
            <ArrowRight :size="25"/><div class="cell output"><Pixel :item="recipe.output"/></div>
          </div>
          <div class="materials"><button v-for="[item,n] in counts" :key="item" :disabled="busy" :title="'继续查 '+item" @click="emit('ask',shortName(item)+'怎么获得？',t.lookup)"><Pixel :item="item"/><span>{{shortName(item)}}</span><b>× {{n}}</b></button></div>
        </div>
        <div class="recipe-id">{{recipe.id}}</div>
      </section>
      <details class="sources" ref="sourceArea" v-if="t.evidence.length" :open="t.lookup">
        <summary><BookOpen :size="16"/>查看依据 · {{t.evidence.length}}<ChevronDown :size="14"/></summary>
        <details v-for="e in t.evidence" :key="e.id" :data-id="e.id" ref="fileDetails" class="source">
          <summary><span class="source-id">{{e.id}}</span><span class="path">{{e.path}} · L{{e.line}}</span><ChevronDown :size="14"/></summary>
          <pre>{{e.text}}</pre>
          <a v-if="sourceLink(e)" :href="sourceLink(e)" target="_blank" rel="noopener noreferrer">在 GitHub 查看原文 <ExternalLink :size="13"/></a>
          <small v-else>本机{{e.origin==='jar'?' JAR 资源':'文件'}} · 只读节选</small>
        </details>
      </details>
    </template>
    <div class="answer-actions" v-if="t.status!=='running'&&t.status!=='waiting'">
      <button class="flat" @click="emit('ask',t.question,false)" :disabled="busy" v-if="t.lookup"><img src="/forge.svg" width="16" alt="">让 AI 解答</button>
      <button class="flat" v-else @click="emit('ask',t.question,false)" :disabled="busy"><RefreshCw :size="14"/>重新调查</button>
      <button class="flat" v-if="t.answer" @click="copy"><Copy :size="14"/>{{copied||'复制回答与出处'}}</button>
    </div>
  </div>
</article>
</template>
