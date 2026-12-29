"""Nur in der lokalen Integrationsdemo auf 8083. Erzeugt eine fiktive Akte."""
import os
from uuid import uuid4
from playwright.sync_api import sync_playwright, expect


def check(page):
    page.set_default_timeout(6000)
    page.on("dialog", lambda dialog: dialog.accept())
    port = int(os.environ.get("DEMO_PORT", "8083"))
    page.goto(f"http://127.0.0.1:{port}/")
    page.get_by_text("Schnelllogin – Demo-Modus").wait_for()
    name = "Testsee" + "".join(chr(97 + int(i, 16)) for i in uuid4().hex[:8])
    row = page.locator("tr").filter(has_text=name)

    def click(label):
        page.get_by_role("button", name=label, exact=True).click()

    def field(label):
        return page.get_by_label(label, exact=True)

    def step(index):
        page.locator('nav[aria-label="Vergleichsschritte"] button').nth(index).click()

    def switch(role):
        click("Abmelden")
        click(role)
        click("Kunden")

    def fit(width):
        page.set_viewport_size({"width": width, "height": 890})
        expect(page.locator("body")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    click("Artur")
    click("Kunden")
    click("+ Neuer Kunde")
    page.get_by_label("Vorname").fill("Demo")
    page.get_by_label("Nachname").fill(name)
    click("Speichern")
    click("Erstgespräch starten")
    click("Pausieren")
    page.get_by_role("navigation", name="Kundenakte").get_by_text("Beratungshistorie").click()
    expect(page.locator("body")).to_contain_text("Entwurf")
    print("Akte, Erstgespräch und Historie OK")
    click("Versicherungsverträge")
    click("Demobeispiel laden")
    page.get_by_role("button", name="Entwurf fortsetzen").wait_for()
    click("Finanzanalyse")
    click("Beispiel laden")
    for key, value in [("Sparbeitrag 1", "100"), ("Sparbeitrag 2", "125"),
                       ("Laufzeit 1", "30"), ("Laufzeit 2", "30"), ("Zahlweise 1", "1"),
                       ("Zahlweise 2", "1")]:
        expect(field(key)).to_have_value(value)
    warning = page.locator(".av-alert")
    expect(warning).to_contain_text("9.000 € zusätzliche Beiträge. Differenz im Kundenaufwand 9.000 €")
    print(warning.inner_text()[:280])
    fit(390)
    click("Vergleich vereinheitlichen")
    click("Änderungen übernehmen")
    expect(field("Sparbeitrag 2")).to_have_value("100")
    expect(warning).to_have_count(0)
    expect(page.get_by_role("button", name="Kundenansicht")).to_be_enabled()
    fit(1366)
    step(0)
    field("Produktname 1").fill(name)
    page.get_by_role("button", name="Als eigene Vorlage speichern").first.click()
    option = field("Vorlage verwenden 1").locator("option").filter(has_text=name)
    expect(option).to_have_count(1)
    click("Speichern")
    expect(page.get_by_role("button", name="Speichern", exact=True)).to_be_disabled()
    click("Kundenansicht")
    expect(page.locator("dialog")).to_contain_text("36.000 €")
    fit(390)
    click("Zurück zur Beratung")
    fit(1366)
    click("← Zur Akte")
    page.reload()
    click("Kunden")
    row.get_by_role("button", name="Akte öffnen").click()
    click("Finanzanalyse")
    page.locator(".av-list").first.click()
    step(1)
    expect(field("Sparbeitrag 2")).to_have_value("100")
    step(0)
    expect(field("Produktname 1")).to_have_value(name)
    field("Produktname 1").fill("Platzhalter")
    expect(option).to_have_count(1)
    field("Vorlage verwenden 1").select_option(value=option.get_attribute("value"))
    expect(field("Produktname 1")).to_have_value(name)
    print("Vorlage und Vergleich erneut geöffnet, Kundenansicht und Breiten OK")
    click("← Zur Akte")
    switch("Administrator")
    row.get_by_role("button", name="Akte öffnen").click()
    click("Bearbeiten")
    advisor = page.locator('form select[name="advisor_id"]')
    advisor.select_option(value=advisor.locator("option").filter(has_text="Marius").get_attribute("value"))
    click("Speichern")
    expect(page.get_by_role("button", name="Bearbeiten", exact=True)).to_be_visible()
    switch("Artur")
    page.locator("tbody tr").first.wait_for()
    expect(row).to_have_count(0)
    switch("Marius")
    row.get_by_role("button", name="Akte öffnen").click()
    click("Finanzanalyse")
    expect(page.get_by_role("button", name="Neuer Vergleich")).to_be_visible()
    expect(page.get_by_role("status")).to_have_count(0)
    expect(page.locator(".av-list")).to_have_count(0)
    with page.expect_response(lambda r: r.url.endswith("/templates") and r.status == 200) as templates:
        click("Neuer Vergleich")
    assert templates.value.json()["items"] == []
    expect(option).to_have_count(0)
    click("← Zur Akte")
    click("Versicherungsverträge")
    expect(page.locator(".insurance")).to_contain_text("Musterbucht")
    expect(page.get_by_role("button", name="Entwurf fortsetzen")).to_have_count(0)
    print("Beraterwechsel, Rollen und private Daten OK")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(locale="de-DE", viewport={"width": 1366, "height": 890})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        try:
            check(page)
            assert not errors, errors
        except Exception:
            print(page.locator("body").inner_text()[:800])
            raise
        finally:
            browser.close()
