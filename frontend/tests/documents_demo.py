"""Nur für die isolierte lokale 008.3-Demo. Schreibt ausschließlich fiktive Beispiele."""
import os
from pathlib import Path
from tempfile import mkdtemp

from playwright.sync_api import sync_playwright, expect
from pypdf import PdfReader

PRIVATE = "INTERN-NICHT-AUSGEBEN"


def check(page, folder):
    page.set_default_timeout(9000)
    page.on("dialog", lambda d: d.accept())
    port = int(os.environ.get("DEMO_PORT", "8099"))
    page.goto(f"http://127.0.0.1:{port}/")
    page.get_by_text("Schnelllogin – Demo-Modus").wait_for()

    def click(label):
        page.get_by_role("button", name=label, exact=True).click()

    def field(name):
        return page.get_by_label(name, exact=True)

    def shot(name):
        page.screenshot(path=folder/(name+".png"))

    click("Artur")
    click("Kunden")
    click("+ Neuer Kunde")
    page.get_by_label("Vorname").fill("Nora")
    page.get_by_label("Nachname").fill("Seewald")
    click("Speichern")
    page.get_by_role("navigation", name="Kundenakte").get_by_text("Beratungshistorie").click()
    click("+ Neue Beratung")
    page.locator("form.newAdvice select[name=kind]").select_option(label="Vertragsberatung")
    field("Gesprächsanlass").fill("Umzug in eine größere Wohnung")
    click("Gespräch anlegen")
    field("Interne Gesprächsnotizen").fill(PRIVATE)
    click("Abschließen")
    page.get_by_text("Gespräch gespeichert.", exact=True).wait_for()
    click("Zurück zum Verlauf")
    click("Beratungsdokumentation")
    click("+ Neue Dokumentation")
    dialog = page.get_by_role("dialog")
    page.locator("#doc-meeting").select_option(index=1)
    for k,v in [("Beginn","14:00"),("Ende","14:50"),("Ort oder Kanal","Videogespräch"),("Initiator","Kundin"),
                ("Kundenwunsch","Hausrat und zwei Fahrräder auch unterwegs absichern."),
                ("Beratername","Robin Küste"),("Firma","Finansea · Fiktives Büro"),("Vermittlerstatus","Makler im Beispiel")]:
        field(k).fill(v)
    field("E-Mail Berater (optional)").fill("")
    field("Gesprächsdatum").fill("2026-12-29")
    click("Entwurf speichern")
    expect(dialog).to_contain_text("Gespeichert")
    click("Zur Liste")
    click("Fortsetzen")
    expect(field("Initiator")).to_have_value("Kundin")
    shot("dialog")
    click("Weiter →")
    field("Bestandsangabe").select_option(label="Keine Absicherung")
    field("Bedarf").fill("Schutz für die Einrichtung der neuen Wohnung und die beiden Fahrräder.")
    field("Prioritäten").fill("Diebstahlschutz außerhalb der Wohnung und ein Monatsbeitrag unter 25 €.")
    click("Weiter →")
    field("Art der Empfehlung").select_option(label="Mit Empfehlung")
    expect(field("Kundenentscheidung")).to_have_value("")
    for k,v in [("Gesellschaft","Fiktive Küstenversicherung"),("Tarif","Hafen Plus"),("Beitrag in Euro","18,90"),
                ("Leistung","Hausrat bis 65.000 € und Fahrräder bis insgesamt 3.000 €."),
                ("Besprochene Alternativen","Basistarif für 14,50 € monatlich ohne Fahrradschutz."),
                ("Individuelle Begründung","Die höhere Deckung berücksichtigt beide Fahrräder und bleibt im vereinbarten Budget."),
                ("Nächste Schritte","Nora prüft die Deckungssumme. Wir klären offene Fragen beim nächsten Termin.")]:
        field(k).fill(v)
    field("Zahlweise").select_option(label="Monatlich")
    page.set_viewport_size({"width":390, "height":844})
    assert dialog.evaluate("d=>d.scrollWidth <= d.clientWidth+1")
    shot("mobile")
    click("Weiter →")
    click("PDF-Vorschau")
    page.get_by_role("button", name="Schritt 3 · Kundenentscheidung fehlt. →").click()
    expect(field("Kundenentscheidung")).to_be_focused()
    field("Kundenentscheidung").select_option(label="Noch offen")
    click("Weiter →")
    page.set_viewport_size({"width":1366,"height":870})
    click("PDF-Vorschau")
    expect(page.get_by_role("button",name="Finalisieren")).to_be_enabled()
    expect(page.locator("iframe[title='PDF-Entwurf']")).to_be_visible()
    page.wait_for_load_state("networkidle")
    page.locator("iframe").scroll_into_view_if_needed()
    shot("preview")
    click("Finalisieren")
    with page.expect_download() as download:
        click("PDF herunterladen")
    path=folder/"Beispiel.pdf"
    download.value.save_as(path)
    text=" ".join(p.extract_text() for p in PdfReader(path).pages)
    assert PRIVATE not in text and "18,90 €" in text and "Noch offen" in text and "ENDFASSUNG" in text
    shot("list")
    click("Korrektur anlegen")
    expect(dialog).to_contain_text("Version 2")
    click("Zur Liste")
    expect(page.get_by_role("button", name="Fortsetzen")).to_be_visible()
    click("Abmelden")
    click("Administrator")
    click("Kunden")
    page.locator("tr").filter(has_text="Nora Seewald").first.get_by_role("button",name="Akte öffnen").click()
    expect(page.get_by_role("navigation", name="Kundenakte")).to_be_visible()
    expect(page.get_by_text("Beratungsdokumentation",exact=True)).to_have_count(0)


if __name__=="__main__":
    root=Path(__file__).resolve().parents[2]/"instance"
    root.mkdir(exist_ok=True)
    out=Path(mkdtemp(prefix="docs-",dir=root))
    print(out,flush=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge",headless=True)
        page=browser.new_page(locale="de-DE",viewport={"width":1366,"height":870})
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        try:
            check(page,out)
            assert not errors, errors
            print("Entwurf, Fortsetzen, Auswahl, Mobilformat, Feldsprung, Vorschau, Abschluss, PDF, Korrektur und Admin-Sperre OK")
        except Exception:
            page.screenshot(path=out/"error.png")
            print(errors)
            raise
        finally:
            browser.close()
