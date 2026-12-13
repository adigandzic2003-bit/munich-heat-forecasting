"""Browser acceptance for the research dashboard, never a live release."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

def check(base, out, replay=False):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for width,height in ((1280,900),(390,844)):
            page=browser.new_page(viewport={"width":width,"height":height})
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.goto(base,wait_until="networkidle")
            expect(page.locator("#rows tr")).to_have_count(12)
            expect(page.locator("#chart polyline")).to_have_count(1)
            page.locator("#variable").select_option("humidity")
            expect(page.locator("#rows tr")).to_have_count(12)
            page.screenshot(path=str(out/f"demo-{width}.png"),full_page=True)
            page.locator("#mode").select_option("replay")
            if replay:
                expect(page.locator("#rows tr")).to_have_count(12)
                expect(page.locator("#issue")).to_contain_text("Historische Ausgabe")
                page.screenshot(path=str(out/f"replay-{width}.png"),full_page=True)
            else:
                expect(page.locator("#issue")).to_contain_text("Nicht verfügbar")
                expect(page.locator("#rows tr")).to_have_count(0)
            assert not errors,errors
            page.close()
        browser.close()
    print("BROWSER_CONTRACT_VERIFIED", "replay" if replay else "demo")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--base",default="http://127.0.0.1:8000")
    p.add_argument("--out",required=True)
    p.add_argument("--replay",action="store_true")
    a=p.parse_args();check(a.base,a.out,a.replay)
