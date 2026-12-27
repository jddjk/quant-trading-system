from qts.gui import search as SB
from qts.gui import tickers as TK


def test_payload_is_one_clean_line_per_ticker():
    p = SB.payload({"NVDA": "NVIDIA Corporation", "A": "Agilent\tTech\nInc. ", "X": None}, {"NVDA": 1, "NOPE": 2})
    assert p["rows"].split("\n") == ["A\tAgilent Tech Inc.", "NVDA\tNVIDIA Corporation", "X\t"]
    assert p["popular"] == "NVDA"
    assert p["v"] == SB.payload({"X": "", "A": "Agilent Tech Inc.", "NVDA": "NVIDIA Corporation"}, ["NVDA"])["v"]
    assert p["v"] != SB.payload({"NVDA": "NVIDIA"}, ["NVDA"])["v"]        # a new list replaces the browser's copy


def test_picked_value_round_trips():
    names = {"BRK-B": "Berkshire Hathaway", "NVDA": "NVIDIA Corporation"}
    assert TK.resolve(SB.picked("BRK-B|1766800000000"), names) == "BRK-B"
    assert TK.resolve(SB.picked("nvidia|1"), names) == "NVDA"
    assert SB.picked("a|b|1") == "a|b" and SB.picked(None) == ""


def test_bar_mounts_and_starts_without_a_choice():
    from streamlit.testing.v1 import AppTest

    def app():
        import streamlit as st
        import streamlit.components.v2 as cv2
        from qts.gui import search as SB
        cv2.component("qts_search", js=SB.JS, css=SB.CSS, isolate_styles=False)(
            key="qsearch", data=SB.payload({"NVDA": "NVIDIA Corporation"}), on_go_change=lambda: None)
        st.write(repr(getattr(st.session_state.get("qsearch"), "go", "missing")))
    at = AppTest.from_function(app).run()
    assert not at.exception
    assert at.markdown[0].value == "None"
