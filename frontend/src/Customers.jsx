import { useEffect, useEffectEvent, useState } from 'react'
import { api } from './api'
import { MeetingList } from './Meeting'
import History from './History'
import Documentation from './Documentation'
import Insurance from './Insurance'
import Retirement from './Retirement.jsx'

const groups = [
    ['Person', [
        ['salutation', 'Anrede'], ['birth_date', 'Geburtsdatum', 'date'],
        ['first_name', 'Vorname', 'text', 100], ['last_name', 'Nachname', 'text', 100],
    ]],
    ['Kontakt', [
        ['email', 'E-Mail-Adresse', 'email', 255], ['phone', 'Telefon', 'tel', 50],
        ['mobile', 'Mobilfunk', 'tel', 50],
    ]],
    ['Anschrift', [
        ['street', 'Straße', 'text', 150], ['house_number', 'Hausnummer', 'text', 20],
        ['postal_code', 'Postleitzahl', 'text', 5], ['city', 'Wohnort', 'text', 100],
    ]],
]

const base = '/api/customers'
const formatTime = value => new Date(value).toLocaleString('de-DE')

function StateLabel({ archived }) {
    return <span className={'badge rounded-pill ' + (archived ? 'text-bg-secondary' : 'active-file')}>
        {archived ? 'Archiviert' : 'Aktiv'}
    </span>
}

export function CustomerForm({ row, admin, advisors, submit, cancel, busy }) {
    const eligible = advisors.filter(person => person.role === 'berater' && person.is_active)
    const previousUnavailable = row.id && !eligible.some(person => person.id === row.advisor_id)
    return <form className="panel" onSubmit={submit}>
        <h1>{row.id ? 'Kundenakte bearbeiten' : 'Neuer Kunde'}</h1>
        <p>Mit * markierte Felder sind erforderlich.</p>
        <fieldset disabled={busy}>
            {admin && <label className="w-100 mb-3">Zuständiger Berater *
                <select name="advisor_id" className="form-select" defaultValue={row.advisor_id || ''} required>
                    <option value="">Bitte auswählen</option>
                    {previousUnavailable && <option value={row.advisor_id}>{row.advisor_name} (bisherige Zuordnung)</option>}
                    {eligible.map(person => <option key={person.id} value={person.id}>
                        {person.full_name} · {person.email}
                    </option>)}
                </select>
            </label>}
            {admin && !eligible.length && <p role="alert">Kein aktiver Berater verfügbar. Bitte die Benutzerverwaltung prüfen.</p>}
            {groups.map(([title, fields]) => <section key={title} className="form-block">
                <h2 className="h5">{title}</h2>
                <div className="row g-3">
                    {fields.map(([name, label, type, limit]) => {
                        const required = ['first_name', 'last_name'].includes(name)
                        return <label key={name} className="col-md-6">{label}{required && ' *'}
                            {name === 'salutation' ? <select className="form-select" name={name} defaultValue={row[name] || ''}>
                                <option value="">Keine Angabe</option>
                                <option>Herr</option><option>Frau</option><option>Divers</option>
                            </select> : <input name={name} className="form-control" defaultValue={row[name] || ''}
                                required={required} type={type} maxLength={limit}
                                pattern={name === 'postal_code' ? '[0-9]{5}' : undefined} />}
                        </label>
                    })}
                </div>
            </section>)}
            <button type="submit" className="btn btn-primary me-2">Speichern</button>
            <button type="button" className="btn btn-light" onClick={cancel}>Abbrechen</button>
        </fieldset>
    </form>
}

export function CustomerTable({ rows, open }) {
    if (!rows.length) return <p className="text-center py-4">Keine Kunden für diese Auswahl gefunden.</p>
    return <div className="table-responsive">
        <table className="table align-middle mb-0 customers">
            <thead><tr><th>Kundennummer</th><th>Name</th><th>Berater</th><th>Status</th><th>Aktion</th></tr></thead>
            <tbody>{rows.map(row => <tr key={row.id}>
                <td data-label="Nummer">{row.customer_number}</td>
                <td data-label="Name"><strong>{row.first_name} {row.last_name}</strong></td>
                <td data-label="Berater">{row.advisor_name}</td>
                <td data-label="Status"><StateLabel archived={row.is_archived}/></td>
                <td><button className="btn btn-light" onClick={() => open(row.id)}>Akte öffnen</button></td>
            </tr>)}</tbody>
        </table>
    </div>
}

