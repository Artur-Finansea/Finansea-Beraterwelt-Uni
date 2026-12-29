import {useEffect, useRef, useState} from 'react'
import {api} from './api'
import {euros} from './retirement'
import './VorsorgeReport.css'

const labels=['Einzahlungen','Verlauf','Kosten','Ergebnis','Kaufkraft','Szenarien']
const disclaimer='Illustrative Modellrechnung vor Steuern · Annahmen veränderlich · Keine Garantie oder Empfehlung'
const months=n=>[n>=12&&Math.floor(n/12)+' J.',n%12>0&&n%12+' Mon.'].filter(Boolean).join(' ')||'Start'

function Badge({p}) {
    return <b className="vr-badge" style={{background:p.color}}>{p.code}</b>
}

export function Matrix({products,rows}) {
    return <table className="vr-matrix">
        <thead><tr><th scope="col">Kennzahl</th>{products.map(p=><th key={p.code} scope="col" style={{color:p.color}}>{p.code}{p.code==='A'?' · Referenz':''}</th>)}</tr></thead>
        <tbody>{rows.map(([title,...cells],i)=><tr key={i}><th scope="row">{title}</th>
            {cells.map((v,j)=><td key={j}>{v}</td>)}</tr>)}</tbody>
    </table>
}

function Bars({products,bars,costs}) {
    const peak=Math.max(0,...products.map((_,i)=>costs?bars.reduce((sum,b)=>sum+Math.abs(Number(b[i+1])),0):
        Math.max(0,...bars.map(b=>Math.abs(Number(b[i+1]))))))
    if(!peak)return <p className="vr-neutral">{costs?'Keine direkten Kosten ausgewiesen.':'Alle angezeigten Beträge liegen bei null.'}</p>
    const fill=(p,j)=>({backgroundColor:p.color,backgroundImage:j?'repeating-linear-gradient('+(j*35)+'deg,#ffffff70 0 2px,transparent 2px '+(4+j)+'px)':'none'})
    return <div className="vr-bars">
        {products.map((p,i)=><div className="vr-bar" key={p.code}>
            <strong><Badge p={p}/>{p.name}</strong>
            {costs?<><div className="vr-track">{bars.map(([key,...values],j)=>
                <span key={key} title={key+' · '+euros(values[i])} style={{...fill(p,j),width:Math.abs(Number(values[i]))/peak*100+'%'}}/>)}</div>
                <div className="vr-costs">{bars.map(([key,...values])=>Number(values[i])!==0&&<span key={key}>{key} <b>{euros(values[i])}</b></span>)}</div></>:
                bars.map(([key,...values],j)=>values.some(v=>Number(v)!==0)&&<div key={j} className="vr-barline">
                    <div><small>{key}</small><b>{euros(values[i])}</b></div>
                    <div className="vr-track"><span style={{...fill(p,j),width:Math.abs(Number(values[i]))/peak*100+'%'}}/></div>
                </div>)}
        </div>)}
    </div>
}

