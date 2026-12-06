import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/read-marine-papers/scripts"
spec = importlib.util.spec_from_file_location("marine_language", SCRIPTS / "language.py")
language = importlib.util.module_from_spec(spec)
with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
    spec.loader.exec_module(language)


class LanguageTests(unittest.TestCase):
    def test_languages_and_insufficient_signal(self):
        samples = {
            "en": "The data were obtained from sensors and these results are consistent with their observations.",
            "es": "Los datos del océano se usan para observar las diferencias entre sus regiones y las que fueron muestreadas.",
            "fr": "Les données des capteurs sont utilisées dans cette étude pour comparer leurs mesures avec une référence.",
            "pt": "Os dados das estações foram comparados para que uma análise entre os locais também seja possível.",
            "ru": "Это данные для анализа. Также важно, что можно измерить между станциями после шторма.",
            "hi": "यह अध्ययन समुद्र के तापमान और उसकी लहरों के बारे में है। इसमें तट की तुलना भी है।",
            "vi": "Các quan sát của nghiên cứu này được thu thập trong vùng biển và so sánh với những dữ liệu khác.",
            "zh": "本研究分析了海洋温度和环流的变化并使用来自浮标和卫星的观测数据进行验证",
            None: "DOI: 123. ORCID. SST SSH.",
        }
        for expected, sample in samples.items():
            with self.subTest(sample=sample):
                self.assertEqual(language.classify(sample), expected)

    def test_pdf_sampling_limits_and_mixed_result(self):
        pages = [
            (1, "Cover\nAbstract. " + "The data were measured from ships and with sensors. " * 90),
            (2, "Los datos fueron medidos entre sus costas para que este mapa los represente. " * 90),
        ]
        with patch.object(language, "pdf_info", return_value={"page_count": 63}), patch.object(
            language, "read_pages", return_value=pages
        ) as read:
            result = language.detect(object(), Path("article.pdf"))
        self.assertEqual(read.call_args.args[2], [(1, 2)])
        self.assertEqual(result["status"], "mixed_sample")
        self.assertEqual(result["candidates"], ["en", "es"])
        self.assertEqual(result["sampled_characters_by_pdf_page"], {"1": 1800, "2": 1800})
        self.assertNotIn("text", result)
