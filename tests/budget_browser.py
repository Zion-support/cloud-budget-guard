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


class BudgetBrowserTests(unittest.TestCase):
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
                            directory = ORIGIN + f"/zion-app-network/directory-{code}.html"
                            back = page.locator("a.directory-return")
                            expect(back).to_have_attribute("href", directory)
                            back.press("Enter")
                            expect(page).to_have_url(directory)
                            expect(page.locator("html")).to_have_attribute("lang", lang)


if __name__ == "__main__":
    unittest.main(verbosity=2)
