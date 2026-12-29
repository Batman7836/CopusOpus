from parallel_aligner.config import ExtractConfig
from parallel_aligner.extract import (
    ExtractedBlock,
    is_fa_toc_page,
    normalize_persian_text,
    split_english_blocks,
    split_persian_blocks,
)


def test_split_english_blocks_and_strip_notes():
    cfg = ExtractConfig()
    blocks = [
        ExtractedBlock("Cover Page", page_num=1, font_size=18.0),
        ExtractedBlock("Preface", page_num=2, font_size=14.0),
        ExtractedBlock("This is the preface.", page_num=2, font_size=11.0),
        ExtractedBlock("Acknowledgments", page_num=3, font_size=14.0),
        ExtractedBlock("Thanks to everyone.", page_num=3, font_size=11.0),
        ExtractedBlock("BOOK I", page_num=4, font_size=16.0),
        ExtractedBlock("CHAPTER I\nThe Aegean", page_num=5, font_size=14.0),
        ExtractedBlock("Crete was an island.", page_num=5, font_size=11.0),
        ExtractedBlock("I Herodotus, i, 171.", page_num=6, font_size=8.5),
        ExtractedBlock("II Thucydides, i, 4.", page_num=6, font_size=8.5),
        ExtractedBlock("CHRONOLOGICAL TABLE", page_num=7, font_size=14.0),
        ExtractedBlock("3000 B.C. Minoan", page_num=7, font_size=10.0),
        ExtractedBlock("CHAPTER II\nThe Heroic Age", page_num=8, font_size=14.0),
        ExtractedBlock("Mycenae rose to power.", page_num=8, font_size=11.0),
    ]
    chapters = split_english_blocks(blocks, body_size=11.0, cfg=cfg)
    assert [c.chapter_id for c in chapters] == ["00_preface", "01_chapter", "02_chapter"]
    assert "Herodotus" not in chapters[1].text
    assert "Crete was an island." in chapters[1].text
    assert "3000 B.C." not in chapters[1].text
    assert "Mycenae rose to power." in chapters[2].text


def test_fa_toc_detection_and_chapter_splitting():
    toc_text = "\n".join(
        [
            "فهرست مطالب",
            "پیشگفتار 12",
            "فصل اول: اژه 25",
            "فصل دوم: عصر پهلوانی 60",
            "فصل سوم: اسپارت 95",
            "فصل چهارم: آتن 130",
        ]
    )
    assert is_fa_toc_page(toc_text)

    blocks = [
        ExtractedBlock("پیشگفتار", page_num=10),
        ExtractedBlock("این پیشگفتار است.", page_num=10),
        ExtractedBlock("فصل اول: اژه", page_num=25),
        ExtractedBlock("|| - کرت", page_num=25),
        ExtractedBlock("کرت جزیره‌ای در مدیترانه بود.", page_num=25),
        ExtractedBlock("فصل دوم: عصر پهلوانی", page_num=60),
        ExtractedBlock("موکنای به قدرت رسید.", page_num=60),
    ]
    chapters = split_persian_blocks(blocks)
    assert [c.chapter_id for c in chapters] == ["00_preface", "01_chapter", "02_chapter"]
    assert "کرت جزیره‌ای در مدیترانه بود." in chapters[1].text


def test_fa_presentation_forms_are_normalized():
    presentation_form_text = "\ufef3\ufecb\ufea0\ufeae"
    normalized = normalize_persian_text(presentation_form_text)
    assert all(ord(ch) < 0xFB00 or ord(ch) > 0xFEFF for ch in normalized)
