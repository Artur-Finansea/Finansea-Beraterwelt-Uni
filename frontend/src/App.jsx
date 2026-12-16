import { useEffect, useState } from 'react'
import 'bootstrap/dist/css/bootstrap.min.css'
import './index.css'
import { api } from './api'
import Customers from './Customers'
import Meeting from './Meeting'
import History from './History'

function Password({ name = 'password', label = 'Passwort', current = false }) {
    const [show, setShow] = useState(false)
    return <div className="mb-3">
        <label htmlFor={name}>{label}</label>
        <div className="input-group">
            <input id={name} name={name} type={show ? 'text' : 'password'} required
                minLength={current ? 1 : 15} maxLength={128} className="form-control"
                autoComplete={current ? 'current-password' : 'new-password'} />
            <button type="button" className="btn reveal" aria-pressed={show}
                onClick={() => setShow(!show)}>{show ? 'Ausblenden' : 'Anzeigen'}</button>
        </div>
        {!current && <small>15 bis 128 Zeichen</small>}
    </div>
}

function Email({ value = '' }) {
    return <label className="mb-3 w-100">E-Mail-Adresse
        <input className="form-control" type="email" autoComplete="username"
            name="email" defaultValue={value} maxLength={255} required />
    </label>
}

export function Login({ submit, busy, notice, demoAccounts = [], quickLogin }) {
    return <main className="login">
        <section className="intro">
            <div className="wordmark"><span>F</span> Finansea</div>
            <div><p className="eyebrow">Beraterwelt</p>
                <h1>Willkommen<br/>zurück.</h1>
                <p>Ihr persönlicher Zugang zum Berater-Dashboard.</p>
            </div>
            <small>Finansea · Beraterwelt</small>
        </section>
        <section className="loginForm">
            <form onSubmit={submit}>
                <p className="eyebrow">Kontozugang</p>
                <h2>Anmelden</h2>
                <p className="mb-4">Geben Sie Ihre Zugangsdaten ein.</p>
                {notice}
                <Email />
                <Password current />
                <button className="btn btn-primary w-100 mt-2" disabled={busy}>
                    {busy ? 'Anmeldung läuft …' : 'Anmelden'}
                </button>
                {import.meta.env.VITE_LOCAL_DEMO === 'true' && demoAccounts.length > 0 &&
                    <fieldset className="demoLogin" disabled={busy}>
                        <legend>Schnelllogin – Demo-Modus</legend>
                        <p>Nur lokal · Separate Demo-Datenbank</p>
                        <div className="d-flex flex-wrap gap-2">
                            {demoAccounts.map(({alias, label}) =>
                                <button key={alias} type="button" className="btn flex-grow-1"
                                    onClick={() => quickLogin(alias)}>{label}</button>)}
                        </div>
                    </fieldset>}
            </form>
        </section>
    </main>
}

export function Dashboard({ user }) {
    const [count, setCount] = useState('…')
    const [total, setTotal] = useState('…')
    const [status, setStatus] = useState('Verbindung wird hergestellt …')
    useEffect(() => {
        api('/api/customers/count').then(data => setCount(data.active))
            .catch(() => setCount('Nicht verfügbar'))
        api('/api/history').then(data => setTotal(data.rows.length))
            .catch(() => setTotal('Nicht verfügbar'))
        api('/api/status').then(data => setStatus(data.status))
            .catch(() => setStatus('Backend nicht erreichbar'))
    }, [])
    return <>
        <p className="eyebrow">Übersicht</p>
        <h1>Berater-Dashboard</h1>
        <p>Willkommen, {user.full_name}!</p>
        <section className="row g-3 my-3" aria-label="Dashboard-Kennzahlen">
            {['Aktive Kunden', 'Beratungsgespräche', 'Offene Aufgaben'].map((title, index) =>
                <div className="col-md-4" key={title}>
                    <article className="panel"><h2 className="h6">{title}</h2>
                        {index < 2 ? <strong className="fs-2">{index === 0 ? count : total}</strong> : <small>In Planung</small>}
                    </article>
                </div>)}
        </section>
        <small role="status">Backend-Status: {status}</small>
    </>
}

