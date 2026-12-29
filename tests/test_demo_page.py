"""The demo page repeats the battery test in JavaScript. These gates stop the two, or the built page, drifting apart."""

import json
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from sunledger.meter_test import assess

ROOT = Path(__file__).parents[1]
PAGE = (ROOT / "src/sunledger/web/index.template.html").read_text(encoding="utf-8")
HOMES = json.loads((ROOT / "src/sunledger/web/real_homes.json").read_text(encoding="utf-8"))
NODE = shutil.which("node")


def script(start: str, end: str) -> str:
    return PAGE[PAGE.index(start) : PAGE.index(end)]


def run_js(code: str) -> object:
    return json.loads(subprocess.run([NODE, "-"], input=code, capture_output=True, text=True, encoding="utf-8", check=True).stdout)


@pytest.mark.skipif(not NODE, reason="needs Node.js to run the page's code")
def test_page_and_python_give_the_same_result() -> None:
    rng = random.Random(1)
    cases = [
        {"home": h, "holds": holds, "quoted": 13.5, "reserve": rng.choice([0, 10]), "full": rng.random() < 0.7}
        for h in range(len(HOMES))
        for holds in (6, 9.5, 11.5, 12.5, 13.5)
    ]
    out = run_js(
        script("const METER =", "/** Half-hour meter readings")
        + f"const homes = {json.dumps(HOMES)}, cases = {json.dumps(cases)};"
        + """console.log(JSON.stringify(cases.map(c => { const text = pretendFile(homes[c.home], c.holds).text;
             const r = assessTest(text, c.quoted, c.reserve, c.full); return {text, ...r}; })))"""
    )
    for case, js in zip(cases, out, strict=True):
        py = assess(js["text"].splitlines(), case["quoted"], case["reserve"], case["full"])
        assert (js["verdict"], js["repeats"], sorted(js["notes"])) == (py.verdict, py.repeats, sorted(py.notes)), case
        assert js["ratio"] == pytest.approx(py.ratio), case
        assert js["margin"] == pytest.approx(py.night.margin_kwh), case
    assert {js["verdict"] for js in out} == {"meets", "close", "short", "unclear"}


@pytest.mark.skipif(not NODE, reason="needs Node.js to run the page's code")
@pytest.mark.parametrize(
    ("size", "power", "send", "use", "icon"),
    [
        (13.5, 5, 5, 0.5, "check"),
        (16.5, 9, 5, 0.5, "check"),  # exactly three hours
        (22, 9, 5, 0.5, "info"),  # exactly four hours
        (22.1, 9, 5, 0.5, "warn"),
        (13.5, 3, 5, 0.5, "warn"),  # the battery itself is the limit
        (13.5, 5, 0, 0, "warn"),
    ],
)
def test_fit_check(size: float, power: float, send: float, use: float, icon: str) -> None:
    case = json.dumps({"size": size, "power": power, "send": send, "use": use})
    assert run_js(script("function fitCheck", "const TEST_STEPS") + f"console.log(JSON.stringify(fitCheck({case})))")[0] == icon


def test_built_demo_is_up_to_date() -> None:
    before, after = PAGE.split("/*__SUNLEDGER_DATA__*/null")
    demo = (ROOT / "demo/index.html").read_text(encoding="utf-8")
    assert demo.startswith(before) and demo.endswith(after), "run: uv run sunledger export-demo"


def test_consent_wording_matches_the_signed_form() -> None:
    def plain(text: str) -> str:
        return re.sub(r"\W+", " ", text)

    form = plain((ROOT / "docs/FIELD_TEST.md").read_text(encoding="utf-8"))
    wording = re.findall(r'"((?:[^"\\]|\\.)*)"', script("const CONSENT =", "function showConsent"))
    assert len(wording) == 6
    for text in wording:
        assert plain(text).strip() in form, text


def test_page_cannot_send_data_out() -> None:
    policy = PAGE[PAGE.index("Content-Security-Policy") : PAGE.index("<title>")]
    assert "default-src 'none'" in policy and "form-action 'none'" in policy
    assert "connect-src" not in policy, "the page promises that nothing is uploaded"
