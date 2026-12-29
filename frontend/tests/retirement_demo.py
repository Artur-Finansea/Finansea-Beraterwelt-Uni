"""Browserprüfung ab 008.2d. Nur in einer isolierten lokalen Demo ausführen."""
import os
from pathlib import Path
from tempfile import mkdtemp
from playwright.sync_api import sync_playwright, expect
from pypdf import PdfReader

PRIVATE = "INTERN-PRUEFVERMERK-748"


def check(p, folder):
    p.set_default_timeout(12000)
    p.on("dialog", lambda d: d.accept())
    port = int(os.environ.get("DEMO_PORT", "8095"))
    p.goto(f"http://127.0.0.1:{port}/")
    p.get_by_text("Schnelllogin – Demo-Modus").wait_for()

    def click(name):
        p.get_by_role("button", name=name, exact=True).click()

    def field(name):
        return p.get_by_label(name, exact=True)

    def step(n):
        p.locator('nav[aria-label="Vergleichsschritte"] button').nth(n-1).click()

    def fit(width):
        p.set_viewport_size({"width": width, "height": 768 if width == 1366 else 844})
        assert p.locator("dialog").evaluate("d=>d.scrollWidth<=d.clientWidth+1")

    def snapshot(key):
        p.screenshot(path=folder/(key+".png"))

    def compare(key, section, values):
        overview = p.locator(".vr-report")
        for value in values:
            expect(overview).to_contain_text(value)
        p.locator(".vr-options").scroll_into_view_if_needed()
        snapshot(key+"-overview")
        if not p.locator(".vr-export").count():
            click("PDF-Vorschau")
        with p.expect_download() as downloaded:
            click("Freigeben und PDF herunterladen")
        file = folder/(key+".pdf")
        downloaded.value.save_as(file)
        text = " ".join(" ".join(page.extract_text() for page in PdfReader(file).pages).split())
        assert PRIVATE not in text
        for value in values:
            assert value in text, (key, value)
        with p.expect_response(lambda r:r.url.endswith("/present")) as resp:
            click("Präsentieren · "+section)
        assert PRIVATE not in resp.value.text()
        stage = p.locator(".vr-stage")
        for value in values:
            expect(stage).to_contain_text(value)
        assert PRIVATE not in stage.inner_text()
        expect(stage).to_contain_text("von 6" if key in ("D","Five") else "von 5")
        expect(stage).not_to_contain_text("Was wäre, wenn")
        fit(1366)
        snapshot(key)
        if key == "A":
            click("Vollbild")
            p.wait_for_function("!!document.fullscreenElement")
            p.keyboard.press("Escape")
            p.wait_for_function("!document.fullscreenElement")
            expect(stage).to_be_visible()
            p.keyboard.press("ArrowRight")
            expect(field("Jahr im Verlauf")).to_have_value("30")
            field("Jahr im Verlauf").fill("12")
            field("Ohne interne Kosten").check()
            expect(stage.locator(".vr-nocost")).to_have_count(2)
            snapshot("line")
            fit(390)
            snapshot("mobile-line")
            click("← Zurück")
            snapshot("mobile")
            fit(1366)
            click("Weiter →")
            expect(field("Jahr im Verlauf")).to_have_value("12")
        click("Zurück zur Beratung")
        if key == "A":
            expect(field("Jahr im Verlauf")).to_have_value("12")
            expect(p.locator("#vr-1")).to_be_focused()
        if key == "D":
            expect(p.locator("#vr-5")).to_be_focused()
        print(key, values, "Übersicht, PDF, Präsentation OK", flush=True)

    click("Artur")
    click("Kunden")
    click("+ Neuer Kunde")
    p.get_by_label("Vorname").fill("Demo")
    p.get_by_label("Nachname").fill("Vorsorge")
    click("Speichern")
    click("Finanzanalyse")
    click("Beispiel laden")
    click("Unterschied beibehalten")
    p.get_by_label("Kurze Begründung").fill(PRIVATE)
    click("Unterschiede bestätigen")
    expect(p.locator(".vr-cards")).to_contain_text("45.000 €")
    click("Speichern")
    expect(p.locator(".vr-meta")).to_contain_text("Version 1")
    click("← Zur Akte")
    p.locator(".av-list").first.click()
    compare("A", "Einzahlungen", ["36.000 €", "45.000 €", "9.000 €", "Ertrag nach Kosten"])
    step(2)
    click("Vergleich vereinheitlichen")
    click("Änderungen übernehmen")
    expect(field("Sparbeitrag 2")).to_have_value("100")
    step(6)
    expect(p.locator(".vr-report")).not_to_contain_text("9.000 €")
    field("Jahr im Verlauf").fill("30")
    compare("B", "Verlauf", ["Kapitalverläufe decken sich", "36.000 €"])
    step(3)
    field("Beta 2").fill("2")
    step(6)
    expect(p.locator(".vr-cards")).to_contain_text("35.280 €")
    click("Speichern")
    expect(p.locator(".vr-meta")).to_contain_text("Version 2")
    compare("C", "Ergebnis", ["36.000 €", "35.280 €", "720 €"])
    click("Präsentieren · Kosten")
    expect(p.locator(".vr-stage")).to_contain_text("720 €")
    snapshot("cost")
    click("Zurück zur Beratung")
    # D und E ändern ausschließlich die Vorschau. Die gespeicherte Basis ist C.
    click("6 % simulieren")
    expect(p.locator(".vr-cards")).to_contain_text("95.502,27 €")
    expect(p.get_by_role("button", name="Speichern", exact=True)).to_be_disabled()
    snapshot("live")
    compare("LiveD", "Kosten", ["720 €", "1.229,03 €", "1.949,03 €", "95.502,27 €", "97.451,30 €"])
    click("Kosten präsentieren")
    expect(p.locator(".vr-stage")).to_contain_text("Schritt 3 von 5")
    fit(390)
    snapshot("mobile-cost")
    click("Wie entwickelt sich das Guthaben?")
    field("Ohne interne Kosten").check()
    expect(p.locator(".vr-nocost").last).to_contain_text("97.451,30 €")
    snapshot("mobile-d-line")
    assert p.locator(".vr-timeline svg").evaluate(
        "svg=>Array.from(svg.querySelectorAll('text')).every(t=>t.getBBox().x>=0 && t.getBBox().x+t.getBBox().width<=svg.viewBox.baseVal.width)")
    # Mit Touch einen früheren Zeitpunkt wählen, per Tastatur zum Ablauf.
    chart = p.locator(".vr-timeline svg")
    chart.tap(position={"x":135,"y":68})
    assert int(field("Jahr im Verlauf").input_value()) < 30
    field("Jahr im Verlauf").press("End")
    expect(field("Jahr im Verlauf")).to_have_value("30")
    fit(1366)
    snapshot("d-line")
    chart.hover(position={"x":240,"y":100})
    assert int(field("Jahr im Verlauf").input_value()) < 30
    field("Jahr im Verlauf").press("End")
    click("Zurück zur Beratung")
    p.get_by_role("button",name="Was wäre, wenn").click()
    field("Inflation simulieren").fill("2")
    expect(p.locator(".vr-cards")).to_contain_text("95.502,27 €")
    expect(p.locator(".vr-compare")).to_contain_text("Kaufkraft")
    expect(p.locator(".vr-compare small").first).to_contain_text("53.800,02 €")
    expect(p.locator(".vr-compare small").last).to_contain_text("52.724,02 €")
    snapshot("E")
    print("Kaufkraft E",p.locator(".vr-compare small").all_inner_texts(),flush=True)
    click("Zurücksetzen")
    expect(p.locator(".vr-cards")).to_contain_text("35.280 €")
    # Präzise Eingabe und Regler müssen denselben temporären Stand steuern.
    for title, expected in (("Marktrendite","0.25"),("Inflation","0.1"),("Sparrate","105"),("Laufzeit","31")):
        field(title+" Regler").press("ArrowRight")
        expect(field(title+" simulieren")).to_have_value(expected)
    expect(p.locator(".vr-meta")).to_contain_text("Vorschau")
    click("Zurücksetzen")
    expect(p.locator(".vr-cards")).to_contain_text("35.280 €")
    field("Laufzeit simulieren").fill("20")
    expect(p.locator(".vr-cards")).to_contain_text("23.520 €")
    click("Zurücksetzen")
    field("Geltungsbereich").select_option(value="1")
    field("Sparrate simulieren").fill("125")
    expect(p.locator(".vr-check")).to_contain_text("9.000 €")
    expect(p.get_by_role("button",name="Kundenansicht")).to_be_disabled()
    expect(p.locator(".vr-cards")).to_have_count(0)
    field("Begründung zur Simulation (intern)").fill(PRIVATE)
    click("Abweichungen bestätigen")
    expect(p.locator(".vr-cards")).to_contain_text("44.100 €")
    field("Sparrate simulieren").fill("130")
    expect(p.locator(".vr-check")).to_contain_text("10.800 €")
    click("Zurücksetzen")
    field("Marktrendite simulieren").fill("-3")
    expect(p.locator(".vr-impact")).to_contain_text("Vermiedener Verlust")
    for value in ("2","3","4","5","6"):
        field("Marktrendite simulieren").fill(value)
    expect(p.locator(".vr-cards")).to_contain_text("95.502,27 €")
    # Die alte Antwort trifft erst nach dem Zurücksetzen ein.
    held = []
    def pause(route):
        if route.request.post_data_json.get("simulation"):
            held.append(route)
        else:
            route.continue_()
    p.route("**/scenarios/report", pause)
    with p.expect_request(lambda r:r.url.endswith("/report")):
        field("Marktrendite simulieren").fill("7")
    click("Zurücksetzen")
    expect(p.locator(".vr-cards")).to_contain_text("35.280 €")
    assert len(held) == 1
    with p.expect_response(lambda r:r.url.endswith("/report")):
        held[0].continue_()
    p.unroute("**/scenarios/report",pause)
    expect(p.locator(".vr-cards")).to_contain_text("35.280 €")
    expect(p.locator(".vr-meta")).to_contain_text("Ausgangsfall")
    print("C-D-E-C, Laufzeit, Einzelwahl, neue Bestätigung, negative Rendite und verzögerte Antwort OK",flush=True)
    field("Marktrendite Szenario 1").fill("6")
    compare("D", "Szenarien", ["1.229,03 €", "97.451,30 €", "95.502,27 €", "1.949,03 €", "720 €"])
    click("← Zur Akte")
    p.locator(".av-list").first.click()
    expect(p.locator(".vr-cards")).to_contain_text("35.280 €")
    expect(field("Marktrendite Szenario 1")).to_have_value("")
    step(1)
    for _ in range(3):
        p.get_by_role("button",name="Duplizieren").first.click()
    field("Produktname 5").fill("Fiktiver Vorsorgetarif für die gemeinsame Präsentation " * 2)
    step(6)
    expect(p.locator(".vr-cards article")).to_have_count(5)
    field("Marktrendite Szenario 1").fill("6")
    field("Marktrendite Szenario 2").fill("-1")
    expect(p.locator(".vr-report")).to_contain_text("-1 % Markt")
    compare("Five", "Kaufkraft", ["36.000 €", "35.280 €"])
    p.locator(".vr-picker input").nth(2).uncheck()
    expect(p.locator(".vr-cards article")).to_have_count(4)
    click("Alle zeigen")
    expect(p.locator(".vr-cards article")).to_have_count(5)
    fit(390)
    field("Alternative").select_option(value="4")
    expect(p.locator(".vr-cards")).to_contain_text("Fiktiver Vorsorgetarif")
    p.locator(".vr-options").scroll_into_view_if_needed()
    snapshot("mobile-overview")
    click("Präsentieren · Einzahlungen")
    expect(p.locator(".vr-stage")).to_contain_text("Fiktiver Vorsorgetarif")
    fit(390)
    snapshot("mobile-five")
    click("Zurück zur Beratung")
    expect(field("Alternative")).to_have_value("4")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]/"instance"
    root.mkdir(exist_ok=True)
    folder = Path(mkdtemp(prefix="report-",dir=root))
    print(folder,flush=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge",headless=True)
        page = browser.new_page(locale="de-DE",has_touch=True,viewport={"width":1366,"height":768})
        errors = []
        page.on("pageerror",lambda e:errors.append(str(e)))
        # Der erste Sitzungsabruf vor dem Schnelllogin hat noch kein Cookie.
        unauthorized = []
        def check_response(response):
            if response.status >= 400:
                if response.status == 401 and response.url.endswith("/api/auth/me") and not unauthorized:
                    unauthorized.append(response.url)
                else:
                    errors.append((response.url,response.status))
        def check_console(msg):
            if msg.type in ("warning","error"):
                if "401" in msg.text and msg.location["url"].endswith("/api/auth/me"):
                    return
                errors.append(msg.text)
        page.on("response",check_response)
        page.on("console",check_console)
        try:
            check(page,folder)
            print("Initialer Sitzungsabruf vor Login",unauthorized,"Konsolenfehler",errors)
            assert not errors, errors
        except Exception:
            page.screenshot(path=folder/"error.png")
            print(errors)
            raise
        finally:
            browser.close()
