import { label, number } from './csv.mjs';
import { wellSupply, balanceWithSupply } from './groundwater.mjs';

export function analyze(input) {
    const keys = new Set();
    const rows = input.map((row, i) => {
        const area = number(row, 'ha', i, { min: Number.EPSILON });
        const rain = number(row, 'precipitacion_efectiva_mm', i);
        const reference = number(row, 'eto_mm', i);
        const coefficient = number(row, 'kc', i);
        const efficiency = number(row, 'eficiencia_pct', i, { min: Number.EPSILON, max: 100 });
        const crop = reference * coefficient;
        const deficit = Math.max(0, crop - rain);
        const parcel=label(row,'parcela',i),period=label(row,'periodo',i);
        const key=JSON.stringify([parcel,period]);
        if(keys.has(key))throw Error('Balance duplicado por parcela y período: '+parcel);
        keys.add(key);
        const gross=deficit * 10 * area * 100 / efficiency;
        const supply=wellSupply(row,i), balance=balanceWithSupply(gross,supply);
        return [parcel,period,area,rain,crop,deficit,gross,label(row,'fuente',i),
            supply.id,supply.usable??'',balance.coverage??'',balance.remaining??'',supply.source,supply.status];
    });
    return {
        columns: ['Parcela', 'Período', 'Hectáreas', 'Precipitación efectiva (mm)',
            'Evapotranspiración del cultivo (mm)', 'Déficit neto (mm)', 'Riego bruto estimado (m³)', 'Fuente', 'Pozo', 'Aporte declarado (m³)', 'Cobertura de riego (%)', 'Riego no cubierto (m³)', 'Fuente del aporte', 'Estado del aporte'],
        rows, summary: rows.length + ' balances por parcela y período',
    };
}
