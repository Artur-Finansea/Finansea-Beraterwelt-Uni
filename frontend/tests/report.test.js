import {test} from 'node:test'
import assert from 'node:assert/strict'
import {createElement} from 'react'
import {renderToStaticMarkup} from 'react-dom/server'
import {createServer} from 'vite'

const server=await createServer({server:{middlewareMode:true,hmr:false,ws:false},appType:'custom'})
const {adjust}=await server.ssrLoadModule('/src/useReport.js')
const {Timeline,Matrix,Impact}=await server.ssrLoadModule('/src/VorsorgeReport.jsx')
await server.close()
const product={name:'Beispiel',months:14,code:'A',opening:'0',color:'#006e70',dash:[],
    years:[{month:12,paid:'1200',closing:'1190.30'},{month:14,paid:'1400',closing:'1392.01'}]}
const render=(component,props)=>renderToStaticMarkup(createElement(component,props))

test('Jahresmarkierung zeigt Backendwerte ohne Neuberechnung',()=>{
    const svg=render(Timeline,{products:[product],year:1})
    assert.match(svg,/1.190,30 €/)
    assert.match(svg,/1.200 €/)
    assert.doesNotMatch(svg,/1.392,01 €/)
})

test('Teiljahr und früheres Ende ohne künstliche Fortschreibung',()=>{
    const short={...product,code:'B',months:12,years:product.years.slice(0,1)}
    const svg=render(Timeline,{products:[product,short],year:2})
    assert.match(svg,/1 J. 2 Mon./)
    assert.match(svg,/1.392,01 €/)
    assert.match(svg,/abgelaufen/)
    assert.doesNotMatch(svg,/1.190,30 €/)
})

test('Auch identische und nicht bestimmbare Beträge erhalten eigene Spalten',()=>{
    const products='ABCDE'.split('').map(code=>({...product,code}))
    const table=render(Matrix,{products,rows:[['Ertrag','0 €','0 €','-1 €','offen','nicht bestimmbar']]})
    assert.match(table,/A · Referenz/)
    assert.match(table,/nicht bestimmbar/)
    assert.equal(table.match(/<td>/g).length,5)
    assert.equal(table.match(/>0 €/g).length,2)
})

test('Simulation behält die Ausgangsprodukte und ändert nur den gewählten Bereich',()=>{
    const products=[{rate:'100',market:'0'},{rate:'125',market:'0'}]
    const patch=adjust(products,null,'1','rate','100')
    assert.deepEqual(patch,[{},{rate:'100'}])
    assert.deepEqual(adjust(products,patch,'all','market','6'),[{market:'6'},{market:'6',rate:'100'}])
    assert.equal(products[1].rate,'125')
    assert.deepEqual(adjust(products,patch,'1','rate','125'),[{},{}])
})

test('Diagrammtitel enthalten ein einziges lesbares Label je Datenpunkt',()=>{
    const svg=render(Timeline,{products:[product],year:1})
    assert.match(svg,/<title>A · 1 J\. · 1\.190,30 €<\/title>/)
    assert.match(svg,/Ohne interne Kosten/)
})

test('Kostenwirkung trennt die Gebühr vom entgangenen Ertrag',()=>{
    const p={...product,closing:'95502.27',external:'0',settlement:'0',
        effect:{removed:'720.00',without:'97451.30',compound:'1229.03',impact:'1949.03'}}
    const html=render(Impact,{products:[p],block:{parts:[],rows:[],zero:[]}})
    for(const text of ['720 €','1.229,03 €','1.949,03 €','97.451,30 €','Alle Kostenpositionen'])assert.ok(html.includes(text))
})

test('Nullkosten bleiben abrufbar, die Gleichung wird ausgeblendet',()=>{
    const html=render(Impact,{products:[product],block:{knownZero:true,parts:[],rows:[],zero:[['Fonds','0 €']]}})
    assert.doesNotMatch(html,/vr-equation/)
    assert.match(html,/<details><summary>Alle Kostenpositionen/)
    assert.match(html,/Fonds/)
})
