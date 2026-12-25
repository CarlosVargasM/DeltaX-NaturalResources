import test from 'node:test';
import assert from 'node:assert/strict';
import {loadSoilgrids,soilRows} from '../soilgrids-archive.mjs';
import {layers,depths} from '../soil-engine.mjs';
const values=Object.fromEntries(Object.keys(layers).map(k=>[k,depths.map((_,i)=>[i+2,i+1,i+3])]));
const archive=()=>({schema:1,statistics:['mean','Q0.05','Q0.95'],depths_cm:[...depths],properties:Object.fromEntries(Object.entries(layers).map(([k,v])=>[k,{unit:v[2].replace('dm³','dm3')}])),
  territories:[{id:'A',status:'available',values},{id:'B',status:'no_soilgrids_value_at_point',values:{}}]});
const ok=a=>async()=>({ok:true,json:async()=>a});
test('every property, depth, unit and interval is exposed',async()=>{
  const r=soilRows(await loadSoilgrids(ok(archive())),'A');
  assert.equal(r.rows.length,42);
  assert.deepEqual(r.rows[0],{property:'phh2o',name:'pH',unit:'pH',depth:'0-5',mean:2,low:1,high:3});
});
test('missing cells and unknown territories never become values',async()=>{
  const a=await loadSoilgrids(ok(archive()));
  assert.deepEqual(soilRows(a,'B'),{status:'no_soilgrids_value_at_point',rows:[]});
  assert.equal(soilRows(a,'Z').status,'unknown');
});
test('unexpected units, schema or HTTP errors are rejected',async()=>{
  const bad=archive();bad.properties.soc.unit='%';
  await assert.rejects(loadSoilgrids(ok(bad)),/Unidad/);
  await assert.rejects(loadSoilgrids(ok({...archive(),schema:2})),/Esquema/);
  await assert.rejects(loadSoilgrids(async()=>({ok:false,status:404})),/404/);
});
