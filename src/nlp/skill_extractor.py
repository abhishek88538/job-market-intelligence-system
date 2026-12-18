import re
from typing import List, Dict, Set
from collections import Counter
import pandas as pd
from .taxonomy import SKILL_TAXONOMY, SKILL_ALIASES

class SkillExtractor:
    """
    NLP Skill Extractor module.
    Extracts tech and soft skills from unstructured job description texts using regex phrase matching,
    n-gram matching, and canonical taxonomy normalization.
    """

    def __init__(self, taxonomy: Dict[str, List[str]] = None, aliases: Dict[str, str] = None):
        self.taxonomy = taxonomy or SKILL_TAXONOMY
        self.aliases = aliases or SKILL_ALIASES
        
        # Inverted index: skill_lower -> category
        self.skill_to_category = {}
        for category, skills in self.taxonomy.items():
            for skill in skills:
                self.skill_to_category[skill.lower()] = category

        # Build regex patterns for boundary-aware matching
        self._compiled_patterns = {}
        for skill in self.skill_to_category.keys():
            # Escape regex special chars like c++, c#, a/b testing
            escaped_skill = re.escape(skill)
            # Use boundary regex: match whole word/phrase
            pattern = re.compile(rf'(?:\b|\s){escaped_skill}(?:\b|\s)', re.IGNORECASE)
            self._compiled_patterns[skill] = pattern

    def normalize_skill(self, skill: str) -> str:
        """Map aliases to canonical skill names (e.g. sklearn -> scikit-learn)."""
        clean_skill = skill.lower().strip()
        return self.aliases.get(clean_skill, clean_skill)

    def extract_skills(self, text: str) -> List[str]:
        """
        Extract unique canonical skills found in a job description text.
        """
        if not text or not isinstance(text, str):
            return []

        text_clean = text.lower()
        found_skills: Set[str] = set()

        for skill, pattern in self._compiled_patterns.items():
            if pattern.search(text_clean):
                canonical_skill = self.normalize_skill(skill)
                found_skills.add(canonical_skill)

        return sorted(list(found_skills))

    def extract_skills_categorized(self, text: str) -> Dict[str, List[str]]:
        """
        Extract skills grouped by taxonomy category.
        """
        skills = self.extract_skills(text)
        categorized = {cat: [] for cat in self.taxonomy.keys()}

        for skill in skills:
            category = self.skill_to_category.get(skill, "Other")
            if category in categorized:
                categorized[category].append(skill)
            else:
                categorized.setdefault("Other", []).append(skill)

        return categorized

    def get_skill_frequencies(self, df: pd.DataFrame, text_column: str = "job_description") -> pd.DataFrame:
        """
        Analyze a DataFrame of job postings and return a sorted skill frequency DataFrame.
        """
        if text_column not in df.columns:
            raise ValueError(f"Column '{text_column}' not found in DataFrame.")

        all_extracted_skills = []
        for text in df[text_column].dropna():
            all_extracted_skills.extend(self.extract_skills(text))

        counter = Counter(all_extracted_skills)
        freq_df = pd.DataFrame(list(counter.items()), columns=["skill", "frequency"])
        freq_df["category"] = freq_df["skill"].apply(lambda s: self.skill_to_category.get(s, "Other"))
        freq_df["percentage"] = (freq_df["frequency"] / len(df) * 100).round(2)
        freq_df = freq_df.sort_values(by="frequency", ascending=False).reset_index(drop=True)

        return freq_df
