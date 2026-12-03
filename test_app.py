import unittest
from app import app


class TestApp(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)

    def test_hello_por_defecto(self):
        r = self.client.get("/hello")
        self.assertIn(b"Hola, Mundo!", r.data)

    def test_hello_con_nombre(self):
        r = self.client.get("/hello?name=TEST")
        self.assertIn(b"Hola, TEST!", r.data)


if __name__ == "__main__":
    unittest.main()
