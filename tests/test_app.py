import pathlib

from streamlit.testing.v1 import AppTest

APP = str(pathlib.Path(__file__).resolve().parent.parent / "app.py")


def test_app_runs_and_recommends():
    at = AppTest.from_file(APP, default_timeout=90).run()
    assert not at.exception
    at.sidebar.multiselect[0].set_value(["web"]).run()
    assert not at.exception
