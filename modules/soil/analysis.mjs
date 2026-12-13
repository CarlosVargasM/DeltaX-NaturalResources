import { number, label } from './csv.mjs';

export function analyze(input) {
    const sites = new Map();
    input.forEach((row, i) => {
        const name = label(row, 'sitio', i);
        const values = [number(row, 'ph', i, { max: 14 }), number(row, 'humedad_pct', i, { max: 100 }),
            number(row, 'carbono_pct', i, { max: 100 })];
        const totals = sites.get(name) ?? [0, 0, 0, 0];
        sites.set(name, [totals[0] + 1, ...values.map((value, j) => value + totals[j + 1])]);
    });
    return {
        columns: ['Sitio', 'Muestras', 'pH medio', 'Humedad media (%)', 'Carbono orgánico medio (%)'],
        rows: [...sites].map(([name, [count, ...values]]) => [name, count, ...values.map(value => value / count)]),
        summary: input.length + ' muestras · ' + sites.size + ' sitios',
    };
}
