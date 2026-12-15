import { numberKeys } from './finance.js'


export const phases = ['Kennenlernen','Situation verstehen','Nächste Schritte']
export const phase = i => i < 3 ? 0 : i < 8 ? 1 : 2
export const steps = [
    ['Ankommen','Schön, dass du da bist.','Wie möchtest du angesprochen werden? Wir haben etwa eine Stunde. Heute geht es um deine Ziele und darum, ob wir zusammenarbeiten möchten.',
        'Begrüßen, Getränk anbieten und Zeitrahmen abstimmen. Stell dich in zwei Minuten vor. Erkläre Auswahl, Vergütung und Grenzen des Vergleichs. Heute ist keine Unterschrift nötig.'],
    ['Alltag','Was bewegt dich gerade?','Wie verläuft ein typischer Arbeitstag? Was ist dir außerhalb der Arbeit wichtig? Was wird sich in nächster Zeit ändern?',
        'Lass Raum für die Geschichte hinter dem Termin. Frage nach beruflichen und privaten Plänen.'],
    ['Ziele','Wo möchtest du hin?','Was bedeutet finanzielle Sicherheit für dich? Woran würdest du erkennen, dass die Beratung zu dir passt?',
        'Frage nach bisherigen Erfahrungen und höre bei Enttäuschungen genau zu. Erwartungen wörtlich festhalten und am Ende wieder aufgreifen.'],
    ['Haushalt','Was bleibt jeden Monat?','Ordnen wir gemeinsam deine Einnahmen und laufenden Ausgaben. Was möchtest du regelmäßig zurücklegen?',
        'Zusätzliche gleich hohe Gehälter auf zwölf Monate verteilen. Kreditraten jeweils nur einmal ansetzen.'],
    ['Vermögen','Was gehört dir, was ist noch offen?','Vergleichen wir heutige Bestände getrennt von monatlichen Zahlungen.',
        'Unterscheide Immobilien und Wertpapiere von Restschulden. Besprecht die drei Grundlagen für den weiteren Vermögensaufbau.'],
    ['Einkommen','Wenn dein Einkommen wegfällt','Bei längerer Krankheit kann Geld fehlen. Bei dauerhaftem Ausfall stellt sich eine andere Frage. Wie viel möchtest du monatlich absichern?',
        'Krankheit, Ruhestand und Todesfall getrennt betrachten. Welche laufenden Ausgaben blieben Angehörigen? Ausschließlich Geldbeträge besprechen.'],
    ['Ruhestand','365 Tage frei im Jahr','Wie viel Geld möchtest du im Ruhestand monatlich zur Verfügung haben, gemessen an den Preisen von heute?',
        'Erst den Wunsch festhalten. Dann Entgeltpunkte erläutern. Individuelle Ansprüche erst später anhand der Renteninformation prüfen.'],
    ['Kaufkraft','Was kostet dein Alltag später?','Wie verändert sich der Preis desselben Warenkorbs über die Jahre?',
        'Wunsch aus dem Ruhestand übernehmen. Spiele verschiedene Annahmen durch. Keine Prognose versprechen.'],
    ['Finanzhaus','Wie steht dein Finanzhaus?','Wo fühlst du dich schon gut aufgestellt? Was möchtest du genauer prüfen?',
        'Von unten nach oben durchgehen. Die Einschätzung ersetzt keine vollständige Bedarfsanalyse.'],
    ['Abschluss','Wie geht es für dich weiter?','Möchtest du diese Themen gemeinsam genauer prüfen?',
        'Lies die Erwartungen wörtlich vor und lass Zeit für die Entscheidung. Bei Unsicherheit nachfragen. Termine abstimmen und anschließend interne Notizen ergänzen.'],
]
export const levels = [
    ['Finanzielle Grundbedürfnisse absichern',{liability:'Privathaftpflicht',medical:'Krankenversicherung',income:'Arbeitskraft',reserve:'Liquiditätsreserve'}],
    ['Lebensstandard erhalten',{pension:'Altersvorsorge',care:'Pflegevorsorge'}],
    ['Lebensstandard verbessern',{capital:'Freier Vermögensaufbau',dreams:'Persönliche Ziele'}],
]
export const states = ['Noch nicht besprochen','Zu prüfen','Bereits abgedeckt','Nicht relevant']
export const docs = {policies:'Versicherungsordner / Policen',pension:'Renteninformation',pay:'Letzte Gehaltsabrechnung',
    loans:'Kredit- und Sparverträge',company:'Betriebsrente, falls vorhanden'}
export const labels = {goals:'Deine Ziele',expectations:'Deine Erwartungen im Wortlaut',security:'Finanzielle Sicherheit',
    existing:'Vorhandene Absicherungen',review:'Noch zu prüfen',house:'Finanzhaus',numbers:'Alle Recheneingaben und Ergebnisse',
    decision:'Zusammenarbeit',agreement:'Vereinbarungen',documents:'Unterlagen',deadline:'Unterlagen bis',followup:'Folgetermin'}
export const questions = {work:'Beruf und Arbeitsalltag',personal:'Persönliche Situation',changes:'Anstehende Veränderungen',
    experience:'Bisherige Erfahrungen mit Finanzberatung',concerns:'Offene Fragen und Vorbehalte',notes:'Interne Gesprächsnotizen',...labels}

export function project(data) {
    const safe = {}
    for (const key of Object.keys(labels)) {
        if (!data.share?.includes(key)) continue
        if (key === 'numbers') {
            for (const k of numberKeys) safe[k] = data[k]
        } else safe[key] = data[key]
    }
    return safe
}
