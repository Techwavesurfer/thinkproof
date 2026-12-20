#!/usr/bin/env python3
"""Offline unit tests for the citation parser and matcher (no network).

Run: python3 scripts/test_parsing.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "verify-before-delivery", "scripts"))
import verify_citations as v  # noqa: E402


class Parsing(unittest.TestCase):
    def test_apa(self):
        r = v.parse_reference("LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep learning. Nature, 521(7553), 436-444. https://doi.org/10.1038/nature14539")
        self.assertEqual(r["title"], "Deep learning")
        self.assertEqual(r["first_author"], "LeCun")
        self.assertEqual(r["year"], 2015)
        self.assertEqual(r["doi"], "10.1038/nature14539")

    def test_ieee_quoted(self):
        r = v.parse_reference('K. He, X. Zhang, S. Ren, and J. Sun, "Deep residual learning for image recognition," in Proc. IEEE CVPR, 2016.')
        self.assertEqual(r["title"], "Deep residual learning for image recognition")
        self.assertEqual(r["first_author"], "He")

    def test_arxiv_stripped_from_title(self):
        r = v.parse_reference("Brown, T. B. (2020). Language models are few-shot learners. arXiv:2005.14165")
        self.assertEqual(r["title"], "Language models are few-shot learners")
        self.assertEqual(r["arxiv_id"], "2005.14165")

    def test_split_strips_numbering_and_comments(self):
        text = "# heading\n[1] Smith, J. (2020). A title that is long enough. J.\n2. Doe, A. (2019). Another long title here. K.\n"
        refs = v.split_references(text)
        self.assertEqual(len(refs), 2)
        self.assertTrue(refs[0].startswith("Smith"))

    def test_bibtex(self):
        text = "@article{x,\n  author = {Ioannidis, John P. A.},\n  title = {Why Most Published Research Findings Are False},\n  journal = {PLoS Medicine},\n  year = {2005},\n  doi = {10.1371/journal.pmed.0020124},\n}\n"
        refs = v.split_references(text)
        self.assertEqual(len(refs), 1)
        self.assertIn("10.1371/journal.pmed.0020124", refs[0])


class Matching(unittest.TestCase):
    def test_added_subtitle_is_not_a_match(self):
        # A real title plus an invented continuation must not count as the real work.
        r = v.parse_reference("Vaswani, A. (2018). Attention is all you need 2: Scaling sparse transformers to a trillion parameters. arXiv")
        self.assertLess(v.title_similarity(r["title"], r["raw"], "Attention Is All You Need"), v.TITLE_CLOSE)

    def test_dropped_subtitle_is_a_match(self):
        r = v.parse_reference("Tversky, A., & Kahneman, D. (1974). Judgment under uncertainty: Heuristics and biases. Science.")
        sim = v.title_similarity(r["title"], r["raw"], "Judgment under Uncertainty: Heuristics and Biases: Biases in judgments reveal some heuristics of thinking under uncertainty")
        self.assertGreaterEqual(sim, v.TITLE_MATCH)

    def test_year_mismatch_detected(self):
        r = v.parse_reference("LeCun, Y. (2017). Deep learning. Nature.")
        cand = {"title": "Deep learning", "authors": ["LeCun"], "year": 2015, "doi": None}
        status, issues = v.verdict_for(r, cand, v.compare(r, cand))
        self.assertEqual(status, v.MISMATCH)

    def test_license_placeholder_has_no_effect(self):
        os.environ["THINKPROOF_LICENSE_KEY"] = "anything"
        self.assertEqual(v.license_status()["tier"], "free")


if __name__ == "__main__":
    unittest.main()
