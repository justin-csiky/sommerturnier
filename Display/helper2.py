
from playwright.sync_api import sync_playwright
import time

websites = [
    "http://localhost:8501/Matches?view=display",
    "http://localhost:8501/Level_1_und_2_Turnier?view=display"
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
def smooth_scroll(page, direction, duration=10000):
    page.evaluate("""
        ({direction, duration}) => {
            return new Promise(resolve => {
                const el = document.querySelector(
                    'section[data-testid="stMain"]'
                ) || document.scrollingElement;

                const start = el.scrollTop;
                const target = direction === 'down'
                    ? el.scrollHeight - el.clientHeight
                    : 0;

                const distance = target - start;
                const startTime = performance.now();

                function animate(now) {
                    const progress = Math.min(
                        (now - startTime) / duration, 1
                    );

                    const eased = progress < 0.5
                        ? 2 * progress * progress
                        : 1 - Math.pow(-2 * progress + 2, 2) / 2;

                    el.scrollTop = start + distance * eased;

                    if (progress < 1) {
                        requestAnimationFrame(animate);
                    } else {
                        resolve();
                    }
                }

                requestAnimationFrame(animate);
            });
        }
    """, {"direction": direction, "duration": duration})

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
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_timeout(3000)

                page_start = time.time()

                # Einmal nach unten
                smooth_scroll(page, "down", 15000)
                page.wait_for_timeout(8000)

                # Einmal nach oben
                smooth_scroll(page, "up", 15000)

                # Auf insgesamt 30 Sekunden auffüllen
                remaining = 30 - (time.time() - page_start)

                if remaining > 0:
                    time.sleep(remaining)

    except KeyboardInterrupt:
        print("Beendet.")

    finally:
        browser.close()