function Users({ users, user, run, refresh, signOut, busy, clear }) {
    const [edit, setEdit] = useState(null)
    function select(next) {
        clear()
        setEdit(next)
    }
    function save(event) {
        event.preventDefault()
        const data = Object.fromEntries(new FormData(event.currentTarget))
        run(async () => {
            const path = '/api/users' + (edit.id ? '/' + edit.id : '')
            if (edit.reset) {
                await api(path + '/reset-password', 'POST', data)
            } else {
                await api(path, edit.id ? 'PATCH' : 'POST', data)
            }
            setEdit(null)
            if (edit.id === user.id) return refresh(true)
            await refresh()
            return 'Änderungen gespeichert.'
        })
    }
    return <>
        <div className="d-flex flex-wrap justify-content-between gap-2 mb-4">
            <h1>Benutzerverwaltung</h1>
            {!edit && <button className="btn btn-primary" disabled={busy} onClick={() => select({})}>+ Benutzer anlegen</button>}
        </div>
        {edit ? <form className="panel narrow" onSubmit={save}>
            {edit.reset ? <>
                <h2 className="h4">Passwort zurücksetzen</h2>
                <p>{edit.email} · Alle Sitzungen dieses Kontos werden beendet.</p>
                <Password name="new_password" label="Neues Passwort" />
            </> : <>
                <h2 className="h4">{edit.id ? 'Konto bearbeiten' : 'Neues Konto'}</h2>
                <label className="w-100 mb-3">Vollständiger Name
                    <input className="form-control" name="full_name" required maxLength={150} defaultValue={edit.full_name} />
                </label>
                <Email value={edit.email} />
                <label className="w-100 mb-3">Rolle
                    <select className="form-select" name="role" defaultValue={edit.role || 'berater'}>
                        <option value="berater">Berater</option><option value="admin">Administrator</option>
                    </select>
                </label>
                {!edit.id && <Password label="Startpasswort" />}
            </>}
            <button className="btn btn-primary" disabled={busy}>Speichern</button>
            <button type="button" className="btn" disabled={busy} onClick={() => select(null)}>Abbrechen</button>
        </form> : <div className="panel">
            {users.map(item => <article className="account" key={item.id}>
                <div><strong>{item.full_name}</strong><br/>{item.email}</div>
                <div>{item.role === 'admin' ? 'Administrator' : 'Berater'} · {item.is_active ? 'Aktiv' : 'Inaktiv'}</div>
                <div className="d-flex flex-wrap gap-2">
                    <button className="btn btn-light" disabled={busy} onClick={() => select(item)}>Bearbeiten</button>
                    {user.id !== item.id && <button className="btn btn-light" disabled={busy}
                        onClick={() => select({...item, reset:true})}>Passwort zurücksetzen</button>}
                    <button className="btn btn-outline-secondary" disabled={busy} onClick={() => run(async () => {
                        await api('/api/users/' + item.id, 'PATCH', {is_active: !item.is_active})
                        if (item.id === user.id) return signOut()
                        await refresh()
                    })}>{item.is_active ? 'Deaktivieren' : 'Reaktivieren'}</button>
                </div>
            </article>)}
        </div>}
    </>
}

export function Workspace({ user, page, navigate, logout, busy, children }) {
    return <>
        <header><nav className="container d-flex align-items-center flex-wrap gap-2 py-3" aria-label="Hauptnavigation">
            <div className="wordmark me-auto"><span>F</span> Finansea</div>
            {['Dashboard', 'Kunden', 'Beratungshistorie', ...(user.role === 'admin' ? ['Benutzer'] : []), 'Mein Profil'].map(name =>
                <button className="btn" aria-current={page === name ? 'page' : undefined}
                    key={name} disabled={busy} onClick={() => navigate(name)}>{name}</button>)}
            <button className="btn" disabled={busy} onClick={logout}>Abmelden</button>
        </nav>
        <div className="planned"><div className="container py-2 d-flex flex-wrap gap-3">
            <strong>In Planung</strong>
            <span aria-disabled="true">Aufgaben</span>
        </div></div>
        </header>
        <main className="container py-5">
            <div className="mb-4 identity">{user.full_name} · {user.role === 'admin' ? 'Administrator' : 'Berater'}</div>
            {children}
        </main>
    </>
}

