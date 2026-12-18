import unittest
import pandas as pd
from src.nlp.skill_extractor import SkillExtractor

class TestSkillExtractor(unittest.TestCase):
    def setUp(self):
        self.extractor = SkillExtractor()

    def test_extract_skills(self):
        text = "We are seeking a Data Scientist proficient in Python, SQL, and PyTorch for building machine learning models."
        skills = self.extractor.extract_skills(text)
        self.assertIn("python", skills)
        self.assertIn("sql", skills)
        self.assertIn("pytorch", skills)
        self.assertIn("machine learning", skills)

    def test_alias_normalization(self):
        text = "Experience with sklearn, postgres, k8s, and AI ML required."
        skills = self.extractor.extract_skills(text)
        self.assertIn("scikit-learn", skills)
        self.assertIn("postgresql", skills)
        self.assertIn("kubernetes", skills)
        self.assertIn("ai/ml", skills)

if __name__ == "__main__":
    unittest.main()
