import unittest


class ScaffoldTest(unittest.TestCase):
    def test_package_imports(self):
        import composer
        self.assertTrue(composer.__version__)


if __name__ == "__main__":
    unittest.main()
