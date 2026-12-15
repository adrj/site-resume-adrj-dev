from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SITE_DIR = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = SITE_DIR.parent
PACKAGE_SCRIPT = SITE_DIR / "scripts" / "package-pages.sh"
WORKFLOW = SITE_DIR / ".github" / "workflows" / "pages.yml"
CUSTOM_DOMAIN = "adrj-dev.astrobit.me"


class GitHubPagesBuildTest(unittest.TestCase):
    def setUp(self):
        workspace_tmp = WORKSPACE_ROOT / "tmp"
        workspace_tmp.mkdir(parents=True, exist_ok=True)
        self.temp_root = Path(tempfile.mkdtemp(dir=workspace_tmp))
        self.project = self.temp_root / "fixture"
        self.project.mkdir()
        (self.project / "scripts").mkdir()
        if PACKAGE_SCRIPT.is_file():
            shutil.copy2(PACKAGE_SCRIPT, self.project / "scripts" / PACKAGE_SCRIPT.name)
        (self.project / "index.html").write_text("<h1>Portfolio</h1>\n", encoding="utf-8")
        (self.project / "favicon.svg").write_text("<svg />\n", encoding="utf-8")
        (self.project / "CNAME").write_text(f"{CUSTOM_DOMAIN}\n", encoding="utf-8")
        for directory, filename, content in (
            ("assets/profile", "portrait.jpg", "public image"),
            ("css", "styles.css", "body {}"),
            ("js", "app.js", "void 0;"),
            ("js", "theme.js", "applyTheme();"),
            ("tests", "test_private.py", "private test"),
            ("docs", "notes.md", "private notes"),
        ):
            path = self.project / directory / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        (self.project / ".env").write_text("SECRET=not-for-publication\n", encoding="utf-8")
        self.output = self.temp_root / "pages-artifact"

    def tearDown(self):
        shutil.rmtree(self.temp_root)

    def test_package_contains_only_public_allowlist(self):
        result = subprocess.run(
            ["bash", str(self.project / "scripts" / PACKAGE_SCRIPT.name), str(self.output)],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        files = {
            path.relative_to(self.output).as_posix()
            for path in self.output.rglob("*")
            if path.is_file()
        }
        self.assertEqual(
            files,
            {
                "index.html",
                "favicon.svg",
                "CNAME",
                "assets/profile/portrait.jpg",
                "css/styles.css",
                "js/app.js",
                "js/theme.js",
            },
        )
        self.assertEqual((self.output / "CNAME").read_text().strip(), CUSTOM_DOMAIN)

    def test_package_rejects_invalid_cname(self):
        (self.project / "CNAME").write_text("unexpected.example\n", encoding="utf-8")
        result = subprocess.run(
            ["bash", str(self.project / "scripts" / PACKAGE_SCRIPT.name), str(self.output)],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("CNAME", result.stderr)
        self.assertFalse(self.output.exists())

    def test_workflow_validates_requests_and_only_deploys_main(self):
        self.assertTrue(WORKFLOW.is_file(), "GitHub Pages workflow is missing")
        workflow = WORKFLOW.read_text(encoding="utf-8")
        for required in (
            "pull_request:",
            "workflow_dispatch:",
            "branches: [main]",
            "python -m unittest discover -s tests",
            "node --check js/profile-transition.js",
            "node --check js/theme.js",
            "node --test tests/test_theme.js",
            "pages: write",
            "id-token: write",
            "actions/configure-pages@v5",
            "actions/upload-pages-artifact@v4",
            "actions/deploy-pages@v4",
            "github.ref == 'refs/heads/main'",
            "scripts/package-pages.sh _site",
        ):
            with self.subTest(required=required):
                self.assertIn(required, workflow)


if __name__ == "__main__":
    unittest.main()
