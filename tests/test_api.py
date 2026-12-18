import unittest
from app import app


class TestFlaskAPI(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Job Market Intelligence AI", response.data)

    def test_api_stats(self):
        response = self.client.get("/api/stats")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["model_name"], "Random Forest Regressor")
        self.assertGreater(data["total_postings"], 0)
        self.assertIn("roles", data)
        self.assertIn("top_skills", data)

    def test_predict_salary_success(self):
        payload = {
            "job_title": "Data Scientist",
            "location": "San Francisco, CA",
            "experience_level": "Senior Level",
            "skills": ["python", "sql", "scikit-learn", "pandas"],
        }
        response = self.client.post("/predict", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "success")
        self.assertGreater(data["predicted_salary"], 50000)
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

