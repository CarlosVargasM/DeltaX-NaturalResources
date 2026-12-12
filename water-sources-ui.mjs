import {waterSources,fetchRain} from './water-sources.mjs';
import {encodeCsv} from './csv.mjs';
const $=id=>document.getElementById(id);
let revision=0,result=null;
function reset(){
 revision++;result=null;$('rain-export').disabled=true;$('rain-status').textContent='';$('rain-days').replaceChildren();
}
function renderSources(){
 const ul=$('well-sources');ul.replaceChildren();
 for(const s of waterSources[$('country').value]??[]){
  const li=document.createElement('li'),a=document.createElement('a');
  a.href=s.url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=s.name;
  li.append(a,document.createTextNode(' — '+s.scope+' · '+s.status));ul.append(li);
 }
 reset();
}
$('country').addEventListener('change',renderSources);
for(const k of ['lon','lat','start','end'])$('rain-'+k).addEventListener('input',reset);
$('rain-query').addEventListener('click',async()=>{
 reset();const token=revision;$('rain-query').disabled=true;$('rain-status').textContent='Consultando NASA POWER…';
 try{
  const options=Object.fromEntries(['lon','lat','start','end'].map(k=>[k,$('rain-'+k).value]));
  const data=await fetchRain(options);if(token!==revision)return;
  result=data;
  $('rain-status').textContent=(data.total_mm===null?'Serie incompleta; acumulado total no disponible':('Precipitación total: '+data.total_mm.toLocaleString('es',{maximumFractionDigits:2})+' mm'))+' · '+data.valid+'/'+data.expected+' días válidos. Estimación de celda, no lluvia efectiva ni medición de parcela.';
  for(const d of data.days){const tr=document.createElement('tr');for(const v of [d.date,d.mm??'Sin dato']){const td=document.createElement('td');td.textContent=v;tr.append(td);} $('rain-days').append(tr);}
  $('rain-export').disabled=false;
 }catch(e){if(token===revision)$('rain-status').textContent='Consulta no completada: '+e.message;}
 finally{$('rain-query').disabled=false;}
});
$('rain-export').addEventListener('click',()=>{
 if(!result)return;
 const rows=[['fecha','precipitacion_total_mm','fuente','consulta','recuperado_utc'],...result.days.map(d=>[d.date,d.mm??'',result.source,result.query,result.retrieved_at])];
 const url=URL.createObjectURL(new Blob([encodeCsv(rows)],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='DeltaX-Water-precipitacion.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
renderSources();