export function Timeline({products,year,setYear}) {
    const chart=useRef(null)
    const [width,resize]=useState(850)
    useEffect(()=>{
        const observer=new ResizeObserver(([entry])=>resize(Math.max(290,entry.contentRect.width)))
        observer.observe(chart.current)
        return ()=>observer.disconnect()
    },[])
    const left=width<500?80:105
    const span=width-left-(width<500?32:48)
    const [without,toggle]=useState(false)
    const keys=without?['closing','paid','without']:['closing','paid']
    const max=Math.max(...products.map(p=>p.months))
    const count=Math.ceil(max/12)
    const at=Math.min(year||count,count)
    const lines=products.map(p=>[{month:0,closing:p.opening,without:p.opening,paid:'0'},...p.years])
    const peak=Math.max(1,...lines.flatMap(line=>line.flatMap(r=>keys.map(k=>Number(r[k])))))
    const x=m=>left+span*m/max
    const y=v=>195-174*Number(v)/peak
    const ticks=[...new Set(width<500?[0,Math.floor(count/2),count]:[0,Math.round(count/4),Math.round(count/2),Math.round(3*count/4),count])].filter(t=>t===count||t*12<max*.88)
    const time=n=>Math.min(n*12,max)
    function point(e){
        const bounds=e.currentTarget.getBoundingClientRect()
        const pos=(e.clientX-bounds.left)/bounds.width
        const part=Math.max(0,Math.min(1,(pos*width-left)/span))
        setYear(Math.max(1,Math.min(count,part===1?count:Math.round(part*max/12))))
    }
    return <div className="vr-timeline">
        <div className="vr-chart-tools">
            <label><input type="checkbox" checked={without} onChange={e=>toggle(e.target.checked)}/> Ohne interne Kosten</label>
            <small>{without?'Orange gestrichelt · deckungsgleiche Linien überlagern sich. ':' '}Jahr im Diagramm oder am Regler wählen.</small>
        </div>
        {without&&products.some(p=>p.effect?.partial)&&<small>Enthaltene Fondskosten sind nicht isolierbar und bleiben in der Rendite.</small>}
        <svg ref={chart} viewBox={'0 0 '+width+' 228'} preserveAspectRatio="none" role="img"
             onPointerDown={point} onPointerMove={e=>{if(e.pointerType==='mouse'||e.buttons)point(e)}} aria-label="Kapital und kumulierte Beiträge je Variante in Euro">
            {[0,1,2,3,4].map(t=>{
                const v=t*peak/4
                return <g key={t}><path d={'M'+left+' '+y(v)+'h'+span} stroke="#d9e8ea"/>
                    <text x={left-7} y={y(v)+4} textAnchor="end">{v>=1e9?v.toExponential(1).replace('.',','):v.toLocaleString('de-DE',{maximumFractionDigits:0,notation:'compact'})} €</text></g>
            })}
            {ticks.map(t=><text key={t} x={x(time(t))} y="218" textAnchor="middle">{months(time(t))}</text>)}
            <line x1={x(time(at))} x2={x(time(at))} y1="12" y2="195" stroke="#68859b" strokeDasharray="3 4"/>
            {lines.map((line,i)=><g key={i} stroke={products[i].color}>
                {keys.map(key=><g key={key} stroke={key==='without'?'#ab580f':products[i].color}>
                    <polyline fill="none" strokeWidth={key==='paid'?2:3.5} strokeDasharray={key==='paid'?'1 6':key==='without'?'6 4':products[i].dash.join(' ')}
                        strokeLinecap="round" points={line.map(r=>x(r.month)+','+y(r[key])).join(' ')}/>
                    {line[at]&&<circle cx={x(line[at].month)} cy={y(line[at][key])} r={key==='paid'?3:5} strokeWidth="2" fill="white">
                        <title>{[products[i].code,months(line[at].month),euros(line[at][key])].join(' · ')}</title>
                    </circle>}
                </g>)}
            </g>)}
        </svg>
        <label>Jahr {at} <input type="range" min="1" max={count} value={at} aria-label="Jahr im Verlauf" onChange={e=>setYear(Number(e.target.value))}/></label>
        <div className="vr-year" aria-live="polite">{products.map((p,i)=>{
            const r=lines[i][at]
            return <div key={p.code}><strong style={{color:p.color}}>{p.code} · {r?months(r.month):'abgelaufen'}</strong>
                {r&&<><b>{euros(r.closing)}</b><small>Beiträge {euros(r.paid)}</small>{without&&<small className="vr-nocost">Ohne interne Kosten <b>{euros(r.without)}</b></small>}</>}</div>
        })}</div>
    </div>
}

function Annual({products}) {
    return products.map(p=><details key={p.code}><summary>{p.code} · {p.name} · Jahreswerte</summary>
        <div className="vr-scroll"><table className="table table-sm"><thead><tr>
            {['Stand','Eingezahlt gesamt','Kapital','Intern im Jahr','Extern im Jahr'].map(k=><th key={k}>{k}</th>)}
        </tr></thead><tbody>{p.years.map(r=><tr key={r.month}><td>{months(r.month)}</td>
            {['paid','closing','internal','external'].map(k=><td key={k}>{euros(r[k])}</td>)}</tr>)}</tbody></table></div>
    </details>)
}

function Legend({products}) {
    return <div className="vr-legend">{products.map(p=><div key={p.code} style={{color:p.color}}>
        <svg width="26" height="10" aria-hidden="true"><line x1="0" x2="26" y1="5" y2="5" stroke="currentColor" strokeDasharray={p.dash.join(' ')} strokeWidth="3"/></svg>
        {p.code} · {p.name} · {p.term}{p.code==='A'?' · Referenz':''}</div>)}</div>
}

