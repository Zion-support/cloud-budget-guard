"""Verify the public-style routes without reaching any live site."""
from pathlib import Path
import unittest
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ziontechgroup.com"
BASE = "/cloud-budget-guard/"
LANGUAGES = {"en": "en", "pt": "pt-BR", "es": "es", "fr": "fr", "de": "de"}
DESTINATIONS = {
    code: ORIGIN + BASE + ("" if code == "en" else f"{code}/")
    for code in LANGUAGES
}
FINOPS_BASE = "/finops-spend-analyzer/"
FINOPS_LOCALES = {"en": "en/", "pt": "", "es": "es/", "fr": "fr/", "de": "de/"}
FINOPS_DESTINATIONS = {
    code: f"{ORIGIN}{FINOPS_BASE}{suffix}#task-example"
    for code, suffix in FINOPS_LOCALES.items()
}

STAFFING_BASE = "/it-staffing-calculator/"
STAFFING_LOCALES = {"en": "", "pt": "index-pt-br.html", "es": "index-es.html", "fr": "index-fr.html", "de": "index-de.html"}
STAFFING_DESTINATIONS = {
    code: ORIGIN + STAFFING_BASE + suffix
    for code, suffix in STAFFING_LOCALES.items()
}


ESTIMATOR_CONTRACTS = {
    "en": [
        "https://ziontechgroup.com/cloud-cost-estimator/#estimator-title",
        "Cloud Cost Estimator: illustrative planning",
        "Compare planned workload costs using fixed example USD rates. The estimate is not recorded spending, anomaly detection or a live alert."
    ],
    "pt": [
        "https://ziontechgroup.com/cloud-cost-estimator/index-pt-br.html#estimator-title",
        "Estimador de custo de nuvem: planejamento ilustrativo",
        "Compare os custos de uma carga de trabalho planejada usando tarifas ilustrativas fixas em USD. A estimativa não representa gastos registrados, detecção de anomalias nem alertas em tempo real."
    ],
    "es": [
        "https://ziontechgroup.com/cloud-cost-estimator/index-es.html#estimator-title",
        "Estimador de costes en la nube: planificación ilustrativa",
        "Compare los costes de una carga de trabajo planificada con tarifas ilustrativas fijas en USD. La estimación no representa gastos registrados, detección de anomalías ni alertas en tiempo real."
    ],
    "fr": [
        "https://ziontechgroup.com/cloud-cost-estimator/index-fr.html#estimator-title",
        "Estimateur de coûts cloud : planification illustrative",
        "Comparez les coûts d’une charge de travail prévue avec des tarifs illustratifs fixes en USD. L’estimation ne représente pas des dépenses enregistrées, une détection d’anomalies ni des alertes en temps réel."
    ],
    "de": [
        "https://ziontechgroup.com/cloud-cost-estimator/index-de.html#estimator-title",
        "Cloud-Kostenschätzer: beispielhafte Planung",
        "Vergleichen Sie die Kosten einer geplanten Arbeitslast anhand fester beispielhafter USD-Tarife. Die Schätzung entspricht keinen erfassten Ausgaben, keiner Anomalieerkennung und keinen Echtzeitwarnungen."
    ]
}


