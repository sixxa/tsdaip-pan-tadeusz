from tsdaip.language import PL, EN, get_language


def test_polish_letters_include_diacritics():
    for ch in "aąbcćdeęfghijklłmnńoóprsśtuwyzźż":
        assert PL.is_letter(ch)
        assert PL.is_letter(ch.upper())


def test_polish_excludes_non_letters():
    for ch in "1234567890,.!?-_ ":
        assert not PL.is_letter(ch)


def test_english_profile():
    assert EN.is_letter("Z")
    assert not EN.is_letter("ż")


def test_get_language_known_and_unknown():
    assert get_language("PL") is PL
    try:
        get_language("xx")
    except ValueError as exc:
        assert "xx" in str(exc)
    else:
        raise AssertionError("expected ValueError")
