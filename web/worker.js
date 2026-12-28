let ready
async function initialize(){
  const base = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'
  importScripts(base+'pyodide.js')
  const py = await loadPyodide({indexURL:base})
  await py.loadPackage(['numpy','pandas'])
  const response = await fetch('simulator.py')
  if(!response.ok) throw Error('Simulator unavailable')
  py.runPython(await response.text())
  return py
}
onmessage = async ({data:{id,p}}) => {
  try {
    const py = await (ready ||= initialize())
    py.globals.set('params_json',JSON.stringify(p))
    const result = py.runPython(`
import json
p = json.loads(params_json)
events = generate_market_events(num_steps=int(p['steps']), seed=int(p['seed']),
    volatility=float(p['vol']), buy_probability=float(p['buy'])/100)
spread = float(p['spread'])
strategies = [run_inventory_aware_market_maker(events,spread,float(p['penalty']),int(p['limit'])),
              run_fixed_spread_market_maker(events,spread)]
json.dumps([dict(rows=json.loads(s.to_json(orient="records")),metrics=calculate_metrics(s))
            for s in strategies],default=float,allow_nan=False)
`)
    postMessage({id,result})
  } catch(e) {
    ready = undefined
    postMessage({id,error:String(e)})
  }
}
