import unittest
from app import app
from src.utils.helpers import format_currency


class TestFlaskAPI(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_format_currency_inr(self):
        self.assertEqual(format_currency(1250000), "₹12,50,000")
        self.assertEqual(format_currency(85000), "₹85,000")

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Job Market Intelligence AI", response.data)

    def test_api_stats(self):
        response = self.client.get("/api/stats")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["model_name"], "Random Forest Regressor")
        self.assertEqual(data["currency"], "INR")
        self.assertEqual(data["top_skill"], "ai/ml")
        self.assertGreater(data["total_postings"], 0)
        self.assertIn("roles", data)
        self.assertIn("top_skills", data)
        for city in ["Noida, India", "Mumbai, India", "Pune, India", "Gurugram, India"]:
            self.assertIn(city, data["locations"])

    def test_predict_salary_success(self):
        payload = {
            "job_title": "Data Scientist",
            "location": "Mumbai, India",
            "experience_level": "Senior Level",
            "skills": ["python", "sql", "scikit-learn", "pandas"],
        }
        response = self.client.post("/predict", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["currency"], "INR")
        self.assertTrue(data["formatted_salary"].startswith("₹"))
        self.assertGreater(data["predicted_salary"], 300000)
        self.assertEqual(len(data["experience_breakdown"]), 4)

    def test_predict_salary_missing_fields(self):
        response = self.client.post("/predict", json={"job_title": "Data Scientist"})
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("error", data)

    def test_analyze_resume_success(self):
        payload = {
            "target_role": "Data Scientist",
            "text": "Experienced in Python, SQL, scikit-learn, pandas, and Tableau.",
        }
        response = self.client.post("/api/analyze-resume", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "success")
        self.assertIn("python", data["detected_skills"])
        self.assertIn("sql", data["detected_skills"])
        self.assertGreaterEqual(data["alignment_score"], 0.0)


if __name__ == "__main__":
    unittest.main()