const planned = new Set(['Aufgaben'])
const sections = ['Übersicht','Stammdaten','Beratungshistorie','Versicherungsverträge','Finanzanalyse','Beratungsdokumentation','Aufgaben']

function Details({ admin, row, edit, back, toggle, busy, openMeeting, failed, signOut }) {
    const [section, change] = useState('Übersicht')
    return <>
        <button className="btn btn-link px-0 mb-2" onClick={back} disabled={busy}>← Kundenübersicht</button>
        <article className="panel">
            <div className="d-flex flex-wrap justify-content-between gap-3">
                <div><p className="eyebrow">{row.customer_number}</p>
                    <h1>{row.first_name} {row.last_name}</h1>
                    <StateLabel archived={row.is_archived}/> · Berater: {row.advisor_name}
                </div>
                <div className="d-flex gap-2 align-items-start flex-wrap">
                    <button className="btn btn-primary" onClick={edit} disabled={busy}>Bearbeiten</button>
                    <button className="btn btn-outline-secondary" onClick={toggle} disabled={busy}>
                        {row.is_archived ? 'Reaktivieren' : 'Archivieren'}
                    </button>
                </div>
            </div>
            <nav aria-label="Kundenakte" className="file-tabs">{sections.filter(name=>!admin||name!=='Beratungsdokumentation').map(name=>
                <button key={name} aria-current={section===name?'page':undefined} onClick={()=>change(name)}>
                    {name}{planned.has(name) && <small>In Planung</small>}</button>)}</nav>
            {section==='Übersicht' && <div className="spread">
                <div>{row.email || 'Keine E-Mail hinterlegt'} · {row.mobile || row.phone || 'Keine Rufnummer'}</div>
                <button className="btn btn-primary" onClick={()=>change('Beratungshistorie')}>
                    {row.is_archived?'Verlauf ansehen':'Zur Kundenberatung →'}</button>
            </div>}
            {planned.has(section) && <p className="mb-0">{section} · In Planung</p>}
            {section==='Stammdaten' && <><div className="row mt-4">
                {groups.map(([title, fields]) => <section className="col-lg-4" key={title}>
                    <h2 className="h5">{title}</h2>
                    <dl>{fields.map(([key, label]) => <div key={key}>
                        <dt>{label}</dt>
                        <dd>{key === 'birth_date' && row[key] ? row[key].split('-').reverse().join('.') : row[key] || '–'}</dd>
                    </div>)}</dl>
                </section>)}
            </div>
            <small>Erstellt am {formatTime(row.created_at)} · Zuletzt geändert am {formatTime(row.updated_at)}</small></>}
        </article>
        {section==='Übersicht' && <MeetingList customer={row} open={openMeeting} failed={failed}/>}
        {!admin&&section==='Beratungsdokumentation'&&<Documentation key={row.id} customer={row} failed={failed}/>}
        {section==='Finanzanalyse' && <Retirement key={row.id} customer={row} failed={failed}/>}
        {section==='Beratungshistorie' && <History customer={row} {...{openMeeting,signOut}}/>}
        {section==='Versicherungsverträge' && <Insurance key={row.id} cid={row.id}/>}
    </>
}

