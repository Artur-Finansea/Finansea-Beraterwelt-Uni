"""Optionaler Browserlauf im lokalen Demo-Projekt. Legt eine neue fiktive Akte an."""
import os
from pathlib import Path
from tempfile import mkdtemp
from playwright.sync_api import sync_playwright, expect
from pypdf import PdfReader


def check(page, folder):
    page.set_default_timeout(7000)
    page.on("dialog", lambda d: d.accept())
    port = int(os.environ.get("DEMO_PORT", "8081"))
    page.goto(f"http://127.0.0.1:{port}/")
    page.get_by_text("Schnelllogin – Demo-Modus").wait_for()

    def click(name):
        page.get_by_role("button", name=name, exact=True).click()

    def download(label, file):
        with page.expect_download() as downloaded:
            page.get_by_role("link", name=label).click()
        target = folder / file
        downloaded.value.save_as(target)
        content = "".join(p.extract_text() for p in PdfReader(target).pages)
        assert "Musterbucht" in content and "Nur intern" not in content
        return content

    click("Artur")
    click("Kunden")
    click("+ Neuer Kunde")
    page.get_by_label("Vorname").fill("Lina")
    page.get_by_label("Nachname").fill("Beispielsee")
    click("Speichern")
    click("Versicherungsverträge")
    click("Demobeispiel laden")
    page.get_by_role("button",name="Entwurf fortsetzen").wait_for()
    click("Kundenansicht")
    dialog = page.get_by_role("dialog",name="Kundenpräsentation")
    expect(dialog).to_contain_text("48,00 € Ersparnis")
    expect(dialog).to_contain_text("Verschlechterung")
    dialog.get_by_label("Vertragsdetails filtern").select_option(label="Hausrat")
    expect(dialog.locator("article")).to_have_count(1)
    dialog.get_by_label("Vertragsdetails filtern").select_option(index=0)
    dialog.get_by_label("Fünf Jahre bei konstanten Beiträgen").check()
    expect(dialog).to_contain_text("240,00 € Ersparnis")
    dialog.get_by_text("Was könnte aus der Ersparnis entstehen?").click()
    expect(dialog).to_contain_text("960,00")
    click("Vollbild")
    page.wait_for_selector(".ins-stage:fullscreen")
    page.screenshot(path=folder/"show.png")
    click("Vollbild")
    page.set_viewport_size({"width":390,"height":844})
    expect(dialog).to_be_visible()
    page.screenshot(path=folder/"mobile.png")
    click("Schließen")
    page.set_viewport_size({"width":1280,"height":880})
    click("Entwurf fortsetzen")
    page.get_by_label("Kundenentscheidung").first.select_option(label="Angenommen")
    page.get_by_label("Beitrag je Zahlung").first.fill("84")
    expect(page.locator(".insurance .ins-totals")).to_contain_text("36,00 € Ersparnis")
    page.get_by_label("Beitrag je Zahlung").first.fill("72")
    expect(page.locator(".insurance .ins-totals")).to_contain_text("48,00 € Ersparnis")
    click("Entwurf speichern")
    page.get_by_text("Version 2", exact=True).wait_for(state="attached")
    click("Entwurf fortsetzen")
    click("Konzept abschließen")
    page.get_by_text("Version 3", exact=True).wait_for(state="attached")
    assert "Angenommen" in download("Vergleich als PDF","comparison.pdf")
    page.locator(".insurance select").first.select_option(index=0)
    page.get_by_role("button",name="Vertrag bearbeiten").first.click()
    page.get_by_label("Private Notizen").fill("Nur intern")
    page.get_by_label("Beitrag je Zahlung").fill("15,50")
    click("Vertrag speichern")
    click("+ Vertrag")
    page.get_by_label("Versicherungssparte").select_option(label="Kfz")
    page.get_by_label("Versicherer",exact=True).fill("Fantasie Mobil")
    page.get_by_label("Beitrag je Zahlung").fill("55,35")
    click("Vertrag speichern")
    assert "Fantasie Mobil" in download("Bestand als PDF","stock.pdf")
    click("Kundenansicht")
    expect(dialog).not_to_contain_text("Nur intern")
    click("Schließen")
    page.get_by_role("navigation",name="Kundenakte").get_by_text("Beratungshistorie").click()
    click("+ Neue Beratung")
    page.locator('[name="kind"]').select_option(label="Ergebnisgespräch")
    page.locator('[name="subject"]').fill("Fiktiver Tarifvergleich")
    click("Gespräch anlegen")
    page.get_by_text("Versicherungsspiegel öffnen").click()
    page.locator("dialog .insurance select").first.select_option(index=1)
    expect(page.locator("dialog .insurance")).to_contain_text("48,00 € Ersparnis")
    expect(page.get_by_role("button",name="Entwurf fortsetzen")).to_have_count(0)
    print("Demo, Vollbild, PDF, Bestand, Historie und Ergebnisgespräch erfolgreich")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2] / "instance"
    root.mkdir(exist_ok=True)
    output = Path(mkdtemp(prefix="insurance-", dir=root))
    print(output, flush=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(locale="de-DE", viewport={"width":1280,"height":880})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        try:
            check(page, output)
            assert not errors, errors
        except Exception:
            page.screenshot(path=output/"error.png")
            print(errors)
            raise
        finally:
            browser.close()
