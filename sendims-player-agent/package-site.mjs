import {readFileSync,readdirSync,writeFileSync} from 'node:fs'
import {zipSync} from 'fflate'

// Only the built site. Never walk up into the instance or include local test data.
const files=['index.html','forge.svg','_headers','_routes.json']
for(const dir of ['assets','data']){
  for(const entry of readdirSync('dist/'+dir,{withFileTypes:true})){
    if(!entry.isFile()||!(/^[\w.-]+\.(css|js)$/.test(entry.name)&&dir==='assets'||
      /^(pack|sendims)-[a-f0-9]{8}\.zip$/.test(entry.name)&&dir==='data'))throw Error('Unexpected output: '+entry.name)
    files.push(dir+'/'+entry.name)
  }
}
const archive=zipSync(Object.fromEntries(files.map(path=>[path,readFileSync('dist/'+path)])))
writeFileSync('sendims-static.zip',archive)
console.log('sendims-static.zip',files.length,'files',archive.length,'bytes')
