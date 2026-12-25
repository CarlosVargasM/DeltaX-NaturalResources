// Public source registry. Catalog visibility does not establish pumping rights.
export const waterSources=Object.freeze({
 'El Salvador':[
 {name:'ASA – Sistema de Información Hídrica',url:'https://www.asa.gob.sv/asa-lanza-sistema-de-informacion-hidrica-del-pais/',scope:'Nacional; localización de pozos y recursos hídricos',status:'Portal oficial; API de registros no verificada'},
 {name:'MARN – SIMIH, pozos de monitoreo',url:'https://srt.snet.gob.sv/simih/public/app/1/pozosmonitoreo',scope:'Red de monitoreo, nivel y calidad',status:'Visor oficial; API no verificada'}],
 'República Dominicana':[
 {name:'IGN – BRGM, Yaque del Sur',url:'https://yaquedelsur.ign.gob.do/',scope:'Cuenca Yaque del Sur; mapas hidrogeológicos',status:'Cobertura regional; no inventario nacional'},
 {name:'INDRHI – Datos abiertos',url:'https://transparencia.indrhi.gob.do/datos-abiertos/',scope:'Recursos hídricos',status:'Inventario nacional de pozos descargable no verificado'}],
 'Panamá':[{name:'MiAMBIENTE — SNIH',url:'https://miambiente.gob.pa/miambiente-de-4000-pozos-de-agua-en-panama-solo-1300-cuentan-con-sus-permisos/',scope:'Inventario hidrogeológico y permisos; estudio nacional 2025',status:'Publicación oficial; API por pozo no verificada'},{name:'IMHPA — mapa hidrogeológico',url:'https://www.imhpa.gob.pa/es/mapa-hidrogeologicopanama',scope:'Cartografía de referencia',status:'No acredita oferta o derecho de extracción'}],
 'Perú':[
 {name:'ANA – SNIRH',url:'https://www.gob.pe/86460-acceder-al-sistema-nacional-de-informacion-de-recursos-hidricos',scope:'Nacional; información hídrica',status:'Portal oficial'},
 {name:'ANA – Servicio cartográfico de pozos',url:'https://geosnirh.ana.gob.pe/server/services/ws_Pozos/MapServer/WMSServer?service=WMS&request=GetCapabilities',scope:'Servicio WMS listado por IDEP',status:'Acceso directo y atributos no verificados'}]
});
export function rainQuery({lon,lat,start,end}){
 if([lon,lat].some(v=>v==null||String(v).trim()===''||!Number.isFinite(Number(v)))||Math.abs(Number(lon))>180||Math.abs(Number(lat))>90)throw Error('Coordenadas inválidas');
 for(const d of [start,end])if(!/^\d{4}-\d{2}-\d{2}$/.test(d)||!Number.isFinite(Date.parse(d))||new Date(d).toISOString().slice(0,10)!==d)throw Error('Fecha inválida');
 if(start>end)throw Error('Fecha inicial posterior a fecha final');
 const q=new URL('https://power.larc.nasa.gov/api/temporal/daily/point');
 for(const [k,v] of Object.entries({parameters:'PRECTOTCORR',community:'AG',longitude:Number(lon),latitude:Number(lat),start:start.replaceAll('-',''),end:end.replaceAll('-',''),format:'JSON'}))q.searchParams.set(k,String(v));
 return q.href;
}
export function summarizeRain(data,start,end){
 const values=data?.properties?.parameter?.PRECTOTCORR;
 if(!values||typeof values!=='object')throw Error('Respuesta NASA POWER inválida');
 const days=[];let total=0,valid=0;
 for(let t=Date.parse(start);t<=Date.parse(end);t+=86400000){
  const date=new Date(t).toISOString().slice(0,10),key=date.replaceAll('-',''),v=values[key];
  const mm=typeof v==='number'&&Number.isFinite(v)&&v>=0?v:null;
  days.push({date,mm});if(mm!==null){total+=mm;valid++;}
 }
 return {days,valid,expected:days.length,total_mm:valid===days.length?total:null,partial_mm:valid?total:null};
}
export async function fetchRain(options,fetcher=fetch){
 const query=rainQuery(options),queries=[],values={};
 for(let t=Date.parse(options.start);t<=Date.parse(options.end);){
  const last=Math.min(t+366*86400000,Date.parse(options.end));
  const url=rainQuery({...options,start:new Date(t).toISOString().slice(0,10),end:new Date(last).toISOString().slice(0,10)});
  const response=await fetcher(url,{signal:AbortSignal.timeout(30000)});
  if(!response.ok)throw Error('NASA POWER HTTP '+response.status);
  const data=await response.json(),part=data?.properties?.parameter?.PRECTOTCORR;
  if(!part||typeof part!=='object')throw Error('Respuesta NASA POWER inválida');
  Object.assign(values,part);queries.push(url);t=last+86400000;
 }
 return {...summarizeRain({properties:{parameter:{PRECTOTCORR:values}}},options.start,options.end),query,queries,retrieved_at:new Date().toISOString(),source:'NASA POWER PRECTOTCORR'};
}
