// Numeric SoilGrids values from the shared EarthEngine archive; never queries the provider again.
import {layers,depths} from './soil-engine.mjs';
export const SOILGRIDS_ARCHIVE='https://raw.githubusercontent.com/CarlosVargasM/DeltaX-EarthEngine/main/data/soilgrids/territories.json';
export async function loadSoilgrids(fetcher=fetch){
  const r=await fetcher(SOILGRIDS_ARCHIVE,{cache:'no-cache'});
  if(!r.ok)throw Error('Archivo SoilGrids no disponible: HTTP '+r.status);
  const a=await r.json();
  if(a?.schema!==1||a.statistics?.join()!=='mean,Q0.05,Q0.95'||a.depths_cm?.join()!==depths.join()||!Array.isArray(a.territories))throw Error('Esquema SoilGrids inesperado');
  for(const [k,[, ,unit]] of Object.entries(layers))if(a.properties?.[k]?.unit?.replace('dm3','dm³')!==unit)throw Error('Unidad inesperada: '+k);
  return a;
}
export function soilRows(archive,id){
  const t=archive.territories.find(x=>x.id===id);
  if(!t)return {status:'unknown',rows:[]};
  if(t.status!=='available')return {status:t.status,rows:[]};
  return {status:t.status,territory:t,rows:Object.entries(layers).flatMap(([k,[name,,unit]])=>depths.map((depth,i)=>{const [mean,low,high]=t.values[k][i];return {property:k,name,unit,depth,mean,low,high}}))};
}
