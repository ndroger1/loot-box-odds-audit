"""Korean chart titles must render, not show as empty boxes."""

import io
import warnings

import pytest

from analysis import figures


def test_korean_text_renders_without_missing_glyphs():
    if not figures.CJK_FOUND:
        pytest.skip("no CJK font installed on this machine")
    fig, ax = figures.plt.subplots()
    ax.set_yticks([0], ["배틀그라운드 (ios)"])
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # 'Glyph ... missing from font(s)' is a UserWarning
        fig.savefig(io.BytesIO(), format="png")
    figures.plt.close(fig)


def test_font_family_keeps_latin_font_first():
    assert figures.plt.rcParams["font.family"][0] == "DejaVu Sans"
