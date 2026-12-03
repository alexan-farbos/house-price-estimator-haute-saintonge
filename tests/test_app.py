from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from predict import MODEL_FILE

APP = Path(__file__).resolve().parents[1] / "app.py"
pytestmark = pytest.mark.skipif(not MODEL_FILE.exists(), reason="run python src/train.py first")


def test_app_shows_an_estimate():
    app = AppTest.from_file(str(APP), default_timeout=60).run()
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[0].value.endswith("€")
