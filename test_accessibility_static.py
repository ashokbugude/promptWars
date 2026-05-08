from pathlib import Path


def test_index_html_accessibility_markers_present():
    html = Path("static/index.html").read_text(encoding="utf-8")
    required_markers = [
        'href="#main-content"',
        'id="destination-suggestions"',
        'id="destination-place-id"',
        'id="status-region"',
        'id="error-region"',
        'aria-live="polite"',
        'role="alert"',
        'aria-labelledby="result-destination"',
    ]
    for marker in required_markers:
        assert marker in html