export default function App() {
    const [demoAccounts, setDemoAccounts] = useState([])
    const [user, setUser] = useState(undefined)
    const [users, setUsers] = useState([])
    const [page, setPage] = useState('Dashboard')
    const [meeting, setMeeting] = useState(null)
    const [returnRow, setReturnRow] = useState(null)
    const [busy, setBusy] = useState(false)
    const [message, setMessage] = useState(null)
    useEffect(() => {
        if (import.meta.env.VITE_LOCAL_DEMO !== 'true') return
        let live = true
        api('/api/auth/demo').then(({accounts}) => {
            if (live && Array.isArray(accounts)) setDemoAccounts(accounts)
        }).catch(() => { if (live) setDemoAccounts([]) })
        return () => { live = false }
    }, [])
    function signOut() {
        setMeeting(null)
        setReturnRow(null)
        setUser(null)
        setUsers([])
        setPage('Dashboard')
        setMessage(null)
    }
    useEffect(() => {
        let active = true
        api('/api/auth/me').then(data => { if (active) setUser(data.user) })
            .catch(error => {
                if (!active) return
                setUser(null)
                if (error.status !== 401) setMessage({error:true, text:'Backend nicht erreichbar.'})
            })
        return () => { active = false }
    }, [])
    useEffect(() => {
        if (!user || busy) return
        let active = true
        function check() {
            api('/api/auth/me').then(data => {
                if (active && data.user.id !== user.id) signOut()
            }).catch(error => { if (active && error.status === 401) signOut() })
        }
        window.addEventListener('focus', check)
        const timer = setInterval(check, 30000)
        return () => {
            active = false
            window.removeEventListener('focus', check)
            clearInterval(timer)
        }
    }, [user, busy])
    async function run(action) {
        setBusy(true)
        setMessage(null)
        try {
            const text = await action()
            if (text) setMessage({text})
        } catch (error) {
            if (error.status === 401 && user) signOut()
            setMessage({error:true, text:error.status ? error.message : 'Backend nicht erreichbar.'})
        } finally {
            setBusy(false)
        }
    }
    async function refresh(self = false) {
        if (self) setUser((await api('/api/auth/me')).user)
        setUsers((await api('/api/users')).users)
    }
    function navigate(name) {
        setReturnRow(null)
        setMessage(null)
        if (name === 'Benutzer') return run(async () => { await refresh(); setPage(name) })
        setPage(name)
    }
    const notice = message && <div role="alert" className={'alert ' + (message.error ? 'alert-danger' : 'alert-success')}>{message.text}</div>
    if (user === undefined) return <main className="container py-5">Sitzung wird geprüft …</main>
    if (!user) return <Login busy={busy} notice={notice} demoAccounts={demoAccounts}
        quickLogin={import.meta.env.VITE_LOCAL_DEMO === 'true' ? alias => run(async () => {
            setUser((await api('/api/auth/demo-login', 'POST', {alias})).user)
        }) : undefined}
        submit={event => {
        event.preventDefault()
        const data = Object.fromEntries(new FormData(event.currentTarget))
        run(async () => setUser((await api('/api/auth/login', 'POST', data)).user))
    }}/>
    if (meeting) return <Meeting {...meeting} signOut={signOut} close={row => {
        if (row) setPage('Kunden')
        setReturnRow(row)
        setMeeting(null)
    }}/>
    return <Workspace user={user} page={page} navigate={navigate} busy={busy}
        logout={() => run(async () => { await api('/api/auth/logout', 'POST'); signOut() })}>
        {demoAccounts.length > 0 && <p className="badge demoFlag">Demo-Modus · lokale Testdaten</p>}
        {notice}
        {busy && <p role="status">Anfrage läuft …</p>}
        {page === 'Dashboard' && <Dashboard user={user}/>}
        {page === 'Kunden' && <Customers user={user} signOut={signOut} initial={returnRow} openMeeting={setMeeting}/>}
        {page === 'Beratungshistorie' && <History openMeeting={setMeeting} signOut={signOut}/>}
        {page === 'Benutzer' && user.role === 'admin' &&
            <Users {...{user, users, run, refresh, busy, signOut}} clear={() => setMessage(null)}/>}
        {page === 'Mein Profil' && <form className="panel narrow" onSubmit={event => {
            event.preventDefault()
            const data = Object.fromEntries(new FormData(event.currentTarget))
            run(async () => {
                await api('/api/auth/change-password', 'POST', data)
                signOut()
                return 'Passwort geändert. Bitte erneut anmelden.'
            })
        }}>
            <h1>Mein Profil</h1><p>{user.full_name} · {user.email}</p>
            <h2 className="h4">Passwort ändern</h2>
            <Password name="current_password" label="Bisheriges Passwort" current />
            <Password name="new_password" label="Neues Passwort" />
            <button className="btn btn-primary" disabled={busy}>Passwort ändern</button>
        </form>}
    </Workspace>
}
