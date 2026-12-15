import {test} from 'node:test'
import assert from 'node:assert/strict'
import {createElement} from 'react'
import {renderToStaticMarkup} from 'react-dom/server'
import {createServer} from 'vite'
import {calculate} from '../src/finance.js'
import {project,steps} from '../src/guideData.js'

const model = {average:51944,ceiling:101400,point:42.52,year:2026}
const sample = {net:'3000',gross:'4000',salaries:'12',replacement:'79',housing:'1500',
    living:'650',other:'50',years:'45',wish:'2500',inflation:'2.5',horizon:'35'}
test('Monatswerte, Rentenpunkte und Kaufkraft bleiben getrennt',()=>{
    const r=calculate(sample,model)
    assert.equal(r.surplus,900)
    assert.equal(r.loss,630)
    assert.equal(r.future,2500*1.025**35)
    assert.equal(r.pension,48000/51944*45*42.52)
    assert.equal(r.gap,2500-r.pension)
    assert.equal(r.purchasing,100/1.025**35)
})
test('Grenzen bei Überdeckung, Kosten, Sonderzahlung und Beitragsgrenze',()=>{
    const r=calculate({...sample,salaries:'13',gross:'10000',horizon:'0',covered:'700',
        target:'500',loans:'5000',extra:'5000'},model)
    assert.equal(r.points,101400/51944)
    assert.equal(r.gap,0)
    assert.equal(r.protection,0)
    assert.equal(r.net,3250)
    assert.equal(r.future,2500)
    assert.equal(r.surplus,-3850)
})
const vite = await createServer({server:{middlewareMode:true,hmr:false,ws:false},appType:'custom'})
const {Presentation}=await vite.ssrLoadModule('/src/Meeting.jsx')
const {Guide}=await vite.ssrLoadModule('/src/Guide.jsx')
await vite.close()
test('Kundenmodus übernimmt ausschließlich erlaubte und freigegebene Felder',()=>{
    const data=project({...sample,share:['goals','notes','work'],goals:'Segeln',notes:'Privat',work:'Intern'})
    assert.deepEqual(data,{goals:'Segeln'})
    for(const step of steps.keys()){
        const html=renderToStaticMarkup(createElement(Presentation,{data,step}))
        assert.doesNotMatch(html,/Privat|Intern|<textarea|<input|Pausieren|Gespräch abschließen|3\.000/)
        if(step===9) assert.match(html,/Segeln/)
    }
})
test('Erwartungen und Finanzhaus erscheinen im Rückblick',()=>{
    const data={...sample,expectations:'Wörtlich',house:{care:'Zu prüfen'},share:['expectations','house','numbers']}
    const html=renderToStaticMarkup(createElement(Guide,{data:project(data),step:9,customer:true,results:calculate(data,model)}))
    assert.match(html,/Wörtlich/)
    assert.match(html,/Zu prüfen/)
    assert.match(html,/Modellwerte/)
})

test('Freigegebene Diagramme funktionieren in allen Rechenschritten',()=>{
    const data=project({...sample,share:['numbers']})
    for (const step of [3,4,5,6,7]) {
        const html=renderToStaticMarkup(createElement(Presentation,{data,step,results:{...calculate(data,model),model}}))
        assert.match(html,/class="bars"/)
        assert.doesNotMatch(html,/NaN|undefined|<input|<textarea/)
    }
})
