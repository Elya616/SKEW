const worker = new Worker('worker.js')
let job = 0
const pending = new Map()
worker.onmessage = ({data:{id,result,error}}) => {
  const item = pending.get(id)
  if (!item) return
  pending.delete(id)
  if (error) item.reject(new Error(error))
  else item.resolve(JSON.parse(result))
}
worker.onerror = e => {
  for (const item of pending.values()) item.reject(e)
  pending.clear()
}
async function browserSimulation(query) {
  const p = Object.fromEntries(new URLSearchParams(query))
  const defaults = {buy:50,vol:.15,spread:.2,penalty:.03,limit:10,steps:500,seed:42}
  if (Object.keys(defaults).every(k => +p[k] === defaults[k])) {
    const res = await fetch('default.json')
    if (res.ok) return res.json()
  }
  document.getElementById('status').textContent = 'Running Python…'
  return new Promise((resolve,reject) => {
    pending.set(++job,{resolve,reject})
    worker.postMessage({id:job,p})
  })
}
