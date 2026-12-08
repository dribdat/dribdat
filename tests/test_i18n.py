# -*- coding: utf-8 -*-
"""Translation of the user interface."""

import os

from babel.messages.mofile import read_mo
from babel.messages.pofile import read_po
from flask_babel import refresh

KO_DIR = os.path.join(
    os.path.dirname(__file__), "..",
    "dribdat", "translations", "ko", "LC_MESSAGES",
)


def get_home(testapp, language=None):
    """Fetch the home page with an optional Accept-Language header."""
    refresh()  # the test context is shared between requests
    headers = {"Accept-Language": language} if language else {}
    return testapp.get("/", headers=headers)


class TestTranslations:
    """Locale selection and the Korean catalog."""

    def test_english_is_default(self, db, testapp):
        """Without a preference the navigation stays in English."""
        res = get_home(testapp)
        assert '<html class="no-js" lang="en">' in res
        assert "People" in res
        assert "참가자" not in res
        assert "Accept-Language" in res.headers.get("Vary", "")

    def test_browser_korean(self, db, testapp):
        """A Korean browser gets the Korean navigation."""
        res = get_home(testapp, "ko-KR,ko;q=0.9,en;q=0.8")
        assert '<html class="no-js" lang="ko">' in res
        assert "참가자" in res
        assert "로그인" in res
        assert "People" not in res

    def test_unsupported_language_falls_back(self, db, testapp):
        """A language without a catalog falls back to English."""
        res = get_home(testapp, "de-CH,de;q=0.9")
        assert '<html class="no-js" lang="en">' in res
        assert "People" in res

    def test_setting_overrides_browser(self, app, db, testapp):
        """DRIBDAT_LOCALE wins over the browser preference."""
        app.config["DRIBDAT_LOCALE"] = "ko"
        res = get_home(testapp, "en-US,en;q=0.9")
        assert '<html class="no-js" lang="ko">' in res
        assert "참가자" in res

    def test_compiled_catalog_matches_source(self):
        """The committed .mo file is compiled from the current .po file."""
        with open(os.path.join(KO_DIR, "messages.po"), "rb") as f:
            po = {m.id: m.string for m in read_po(f) if m.id}
        with open(os.path.join(KO_DIR, "messages.mo"), "rb") as f:
            mo = {m.id: m.string for m in read_mo(f) if m.id}
        assert po == mo
        assert all(po.values()), "untranslated strings in ko catalog"