export default function Customers({ user, signOut, initial, openMeeting }) {
    const admin = user.role === 'admin'
    const [advisors, setAdvisors] = useState([])
    const [rows, setRows] = useState(null)
    const [row, setRow] = useState(initial || null)
    const [editing, setEditing] = useState(false)
    const [filters, setFilters] = useState({q:'', status:'active', advisor_id:''})
    const [busy, setBusy] = useState(false)
    const [message, setMessage] = useState('')
    const [success, setSuccess] = useState('')

    function failed(error) {
        if (error.status === 401) return signOut()
        if (error.status === 404) {
            setRows(null)
            setRow(null)
            setEditing(false)
        }
        setMessage(error.status ? error.message : 'Verbindung fehlgeschlagen. Bitte erneut versuchen.')
    }
    const reportFailure = useEffectEvent(failed)
    // Nach einem Beraterwechsel eine bereits geöffnete Akte beim Fokuswechsel
    // erneut prüfen, ohne laufende Formulareingaben zu überschreiben.
    useEffect(() => {
        if (!row || busy) return
        let live = true
        async function verifyAccess() {
            try {
                await api(base + '/' + row.id)
            } catch (error) {
                if (live) reportFailure(error)
            }
        }
        window.addEventListener('focus', verifyAccess)
        const timer = setInterval(verifyAccess, 30000)
        return () => {
            live = false
            clearInterval(timer)
            window.removeEventListener('focus', verifyAccess)
        }
    }, [row, busy])
    useEffect(() => {
        if (row || editing) return
        let live = true
        const timer = setTimeout(async () => {
            const query = new URLSearchParams(filters)
            if (!filters.advisor_id) query.delete('advisor_id')
            try {
                const [data, accounts] = await Promise.all([
                    api(base + '?' + query), admin ? api('/api/users') : null,
                ])
                if (live) {
                    setRows(data.customers)
                    if (admin) setAdvisors(accounts.users)
                }
            } catch (error) {
                if (live) { setRows([]); reportFailure(error) }
            }
        }, 200)
        return () => { live = false; clearTimeout(timer) }
    }, [filters, row, editing, admin])

    function clear() {
        setMessage('')
        setSuccess('')
    }
    function filter(event) {
        clear()
        setRows(null)
        setFilters({...filters, [event.target.name]:event.target.value})
    }
    async function load(path, method, data, feedback = '') {
        clear()
        setBusy(true)
        try {
            const result = await api(path, method, data)
            setRow(result.customer)
            setEditing(false)
            setSuccess(feedback)
            window.scrollTo(0, 0)
        } catch (error) {
            failed(error)
            window.scrollTo(0, 0)
        } finally {
            setBusy(false)
        }
    }
    function save(event) {
        event.preventDefault()
        const data = Object.fromEntries(new FormData(event.currentTarget))
        if (admin) {
            data.advisor_id = Number(data.advisor_id)
            if (data.advisor_id === row?.advisor_id) delete data.advisor_id
            else if (row && !window.confirm('Zuständigkeit wechseln? Der bisherige Berater verliert Zugriff auf diese Akte.')) return
        }
        load(row ? base + '/' + row.id : base, row ? 'PATCH' : 'POST', data, 'Kundenakte gespeichert.')
    }
    function toggle() {
        const verb = row.is_archived ? 'reaktivieren' : 'archivieren'
        if (!window.confirm(row.first_name + ' ' + row.last_name + ' wirklich ' + verb + '?')) return
        load(base + '/' + row.id, 'PATCH', {is_archived: !row.is_archived},
            row.is_archived ? 'Kundenakte reaktiviert.' : 'Kundenakte archiviert.')
    }
    return <section className="customer-area">
        {message && <p role="alert" className="alert alert-danger">{message}</p>}
        {success && <p role="status" className="alert alert-success">{success}</p>}
        {busy && <p role="status">Bitte warten …</p>}
        {editing ? <CustomerForm row={row || {}} {...{admin, advisors, busy}} submit={save}
            cancel={() => {clear(); setEditing(false)}}/> :
            row ? <Details admin={admin} key={row.id} {...{row, busy, toggle, openMeeting, failed, signOut}} back={() => {clear(); setRows(null); setRow(null)}}
                edit={() => {clear(); setEditing(true)}}/> : <>
                <div className="d-flex justify-content-between gap-2 flex-wrap mb-4">
                    <h1>Kunden</h1>
                    <button className="btn btn-primary" disabled={busy || rows === null}
                        onClick={() => {clear(); setEditing(true)}}>+ Neuer Kunde</button>
                </div>
                <div className="panel">
                    <div className="filters mb-4">
                        <label>Suche<input className="form-control" type="search" name="q" maxLength={200}
                            value={filters.q} onChange={filter} placeholder="Name oder Kundennummer"/></label>
                        <label>Status<select className="form-select" name="status" value={filters.status} onChange={filter}>
                            <option value="active">Aktiv</option><option value="archived">Archiviert</option>
                            <option value="all">Alle</option>
                        </select></label>
                        {admin && <label>Berater<select className="form-select" name="advisor_id"
                            value={filters.advisor_id} onChange={filter}>
                            <option value="">Alle Berater</option>
                            {advisors.filter(a => a.role === 'berater').map(a =>
                                <option key={a.id} value={a.id}>{a.full_name}{!a.is_active && ' (inaktiv)'}</option>)}
                        </select></label>}
                    </div>
                    {rows === null ? <p role="status">Kunden werden geladen …</p> :
                        <CustomerTable rows={rows} open={id => load(base + '/' + id)}/>}
                </div>
            </>}
    </section>
}
