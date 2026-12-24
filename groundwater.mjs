import {label,number} from './csv.mjs';
// A registered well is not evidence of usable, authorized water.
export function wellSupply(row,i){
    const fields=['pozo_id','aporte_pozo_m3','volumen_autorizado_periodo_m3','fuente_pozo'];
    if(fields.every(k=>!row[k]))return {id:'',usable:null,source:'',status:'Sin datos de aporte autorizado'};
    const id=label(row,'pozo_id',i),source=label(row,'fuente_pozo',i);
    const measured=number(row,'aporte_pozo_m3',i),authorized=number(row,'volumen_autorizado_periodo_m3',i);
    return {id,usable:measured,source,status:measured>authorized?'Aporte supera volumen autorizado en '+(measured-authorized)+' m³; balance físico, no autorización legal':'Aporte declarado; verificar respaldo y autorización'};
}
export function balanceWithSupply(gross,supply){
    if(!Number.isFinite(gross)||gross<0)throw Error('Riego bruto inválido');
    return supply.usable===null?{coverage:null,remaining:null}:{coverage:gross===0?100:Math.min(100,100*supply.usable/gross),remaining:Math.max(0,gross-supply.usable)};
}