export function Impact({products,block}){
    return <div className="vr-impact">
        {!block.knownZero&&<div className="vr-bridges">{products.map(p=>{
            const e=p.effect
            const negative=Number(e.compound)<0
            const share=Math.abs(Number(e.removed))/(Math.abs(Number(e.removed))+Math.abs(Number(e.compound))||1)
            return <article key={p.code} style={{'--tone':p.color}}>
                <strong><Badge p={p}/>{p.name}</strong>
                <div className="vr-equation">
                    <div><small>Interne Abzüge</small><b>{euros(e.removed)}</b></div>
                    <i>{negative?'−':'+'}</i>
                    <div><small>{negative?'Vermiedener Verlust':'Entgangener Ertrag'}</small><b>{euros(e.compound.replace('-',''))}</b></div>
                    <i>=</i>
                    <div><small>Kapitaldifferenz</small><b>{euros(e.impact)}</b></div>
                </div>
                <div className="vr-impactbar" aria-hidden="true">
                    {Number(e.impact)!==0&&!negative&&<><span style={{width:share*100+'%'}}/><span style={{flex:1}}/></>}
                </div>
                <div className="vr-balance"><span>Mit Kosten <b>{euros(p.closing)}</b></span>
                    <span>Ohne {e.partial?'bezifferte ':''}interne Kosten <b>{euros(e.without)}</b></span></div>
                {Number(p.external)!==0&&<small>Separat extern bezahlt · {euros(p.external)}</small>}
                {Number(p.settlement)!==0&&<small>Restablösung · {euros(p.settlement)}</small>}
            </article>
        })}</div>}
        {block.parts.length>0&&<Matrix products={products} rows={block.parts}/>}
        <details><summary>Alle Kostenpositionen</summary>
            <Matrix products={products} rows={[...block.rows,...block.zero]}/></details>
    </div>
}

function Section({view,n,year,setYear,start}) {
    const block=view.sections[n], products=view.products
    const chart=n===1?<Timeline {...{products,year,setYear}}/>:<Bars products={products} bars={block.bars} costs={n===2}/>
    return <section id={'vr-'+n} className={'vr-section vr-s'+n} tabIndex={-1}>
        <div className="vr-heading"><div><div className="eyebrow">Schritt {n+1} von {view.sections.length} &nbsp; / &nbsp; {labels[n]}</div><h2>{block.title}</h2></div>
            {start&&<button className="btn btn-light" onClick={()=>start(n)} aria-label={'Präsentieren · '+labels[n]}>▷ Präsentieren</button>}</div>
        <div className="vr-note">{block.text}</div>
        {n===2?<Impact products={products} block={block}/>:<div className="vr-columns">
            {chart}
            {n!==1&&<Matrix products={products} rows={block.rows}/>}
        </div>}
        {n===1&&<Annual products={products}/>}
    </section>
}

function Context({view}) {
    return <div className="vr-context">
        {view.notices.length>0&&<details><summary>Bewusst bestätigte Unterschiede ({view.notices.length})</summary>
            {view.notices.map((n,i)=><div key={i}>{view.products[n.index].code} · {n.effect}{n.delta!=null&&' · '+euros(n.delta)}</div>)}</details>}
        <details><summary>Annahmen · {view.model} · {view.stamp}</summary>
            <Matrix products={view.products} rows={view.assumptions}/></details>
        <small>{view.example&&'Fiktives Beispiel · '}{disclaimer}</small>
    </div>
}

export function Presentation({view,page,move,leave,year,setYear}) {
    const [full,fullscreen]=useState(!!document.fullscreenElement)
    useEffect(()=>{
        const change=()=>fullscreen(!!document.fullscreenElement)
        function key(e){
            if(e.target.matches('input,select')||e.ctrlKey||e.altKey||e.metaKey)return
            if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
                e.preventDefault()
                move(Math.max(0,Math.min(view.sections.length-1,page+(e.key==='ArrowRight'?1:-1))))
            }
        }
        document.addEventListener('keydown',key)
        document.addEventListener('fullscreenchange',change)
        return ()=>{document.removeEventListener('keydown',key);document.removeEventListener('fullscreenchange',change)}
    },[page,move,view])
    return <div className="vr-stage">
        <div className="vr-crown"><span className="av-brand">finansea <span>/ Vorsorge</span></span>
            <small>Modellrechnung vor Steuern · {view.state} · {view.stamp}</small>
            <button onClick={async()=>{
                try{
                    if(full)await document.exitFullscreen()
                    else await document.documentElement.requestFullscreen()
                }catch{window.alert('Vollbild ist hier gesperrt. Die Präsentation bleibt im Fenster verfügbar.')}
            }}>{full?'Fensteransicht':'Vollbild'}</button>
            <button onClick={leave}>Zurück zur Beratung</button></div>
        <div className="vr-content">
            {view.total>view.products.length&&<small>Auswahl aus {view.total} Varianten · Wechsel in der Beratung</small>}
            <Legend products={view.products}/>
            <Section {...{view,n:page,year,setYear}}/>
            <Context view={view}/>
        </div>
        <div className="vr-controls">
            <button className="btn btn-light" disabled={!page} onClick={()=>move(page-1)}>← Zurück</button>
            <div>{view.sections.map((s,i)=><button key={i} aria-label={s.title} aria-current={page===i?'step':undefined}
                onClick={()=>move(i)}>{i+1}<span> {labels[i]}</span></button>)}</div>
            <button className="btn btn-primary" onClick={()=>page+1===view.sections.length?leave():move(page+1)}>
                {page+1===view.sections.length?'Zur Übersicht':'Weiter →'}</button>
        </div>
    </div>
}