VARIANCE_CONTRACT = {
    "en": [
        "If all five fictional rows cover the same period and scope, the budget totals USD 15,300 and sample spending totals USD 15,962: USD 662 above budget overall. Three services exceed their individual budgets by USD 1,432 combined, partly offset in the total by USD 770 below budget on two others. The net difference does not explain the causes or authorize shifting budgets. Check quantities, rates and included charges separately before proposing a change.",
        "Work through a separate quantity-versus-rate example in Terraform Cost Guard"
    ],
    "pt": [
        "Se as cinco linhas fictícias cobrem o mesmo período e escopo, o orçamento totaliza USD 15.300 e os gastos do exemplo somam USD 15.962: USD 662 acima do orçamento total. Três serviços excedem seus orçamentos individuais em USD 1.432 ao todo, parcialmente compensados no total por USD 770 abaixo do orçamento em outros dois. A diferença líquida não explica as causas nem autoriza transferir verbas. Confira separadamente as quantidades, tarifas e cobranças incluídas antes de propor uma alteração.",
        "Percorrer um exemplo separado de quantidade versus tarifa no Terraform Cost Guard"
    ],
    "es": [
        "Si las cinco filas ficticias cubren el mismo periodo y alcance, el presupuesto suma USD 15.300 y los gastos del ejemplo USD 15.962: USD 662 por encima del presupuesto total. Tres servicios superan en conjunto sus presupuestos individuales en USD 1.432, compensados parcialmente en el total por USD 770 por debajo del presupuesto en otros dos. La diferencia neta no explica las causas ni autoriza transferir partidas presupuestarias. Comprueba por separado las cantidades, las tarifas y los cargos incluidos antes de proponer un cambio.",
        "Revisar un ejemplo independiente de cantidad frente a tarifa en Terraform Cost Guard"
    ],
    "fr": [
        "Si les cinq lignes fictives couvrent la même période et le même périmètre, le budget totalise 15 300 USD et les dépenses de l’exemple 15 962 USD : un dépassement global de 662 USD. Trois services dépassent leurs budgets individuels de 1 432 USD au total, partiellement compensés dans le total par 770 USD de dépenses inférieures au budget sur deux autres services. L’écart net n’explique pas les causes et n’autorise pas de transfert budgétaire. Vérifiez séparément les quantités, les tarifs et les frais inclus avant de proposer une modification.",
        "Parcourir un exemple distinct de quantité et de tarif dans Terraform Cost Guard"
    ],
    "de": [
        "Wenn alle fünf fiktiven Zeilen denselben Zeitraum und Umfang abdecken, beträgt das Gesamtbudget 15.300 USD und die Beispielausgaben 15.962 USD: insgesamt 662 USD über Budget. Drei Dienste überschreiten ihre Einzelbudgets insgesamt um 1.432 USD, teilweise ausgeglichen durch 770 USD unter Budget bei zwei anderen Diensten. Die Nettodifferenz erklärt nicht die Ursachen und erlaubt keine Budgetumschichtung. Prüfen Sie Mengen, Tarife und enthaltene Gebühren getrennt, bevor Sie eine Änderung vorschlagen.",
        "Ein separates Beispiel zu Menge und Tarif in Terraform Cost Guard nachvollziehen"
    ]
}
VARIANCE_TARGETS = {
    "en": "https://ziontechgroup.com/terraform-cost-guard/cost-review.html#cost-example",
    "pt": "https://ziontechgroup.com/terraform-cost-guard/cost-review-pt-br.html#cost-example",
    "es": "https://ziontechgroup.com/terraform-cost-guard/cost-review-es.html#cost-example",
    "fr": "https://ziontechgroup.com/terraform-cost-guard/cost-review-fr.html#cost-example",
    "de": "https://ziontechgroup.com/terraform-cost-guard/cost-review-de.html#cost-example"
}


