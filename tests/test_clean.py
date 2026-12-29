from parallel_aligner.clean import clean_english_text, clean_persian_text
from parallel_aligner.config import CleanConfig
from parallel_aligner.extract import SUP_END, SUP_START


def test_en_footnote_stripping_and_protections():
    raw = (
        f'He sailed across the sea."1 And in another era,{SUP_START}II{SUP_END} '
        "in 1194 B.C. or 1870, Homer wrote (I) and (XXIV) about Troy."
    )
    cleaned = clean_english_text(raw, CleanConfig())
    assert 'sea."' in cleaned
    assert 'sea."1' not in cleaned
    assert "II" not in cleaned
    assert "1194 B.C." in cleaned
    assert "1870" in cleaned
    assert "(I)" in cleaned
    assert "(XXIV)" in cleaned


def test_en_hyphenation_and_math_glitches():
    raw = "The an-\ncient Greeks wrote $Ax^{\\prime\\prime}$ on clay."
    cleaned = clean_english_text(raw, CleanConfig())
    assert "ancient Greeks" in cleaned
    assert 'Ax"' in cleaned


def test_en_verse_collapsing():
    raw = "Sing, O goddess,\nthe anger of Achilles\nson of Peleus."
    cleaned = clean_english_text(raw, CleanConfig(collapse_verse_to_prose=True), block_type="verse")
    assert "\n" not in cleaned
    assert "Sing, O goddess, the anger of Achilles son of Peleus." == cleaned


def test_fa_ocr_commas_quotes_and_unicode():
    raw = "در سواحل ،مدیترانه ((تمدن بزرگ)) شكل گرفت و به پلوپونز (پلوپونسوس) رفت."
    cleaned = clean_persian_text(raw)
    assert "مدیترانه، " not in cleaned  # comma was before مدیترانه
    assert "سواحل، مدیترانه" in cleaned
    assert "«تمدن بزرگ»" in cleaned
    assert "شکل گرفت" in cleaned
    assert "پلوپونز (پلوپونسوس)" in cleaned


def test_fa_corrupted_subheading_and_stray_latin():
    raw = "|| - تاریخ باستان\n\nاین متن a فارسی است."
    cleaned = clean_persian_text(raw)
    assert cleaned.startswith("تاریخ باستان")
    assert " a " not in cleaned
