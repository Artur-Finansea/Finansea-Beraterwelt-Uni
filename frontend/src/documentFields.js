export const hints = {net:'Nettopolice', fee:'Separates Honorar', replacement:'Umdeckung'}
export const day = value => value?.split('-').reverse().join('.')
export const toggle = (list,key) => list.includes(key) ? list.filter(v=>v!==key) : [...list,key]
export const dateTime = value => new Date(value).toLocaleString('de-DE',{dateStyle:'medium',timeStyle:'short'})

export function stepFor(key) {
    if (/^(stock|goals|needs|priority|investment|horizon)/.test(key)) return 1
    if (/^(products|recommendation|noReason|next)/.test(key)) return 2
    return Object.hasOwn(hints,key) ? 3 : 0
}