class BudgetBrowserTests(unittest.TestCase):
    def test_variance_note_and_link_contract(self):
        import re
        for code, lang in LANGUAGES.items():
            with self.subTest(locale=lang):
                path = ROOT / ("index.html" if code == "en" else f"{code}/index.html")
                html = path.read_text()
                note, label = VARIANCE_CONTRACT[code]
                target = VARIANCE_TARGETS[code]
                pattern = r'<a id="variance-guide-link" href="([^"]+)" lang="([^"]+)" hreflang="([^"]+)" aria-describedby="([^"]+)">([^<]+)</a>'
                expected = [(target, lang, lang, "variance-note", label)]
                self.assertEqual(re.findall(pattern, html), expected)
                self.assertIn(f'<p id="variance-note">{note}</p>', html)
                self.assertNotEqual(re.findall(pattern, html.replace(target, VARIANCE_TARGETS["es"] if code != "es" else VARIANCE_TARGETS["en"])), expected)
                self.assertNotEqual(re.findall(pattern, html.replace('aria-describedby="variance-note"', 'aria-describedby="sample-limits"')), expected)
                self.assertEqual(len(re.findall(r'<a\b', html)), 14)
                self.assertIn(target, (ROOT / "README.md").read_text())
                values = [int(value) for value in re.findall(r'data-usd="(\d+)"', html)]
                budgets, spending = values[::2], values[1::2]
                deltas = [spend - budget for budget, spend in zip(budgets, spending)]
                self.assertEqual((sum(budgets), sum(spending), sum(deltas)), (15300, 15962, 662))
                self.assertEqual((sum(max(d, 0) for d in deltas), sum(max(-d, 0) for d in deltas)), (1432, 770))
                self.assertEqual((sum(d > 0 for d in deltas), sum(d < 0 for d in deltas)), (3, 2))

    def test_native_estimator_contract(self):
        import re
        pattern = r'<li><a id="cost-estimator-link" href="([^"]+)" lang="([^"]+)" hreflang="([^"]+)">([^<]+)</a>\. ([^<]+)</li>'
        readme = (ROOT / "README.md").read_text()
        for code, lang in LANGUAGES.items():
            with self.subTest(locale=lang):
                path = ROOT / ("index.html" if code == "en" else f"{code}/index.html")
                html = path.read_text()
                target, label, note = ESTIMATOR_CONTRACTS[code]
                expected = [(target, lang, lang, label, note)]
                self.assertEqual(re.findall(pattern, html), expected)
                self.assertEqual(html.count('id="cost-estimator-link"'), 1)
                self.assertIn(target, readme)
                self.assertNotEqual(re.findall(pattern, html.replace(target, "https://zion-support.github.io/cost-anomaly-detector/")), expected)
                self.assertNotEqual(re.findall(pattern, html.replace(note, "Live cost monitoring and alerts.")), expected)

    def test_native_pages_and_keyboard_navigation(self):
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()

            def offline_route(route):
                url = urlsplit(route.request.url)
                if route.request.method == "GET" and url.netloc == "ziontechgroup.com":
                    if url.path.startswith(BASE):
                        relative = url.path.removeprefix(BASE)
                        target = ROOT / (relative + "index.html" if not relative or relative.endswith("/") else relative)
                        if target.is_file():
                            types = {".css": "text/css", ".js": "text/javascript", ".html": "text/html"}
                            route.fulfill(path=target, content_type=types[target.suffix] + "; charset=utf-8")
                            return
                    for code, lang in LANGUAGES.items():
                        if url.path == f"/zion-app-network/directory-{code}.html":
                            route.fulfill(body=f'<html lang="{lang}"><h1>Directory fixture</h1></html>',
                                          content_type="text/html; charset=utf-8")
                            return
                        if url.path == FINOPS_BASE + FINOPS_LOCALES[code]:
                            route.fulfill(body=f'<html lang="{lang}"><details id="task-example" open>'
                                              '<summary>FinOps example fixture</summary></details></html>',
                                          content_type="text/html; charset=utf-8")
                            return
                        if url.path == urlsplit(ESTIMATOR_CONTRACTS[code][0]).path:
                            canonical = ESTIMATOR_CONTRACTS[code][0].split("#", 1)[0]
                            route.fulfill(body=f'<html lang="{lang}"><head><link rel="canonical" href="{canonical}"></head><h1 id="estimator-title" tabindex="-1">Estimate fixture</h1>'
                                          '<input id="v" value="8"><input id="m" value="32"><input id="h" value="730"><select id="c"><option value="1">On demand</option></select><div id="res" hidden></div></html>',
                                          content_type="text/html; charset=utf-8")
                            return
                        if url.path == urlsplit(VARIANCE_TARGETS[code]).path and not url.query and route.request.post_data is None:
                            route.fulfill(body=f'<html lang="{lang}"><h2 id="cost-example" tabindex="-1">Quantity and rate fixture</h2>'
                                              '<table><tbody><tr><td>4</td><td>25</td><td>100</td></tr><tr><td>5</td><td>25</td><td>125</td></tr></tbody></table></html>',
                                          content_type="text/html; charset=utf-8")
                            return
                        if url.path == STAFFING_BASE + STAFFING_LOCALES[code]:
                            route.fulfill(body=f'<html lang="{lang}"><h1>Staffing example fixture</h1>'
                                              '<h2 id="staffing-example">Fixed example</h2></html>',
                                          content_type="text/html; charset=utf-8")
                            return
                route.abort()

            for width, height in ((390, 640), (1366, 768)):
                with browser.new_context(viewport={"width": width, "height": height}) as context:
                    context.route("**/*", offline_route)
                    page = context.new_page()
                    previous = None
                    for code, lang in LANGUAGES.items():
                        with self.subTest(lang=lang, width=width):
                            url = DESTINATIONS[code]
                            self.assertEqual(page.goto(url).status, 200)
                            expect(page.locator("html")).to_have_attribute("lang", lang)
                            expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", url)
                            expect(page.locator('link[hreflang="x-default"]')).to_have_attribute("href", DESTINATIONS["en"])
                            expect(page.locator("nav a[aria-current=page]")).to_have_attribute("lang", lang)
                            for alternate, tag in LANGUAGES.items():
                                expect(page.locator(f'link[rel="alternate"][hreflang="{tag}"]')).to_have_attribute(
                                    "href", DESTINATIONS[alternate])
                            expect(page.locator("form, input, textarea, select")).to_have_count(0)
                            expect(page.locator("#sample-results tbody tr")).to_have_count(5)
                            expect(page.locator("#sample-results tbody th[scope=row]")).to_have_count(5)
                            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                            limit = page.locator("#sample-limits").inner_text()
                            self.assertNotEqual(previous, limit)
                            previous = limit
                            button = page.locator("#show-sample")
                            expect(button).to_be_visible()
                            self.assertEqual(page.locator("td[data-usd]").evaluate_all("(cells) => cells.map(c => Number(c.dataset.usd))"), [8000, 8940, 1200, 1090, 3500, 3980, 2000, 1340, 600, 612])
                            before = page.locator("tbody").inner_text()
                            page.locator("nav a").last.press("Tab")
                            expect(button).to_be_focused()
                            button.press("Enter")
                            expect(button).to_be_focused()
                            expect(page.locator("#sample-status")).to_have_text(button.get_attribute("data-status"))
                            self.assertEqual(page.locator("tbody").inner_text(), before)
                            self.assertTrue(page.evaluate("localStorage.length === 0 && sessionStorage.length === 0"))
                            page.reload()
                            self.assertEqual(page.locator("tbody").inner_text(), before)
                            expect(page.locator("#sample-status")).to_be_empty()
                            next_code = list(LANGUAGES)[(list(LANGUAGES).index(code) + 1) % len(LANGUAGES)]
                            page.locator(f'nav a[hreflang="{LANGUAGES[next_code]}"]').press("Enter")
                            expect(page).to_have_url(DESTINATIONS[next_code])
                            expect(page.locator("html")).to_have_attribute("lang", LANGUAGES[next_code])
                            page.locator(f'nav a[hreflang="{lang}"]').press("Enter")
                            expect(page).to_have_url(url)
                            related = page.locator('section[aria-labelledby="related"] > ul > li > a')
                            finops = page.locator(".finops-next a")
                            staffing = page.locator("#staffing-example-link")
                            expect(related).to_have_count(4)
                            self.assertEqual(related.evaluate_all("(links) => links.map(a => a.getAttribute('href'))"), [
                                ESTIMATOR_CONTRACTS[code][0],
                                FINOPS_DESTINATIONS[code],
                                STAFFING_DESTINATIONS[code],
                                "https://zion-support.github.io/apps/",
                            ])
                            expect(finops).to_have_attribute("href", FINOPS_DESTINATIONS[code])
                            expect(finops).to_have_attribute("hreflang", lang)
                            expect(page.locator(".finops-next")).to_contain_text("BRL")
                            expect(page.locator(".finops-next")).to_contain_text("USD")
                            estimator = page.locator("#cost-estimator-link")
                            target, label, note = ESTIMATOR_CONTRACTS[code]
                            expect(estimator).to_have_attribute("lang", lang)
                            expect(estimator).to_have_attribute("hreflang", lang)
                            expect(estimator).to_have_text(label)
                            expect(estimator.locator("xpath=parent::li")).to_contain_text(note)
                            page.locator('section[aria-labelledby="verify"] a').press("Tab")
                            expect(estimator).to_be_focused()
                            self.assertEqual(estimator.evaluate("(a) => getComputedStyle(a).outlineStyle"), "solid")
                            estimator.press("Enter")
                            expect(page).to_have_url(target)
                            expect(page.locator("html")).to_have_attribute("lang", lang)
                            expect(page.locator("#estimator-title")).to_be_focused()
                            expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", target.split("#", 1)[0])
                            self.assertEqual(page.locator("input,select").evaluate_all("(els) => els.map(el => el.value)"), ["8", "32", "730", "1"])
                            expect(page.locator("#res")).to_be_hidden()
                            expect(page.locator("form")).to_have_count(0)
                            page.go_back()
                            expect(page).to_have_url(url)
                            self.assertEqual(page.locator("tbody").inner_text(), before)
                            self.assertTrue(page.evaluate("localStorage.length === 0 && sessionStorage.length === 0"))
                            print(f"Native cost estimate link and Back: {lang} at {width}px")
                            related.first.press("Tab")
                            expect(finops).to_be_focused()
                            finops.press("Enter")
                            expect(page).to_have_url(FINOPS_DESTINATIONS[code])
                            expect(page.locator("html")).to_have_attribute("lang", lang)
                            expect(page.locator("#task-example")).to_be_visible()
                            page.go_back()
                            expect(page).to_have_url(url)
                            expect(staffing).to_have_attribute("lang", lang)
                            expect(staffing).to_have_attribute("hreflang", lang)
                            expect(staffing).to_have_attribute("href", STAFFING_DESTINATIONS[code])
                            finops.press("Tab")
                            expect(staffing).to_be_focused()
                            staffing.press("Enter")
                            expect(page).to_have_url(STAFFING_DESTINATIONS[code])
                            expect(page.locator("html")).to_have_attribute("lang", lang)
                            expect(page.locator("#staffing-example")).to_be_visible()
                            page.go_back()
                            expect(page).to_have_url(url)
                            self.assertEqual(page.locator("tbody").inner_text(), before)
                            self.assertTrue(page.evaluate("localStorage.length === 0 && sessionStorage.length === 0"))
                            variance = page.locator("#variance-guide-link")
                            expect(page.locator("#variance-note")).to_have_text(VARIANCE_CONTRACT[code][0])
                            expect(variance).to_have_text(VARIANCE_CONTRACT[code][1])
                            expect(variance).to_have_attribute("href", VARIANCE_TARGETS[code])
                            expect(variance).to_have_attribute("lang", lang)
                            expect(variance).to_have_attribute("hreflang", lang)
                            expect(variance).to_have_attribute("aria-describedby", "variance-note")
                            related.last.press("Tab")
                            expect(variance).to_be_focused()
                            variance.press("Enter")
                            expect(page).to_have_url(VARIANCE_TARGETS[code])
                            expect(page.locator("html")).to_have_attribute("lang", lang)
                            expect(page.locator("#cost-example")).to_be_focused()
                            expect(page.locator("form, input, textarea, select, button")).to_have_count(0)
                            page.go_back()
                            expect(page).to_have_url(url)
                            self.assertEqual(page.locator("tbody").inner_text(), before)
                            self.assertTrue(page.evaluate("localStorage.length === 0 && sessionStorage.length === 0"))
                            print(f"Native variance guide, keyboard and Back: {lang} at {width}px")
                            directory = ORIGIN + f"/zion-app-network/directory-{code}.html"
                            back = page.locator("a.directory-return")
                            expect(back).to_have_attribute("href", directory)
                            back.press("Enter")
                            expect(page).to_have_url(directory)
                            expect(page.locator("html")).to_have_attribute("lang", lang)


if __name__ == "__main__":
    unittest.main(verbosity=2)
