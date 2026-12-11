
from playwright.sync_api import sync_playwright
import time

websites = [
    "https://xmasusp.streamlit.app/Matches?view=display",
    "https://xmasusp.streamlit.app/Level_1_und_2_Turnier?view=display"
    
]

DURATION = 30

SCROLL_JS = """
() => {
    const elements = [...document.querySelectorAll('*')];

    const candidates = elements.filter(el => {
        const style = getComputedStyle(el);
        return el.clientHeight > 0 &&
               el.scrollHeight > el.clientHeight + 50 &&
               ['auto', 'scroll'].includes(style.overflowY);
    });

    candidates.sort((a, b) => b.scrollHeight - a.scrollHeight);

    const el = candidates[0] || document.scrollingElement;

    return {
        height: el.scrollHeight,
        visible: el.clientHeight,
        maxScroll: el.scrollHeight - el.clientHeight,
        tag: el.tagName,
        testid: el.getAttribute('data-testid')
    };
}
"""
def get_app_frame(page):
    for frame in page.frames:
        if "/~/" in frame.url:
            return frame

    raise Exception("Streamlit-App-Frame nicht gefunden")


def smooth_scroll(page, direction="down", duration=10000):

    frame = get_app_frame(page)

    frame.evaluate("""
        ({ direction, duration }) => {

            const elements = [...document.querySelectorAll('*')];

            const candidates = elements.filter(el => {
                const style = getComputedStyle(el);

                return el.clientHeight > 0 &&
                       el.scrollHeight > el.clientHeight + 10 &&
                       ['auto', 'scroll'].includes(style.overflowY);
            });

            candidates.sort(
                (a, b) => b.scrollHeight - a.scrollHeight
            );

            const el = candidates[0] || document.scrollingElement;

            const start = el.scrollTop;
            const maxScroll = el.scrollHeight - el.clientHeight;

            const target = direction === "down" ? maxScroll : 0;

            const startTime = performance.now();

            return new Promise(resolve => {

                function animate(now) {

                    const progress = Math.min(
                        (now - startTime) / duration,
                        1
                    );

                    // Ease-in-out
                    const eased = 0.5 - 0.5 * Math.cos(
                        Math.PI * progress
                    );

                    el.scrollTop = start + (target - start) * eased;

                    if (progress < 1) {
                        requestAnimationFrame(animate);
                    } else {
                        resolve();
                    }
                }

                requestAnimationFrame(animate);
            });
        }
    """, {
        "direction": direction,
        "duration": duration
    })
def debug_scroll(page):
    frame = get_app_frame(page)

    return frame.evaluate("""
        () => [...document.querySelectorAll('a, button')].map(el => ({
            tag: el.tagName,
            text: el.innerText,
            title: el.title,
            aria: el.getAttribute('aria-label'),
            href: el.getAttribute('href'),
            testid: el.getAttribute('data-testid')
        }))
    """)
def inspect_page(page):
    print("\n--- PAGE INFO ---")
    print("URL:", page.url)
    print("Titel:", page.title())

    for i, frame in enumerate(page.frames):
        print(f"\n--- FRAME {i} ---")
        print("URL:", frame.url)

        try:
            print(frame.evaluate("""
                () => ({
                    windowHeight: window.innerHeight,
                    windowWidth: window.innerWidth,
                    bodyHeight: document.body.scrollHeight,
                    bodyClient: document.body.clientHeight,
                    documentHeight: document.documentElement.scrollHeight,
                    documentClient: document.documentElement.clientHeight,
                    scrollY: window.scrollY,
                    bodyText: document.body.innerText.slice(0, 200)
                })
            """))
        except Exception as e:
            print("Fehler:", e)

with sync_playwright() as p:
    browser = p.chromium.launch(
        channel="msedge",
        headless=False,
        args=["--start-fullscreen"]
    )

    page = browser.new_page()

    try:
        while True:
            for url in websites:
                page.goto(url)
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(3000)

                print(debug_scroll(page))
                # 15 Sekunden nach unten
                smooth_scroll(page, "down", 15000)

                # 5 Sekunden warten
                time.sleep(5)

                # 15 Sekunden nach oben
                smooth_scroll(page, "up", 15000)
    except KeyboardInterrupt:
        print("Beendet.")

    finally:
        browser.close()