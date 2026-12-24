import test from 'node:test';
import assert from 'node:assert/strict';
import {analyze} from '../analysis.mjs';
import {rainQuery,summarizeRain} from '../water-sources.mjs';
const row={parcela:'A',periodo:'2026-01',ha:'2',precipitacion_efectiva_mm:'30',eto_mm:'100',kc:'1',eficiencia_pct:'70',fuente:'fixture'};
test('water balance and absent groundwater stay distinct',()=>{
 const r=analyze([row]).rows[0];assert.equal(r[6],2000);assert.equal(r[9],'');assert.equal(r[11],'');
});
test('groundwater contribution and authorized volume',()=>{
 const w={...row,pozo_id:'P',aporte_pozo_m3:'1000',volumen_autorizado_periodo_m3:'1500',fuente_pozo:'fixture'};
 const r=analyze([w]).rows[0];assert.equal(r[9],1000);assert.equal(r[10],50);assert.equal(r[11],1000);
 const excess=analyze([{...w,aporte_pozo_m3:'1600'}]).rows[0];assert.equal(excess[9],1600);assert.equal(excess[11],400);assert.match(excess[13],/supera volumen autorizado en 100/);
 assert.throws(()=>analyze([row,row]),/duplicado/);
});
test('precipitation series preserves missing days',()=>{
 const data={properties:{parameter:{PRECTOTCORR:{'20260101':4,'20260102':-999,'20260103':0}}}};
 const r=summarizeRain(data,'2026-01-01','2026-01-03');assert.equal(r.valid,2);assert.equal(r.total_mm,null);assert.equal(r.partial_mm,4);
 assert.equal(summarizeRain(data,'2026-01-01','2026-01-01').total_mm,4);
 assert.throws(()=>rainQuery({lon:'',lat:13,start:'2026-01-01',end:'2026-01-03'}),/Coordenadas/);
});
