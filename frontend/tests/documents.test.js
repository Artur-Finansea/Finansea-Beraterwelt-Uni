import {stepFor} from '../src/documentFields.js'
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {createElement} from 'react'
import {renderToStaticMarkup} from 'react-dom/server'
import {createServer} from 'vite'

const vite=await createServer({server:{middlewareMode:true,hmr:false,ws:false},appType:'custom'})
const {DocumentList, EditorFields}=await vite.ssrLoadModule('/src/Documentation.jsx')
await vite.close()

const html=(component,props)=>renderToStaticMarkup(createElement(component,props))
const fields=(step, values={})=>html(EditorFields,{step,f:{people:[],given:[],products:[],contracts:[],comparisons:[],...values},
    sources:{meetings:[],comparisons:[],contracts:[]}})

test('Entwürfe und unveränderliche Endfassungen unterscheiden',()=>{
    const finished={id:1,own:true,finished:'2026-12-29T10:00:00Z'}
    const view=html(DocumentList,{rows:[finished,{id:2,previous:1}]})
    assert.match(view,/Fortsetzen/)
    assert.match(view,/PDF herunterladen/)
    assert.doesNotMatch(view,/Korrektur anlegen/)
    assert.doesNotMatch(html(DocumentList,{rows:[finished],archived:true}),/Neue Dokumentation|Korrektur anlegen/)
    assert.doesNotMatch(html(DocumentList,{rows:[{...finished,own:false}]}),/Korrektur anlegen/)
})
test('Hinweise werden nur nach Auswahl sichtbar',()=>{
    assert.doesNotMatch(fields(3),/checked|textarea/)
    assert.match(fields(3,{given:['fee']}),/Hinweis zu Separates Honorar/)
    assert.doesNotMatch(fields(1),/Zeithorizont/)
    assert.match(fields(1,{investmentCase:true}),/Zeithorizont/)
})
test('Produktentscheidung ist leer und Abweichung bedingt',()=>{
    const initial=fields(2,{recommendation:'Mit Empfehlung',products:[{}]})
    assert.match(initial,/Kundenentscheidung/)
    assert.doesNotMatch(initial,/Abweichende Entscheidung|selected="">Noch offen/)
    const multi=fields(2,{recommendation:'Mit Empfehlung',products:[{decision:'Abweichend entschieden'},{decision:'Noch offen'}]})
    assert.match(multi,/Abweichende Entscheidung/)
    assert.match(multi,/Produkt 2/)
    assert.match(fields(2,{recommendation:'Ohne konkrete Empfehlung'}),/Warum keine Empfehlung/)
})
test('Fehler verweisen auf den passenden Bearbeitungsschritt',()=>{
    assert.deepEqual(['people.0.role','stock.2.service','products.1.decision','replacement'].map(stepFor),[0,1,2,3])
})
