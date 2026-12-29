import numpy as np

from parallel_aligner.align import dp_align_sentences
from parallel_aligner.config import AlignConfig


def _unit(vec):
    v = np.array(vec, dtype=np.float32)
    return v / np.linalg.norm(v)


def test_dp_align_1_1_and_1_2_and_2_1_and_1_0():
    # Construct synthetic 4D embeddings where:
    # EN[0] <-> FA[0] (1:1)
    # EN[1] <-> FA[1] + FA[2] (1:2)
    # EN[2] + EN[3] <-> FA[3] (2:1)
    # EN[4] is deleted (1:0)
    e0 = _unit([1, 0, 0, 0])
    e1 = _unit([0, 1, 0, 0])
    e2 = _unit([0, 0, 1, 0])
    e3 = _unit([0, 0, 0, 1])

    src_texts = [
        "First English sentence.",
        "Second English sentence is longer and splits.",
        "Third part A.",
        "Third part B.",
        "Orphan English sentence.",
    ]
    tgt_texts = [
        "جمله اول فارسی.",
        "بخش اول جمله دوم.",
        "بخش دوم جمله دوم.",
        "جمله سوم کامل فارسی.",
    ]

    src_embs = np.stack([e0, e1, e2, e2, e3])
    tgt_embs = np.stack([e0, e1, e1, e2])

    cfg = AlignConfig(deletion_penalty=-0.05, length_penalty_weight=0.01)
    pairs = dp_align_sentences(src_texts, tgt_texts, src_embs, tgt_embs, chapter_id="01_chapter", cfg=cfg)

    beads = [p.bead_type for p in pairs]
    assert beads == ["1-1", "1-2", "2-1", "1-0"]
    assert pairs[0].src_text == "First English sentence."
    assert pairs[3].tgt_text == ""