export function Overview({base,request,rates,setRates,start,year,setYear,fail,restoreSection,report,live}) {
    const [preview,toggle]=useState(null)
    const {view,error,serial,latest,issue}=report
    useEffect(()=>{
        if(view)restoreSection()
    },[view,restoreSection])
    async function download(){
        const current=latest.current
        try{
            const file=await api(base+'/pdf','POST',{...request,release:true})
            if(current.signal.aborted)return
            const a=document.createElement('a')
            a.href=URL.createObjectURL(file)
            a.download='Finansea-Vorsorgevergleich.pdf'
            a.click()
            setTimeout(()=>URL.revokeObjectURL(a.href),30000)
        }catch(e){if(!current.signal.aborted)fail(e)}
    }
    return <div className="vr-report">
        <div className="vr-options">
            <div><strong>Weitere Marktentwicklung</strong>

                {rates.map((r,i)=><label key={i}>Szenario {i+1} <input aria-label={'Marktrendite Szenario '+(i+1)} inputMode="decimal" placeholder="offen"
                    value={r} onChange={e=>setRates(rates.map((v,j)=>j===i?e.target.value:v))}/> %</label>)}
            </div>
            {view&&<>
                <button className="btn btn-light" onClick={()=>start(2)}>Kosten präsentieren</button>
                <button className="btn btn-primary" onClick={()=>toggle(preview===serial?null:serial)}>PDF-Vorschau</button>
            </>}
        </div>
        {issue?null:error?<p role="alert" className="alert alert-warning">{error}</p>:!view?<p role="status">Ergebnisse werden geprüft …</p>:<>
            {preview===serial&&<div className="vr-export"><strong>Finansea · Altersvorsorgevergleich als PDF</strong>
                <p>{view.state} · {view.stamp} · {view.products.length} von {view.total} Varianten</p>
                {view.products.map(p=><div key={p.code}>{p.code} · {p.name} · {p.market} p. a.</div>)}
                <p>Ausgangsfall {view.scenarios.map(s=>' + '+s.rate+' p. a.')} · inkl. Jahreswerten und bestätigten Unterschieden</p>
                <button className="btn btn-primary" onClick={download}>Freigeben und PDF herunterladen</button></div>}
            <div className="vr-meta"><strong>{live?'Vorschau':'Ausgangsfall'}</strong> · {view.state} · {view.stamp} · {view.products.length} von {view.total} Varianten</div>
            <div className="vr-cards">{view.products.map(p=><article key={p.code} style={{'--tone':p.color}}>
                <strong><Badge p={p}/>{p.name}</strong>
                <small>{p.rate} · {p.term}</small>
                <b>{euros(p.closing)}</b><small>Endkapital vor Steuern</small>
                <span>Einzahlungen <b>{euros(p.paid)}</b></span>
                {Number(p.opening)!==0&&<span>Startkapital <b>{euros(p.opening)}</b></span>}
                {Number(p.external)!==0&&<span>Extern bezahlt <b>{euros(p.external)}</b></span>}
                {Number(p.settlement)!==0&&<span>Restablösung <b>{euros(p.settlement)}</b></span>}
                <span>Direkte Kosten <b>{p.costs===null?'teilweise offen':euros(p.costs)}</b></span>
                <span>Ertrag nach Kosten <b>{euros(p.gain)}</b></span>
                <span>Kaufkraft <b>{euros(p.real)}</b></span>
                <span>Rendite p. a. <b>{p.annual==null?'nicht bestimmbar':Number(p.annual).toLocaleString('de-DE',{minimumFractionDigits:2,maximumFractionDigits:2})+' %'}</b></span>
            </article>)}</div>
            <div className="vr-insight">{view.sections[0].text}</div>
            <Context view={view}/>
            {view.sections.map((s,n)=><Section key={n} {...{view,n,year,setYear,start}}/>)}
        </>}
    </div>
}
