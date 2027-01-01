export const RELEASE = 'r_261231'
export const SOURCES = {
  pack:{repo:'SenDims-BanForges-ModPack',rev:'f4d3f6bb0f5ad68b52e1c5f059431962d6c7ea11',hash:'8d2d50021a6b1664f99bf94d8454abaad932376ae3fe2fbee16b182050496ad3'},
  sendims:{repo:'SlashBlade-SenDims',rev:'6accd6396060d6890f53912b333c297122aea160',hash:'fef18a056d0cf19635e0122fa5c467b0071166fd9003c06018e19b035c06364d'}
}
export type Origin = keyof typeof SOURCES | 'local' | 'jar'
export interface Recipe { id:string; output:string; shape:string[]; keys:Record<string,string> }
export interface Hit {
  file:string; path:string; line:number; origin:Origin; text:string; recipe?:Recipe
}
export interface Evidence extends Hit { id:string }
export interface Workspace {
  version:string; local:boolean; files:number; jars:number; warnings:string[]
}
export type InputFile = {path:string; file:File}
export interface Mount {directory?:FileSystemDirectoryHandle; files?:InputFile[]}
export interface Request {
  tool:string; query?:string; scope?:string; file?:string; start?:number; jar?:string; offset?:number
}
export interface Settings {world:'默认配置'|'单人世界'|'多人服务器'; hint:boolean; review:boolean; model:string}
export interface Turn {
  question:string; answer:string; evidence:Evidence[]; trace:string[]; model?:string;
  status:'running'|'waiting'|'done'|'failed'|'stopped'; lookup:boolean; hint:boolean; error?:string; world:Settings['world']
}
export interface Chat {id:string; title:string; version:string; local:boolean; turns:Turn[]; updated:number}
export const aliases:Record<string,string>={
  '深境证章':'slashblade_sendims:deeprealm_certificate','花园火石':'kubejs:garden_lighter',
  '破碎的耀魂':'slashblade:proudsoul_tiny','豆腐能剑核心':'tofucraft:tofu_core',
  '锋利的燧石片':'dustandash:sharpen_flint','染血的燧石片':'dustandash:bloody_flint',
  '盛开的杜鹃花丛':'minecraft:flowering_azalea','燧石':'minecraft:flint',
  '七彩草蛉':'confluence:prismatic_lacewing','光之女皇':'confluence:empress_of_light',
  '埃忒恩板材':'ad_astra:etrium_panel','涡轮机外壳':'nuclearcraft:turbine_casing'
}
export const shortName=(id:string)=>Object.keys(aliases).find(k=>aliases[k]===id)||id

export function isAllowed(path:string){
  if(path.length>280 || /[\\:\x00-\x1f]/.test(path)||path.split('/').some(s=>!s||s==='..'||s.startsWith('.')))return false
  return /^(?:kubejs\/(?:(?:server|client|startup|mixin|common)_scripts\/.+\.js|data\/.+\.json|assets\/[\w.-]+\/lang\/zh_cn\.json)|config\/(?:sdbf_version\.txt|ftbquests\/quests\/.+\.snbt|slashblade_sendims\.toml)|mods\/[^/]+\.jar)$/.test(path)
}
export function sourceLink(e:Hit) {
  if(e.origin!=='pack'&&e.origin!=='sendims')return ''
  const src=SOURCES[e.origin]
  return 'https://github.com/Tonywww2/'+src.repo+'/blob/'+src.rev+'/'+e.path.split('/').map(encodeURIComponent).join('/')+'#L'+e.line
}
