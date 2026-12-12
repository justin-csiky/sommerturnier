
from playwright.sync_api import sync_playwright
import pygetwindow as gw
from screeninfo import get_monitors
import time


# -----------------------------
# Einstellungen
# -----------------------------

websites = [
    "https://xmasusp.streamlit.app/Matches?view=display",
    "https://xmasusp.streamlit.app/Level_1_und_2_Turnier?view=display",
    "https://xmasusp.streamlit.app/Level_1_und_2_Turnier?view=display2",
    "https://xmasusp.streamlit.app/Mixed_Doppel_Turnier?view=display"
]

SCROLL_DURATION = 16000  # Dauer eines Scrollvorgangs in ms
PAUSE = 3                # Pause am oberen/unteren Ende in Sekunden
LOAD_WAIT = 5            # Wartezeit nach Laden einer Seite


# -----------------------------
# Zweiten Bildschirm erkennen
# -----------------------------

monitors = get_monitors()

if len(monitors) < 2:
    raise Exception("Es wurde kein zweiter Bildschirm gefunden.")

monitor = monitors[1]

print(
    f"Zweiter Bildschirm: "
    f"{monitor.width}x{monitor.height} "
    f"bei Position ({monitor.x}, {monitor.y})"
)


# -----------------------------
# Streamlit-Iframe finden
# -----------------------------

def get_app_frame(page):
    for frame in page.frames:
        if "/~/" in frame.url:
            return frame

    raise Exception("Streamlit-App-Frame nicht gefunden.")


# -----------------------------
# Fenster auf zweiten Bildschirm verschieben
# -----------------------------

def position_window():
    windows = gw.getWindowsWithTitle("Weihnachtsturnier")

    if not windows:
        raise Exception(
            "Browserfenster 'Weihnachtsturnier' nicht gefunden."
        )

    window = windows[0]

    window.restore()
    window.moveTo(monitor.x, monitor.y)
    window.resizeTo(monitor.width, monitor.height)

    print("Browserfenster auf zweiten Bildschirm verschoben.")


# -----------------------------
# Sanftes Scrollen
# -----------------------------

def smooth_scroll(page, direction="down", duration=15000):

    frame = get_app_frame(page)

    frame.evaluate("""
        ({direction, duration}) => {

            const elements = Array.from(
                document.querySelectorAll("*")
            );

            const scrollables = elements.filter(el => {
                const style = getComputedStyle(el);

                return (
                    (style.overflowY === "auto" ||
                     style.overflowY === "scroll") &&
                    el.scrollHeight > el.clientHeight + 10
                );
            });

            if (scrollables.length === 0) {
                return;
            }

            // Größtes scrollbares Element auswählen
            const element = scrollables.sort(
                (a, b) =>
                    (b.scrollHeight - b.clientHeight) -
                    (a.scrollHeight - a.clientHeight)
            )[0];

            const start = element.scrollTop;

            const end = direction === "down"
                ? element.scrollHeight - element.clientHeight
                : 0;

            const distance = end - start;
            const startTime = performance.now();

            function animate(now) {
                const progress = Math.min(
                    (now - startTime) / duration,
                    1
                );

                // Ease-in-out
                const eased = 0.5 - 0.5 *
                    Math.cos(Math.PI * progress);

                element.scrollTop = start + distance * eased;

                if (progress < 1) {
                    requestAnimationFrame(animate);
                }
            }

            requestAnimationFrame(animate);
        }
    """, {
        "direction": direction,
        "duration": duration
    })


# -----------------------------
# Hauptprogramm
# -----------------------------

with sync_playwright() as p:

    browser = p.chromium.launch(
        channel="msedge",
        headless=False
    )

    context = browser.new_context(no_viewport=True)
    page = context.new_page()

    try:
        # Erste Seite öffnen
        page.goto(websites[0])
        page.wait_for_timeout(LOAD_WAIT * 1000)
        position_window()

        while True:

            for url in websites:
                page.goto(url)
                page.wait_for_load_state("domcontentloaded")
                page.wait_for_timeout(LOAD_WAIT * 1000)
                smooth_scroll(
                    page,
                    direction="down",
                    duration=SCROLL_DURATION
                )
                time.sleep(SCROLL_DURATION / 1000 + PAUSE)
                smooth_scroll(
                    page,
                    direction="up",
                    duration=SCROLL_DURATION
                )

                time.sleep(SCROLL_DURATION / 1000 + PAUSE)

    except KeyboardInterrupt:
        print("Beendet.")

    finally:
        browser.close()
