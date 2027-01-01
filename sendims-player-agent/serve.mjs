// Local static preview only. No API proxy, upload route or request logging.
import {createReadStream,existsSync,statSync} from 'node:fs'
import {createServer} from 'node:http'
import {fileURLToPath} from 'node:url'
import {extname,join} from 'node:path'
import {spawn} from 'node:child_process'

const root=fileURLToPath(new URL('./dist/',import.meta.url))
const port=Number(process.env.PORT||4173)
const home='http://localhost:'+port+'/'
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.zip':'application/zip'}
if(!existsSync(join(root,'index.html')))throw Error('Missing dist. Run npm run build.')
const server=createServer((request,response)=>{
  const sendError=status=>{response.writeHead(status).end()}
  if(!['localhost:'+port,'127.0.0.1:'+port].includes(request.headers.host))return sendError(403)
  if(!['GET','HEAD'].includes(request.method))return sendError(405)
  const path=request.url.split('?')[0]||'/'
  if(!/^\/(?:index\.html|forge\.svg|(?:assets|data)\/[\w.-]+\.(?:zip|js|css|svg))?$/.test(path))return sendError(404)
  const filename=join(root,path==='/'?'index.html':path)
  const item=statSync(filename,{throwIfNoEntry:false})
  if(!item?.isFile())return sendError(404)
  response.writeHead(200,{'Content-Type':types[extname(filename)],'Content-Length':item.size,
    'Cache-Control':'no-cache','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY'})
  if(request.method==='HEAD')response.end()
  else createReadStream(filename).on('error',()=>response.destroy()).pipe(response)
})
server.once('error',err=>{
  if(err.code!=='EADDRINUSE')throw err
  console.error('Port busy. If the assistant is already running, open '+home+' or change PORT.')
  process.exitCode=1
})
server.listen(port,'127.0.0.1',()=>{
  console.log('SenDims · '+home+'   (Ctrl+C to stop)')
  if(process.argv.includes('--open')&&process.platform==='win32'){
    spawn('rundll32.exe',['url.dll,FileProtocolHandler',home],{windowsHide:true,stdio:'ignore'}).unref()
  }
})
