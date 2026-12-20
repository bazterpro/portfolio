import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest


class CommitPolicy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.org")
        self.base = self.commit({"README.md": "Hello", "x.test.ts": "expect(x).toBe(1)"})

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo).decode().strip()

    def commit(self, files):
        for name, data in files.items():
            path = self.repo / name
            path.parent.mkdir(exist_ok=True, parents=True)
            if data is None:
                path.unlink()
            else:
                path.write_text(data, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "change")
        return self.git("rev-parse", "HEAD")

    def run_policy(self, expected, base=None):
        file = Path(__file__).resolve().parents[2] / ".github/workflows/tests-with-changes.yml"
        code = textwrap.dedent(file.read_text(encoding="utf-8").split("run: |\n", 1)[1])
        result = subprocess.run([sys.executable, "-c", code], cwd=self.repo,
                                env=dict(os.environ, GH_READ="", BASE=base or self.base, TIP=self.git("rev-parse", "HEAD")),
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, int(not expected), result.stderr + result.stdout)
        if not expected:
            self.assertIn("needs a new or updated test", result.stdout)

    def test_separate_commits(self):
        self.commit({"app.ts": "export const x = 1"})
        self.commit({"x.test.ts": "expect(x).toBe(2)"})
        self.run_policy(False)

    def test_modified_existing_test(self):
        self.commit({"x.ts": "export const x = 2", "x.test.ts": "expect(x).toBe(2)"})
        self.run_policy(True)

    def test_private_runners(self):
        folder = Path(__file__).resolve().parents[1] / "workflows"
        for workflow in ['bazter-code-security.yml']:
            config = (folder / workflow).read_text(encoding="utf-8")
            self.assertIn("self-hosted", config)
            for line in config.splitlines():
                if line.strip().startswith(("runs-on:", "runner:")):
                    self.assertTrue("self-hosted" in line or "matrix.runner" in line, line)

    def test_docs(self):
        self.commit({"docs/guide.md": "doc"})
        self.run_policy(True)

    def test_deleted_renamed_or_comment(self):
        for change in ({"x.test.ts": None}, {"x.test.ts": None, "y.test.ts": "expect(x).toBe(1)"},
                       {"x.test.ts": "expect(x).toBe(1)\n// fix"}):
            self.git("reset", "--hard", self.base)
            self.commit({"app.ts": "code", **change})
            self.run_policy(False)

    def test_polyglot(self):
        for source, test in (("app.kt", "AppTest.kt"), ("x.swift", "XTests.swift"),
                             ("x.py", "test_x.py"), ("x.go", "x_test.go"), ("app.ts", "x.test.ts"),
                             ("x.js", "e2e/flow.js"), ("app.rs", "tests/app.rs")):
            self.commit({source: "changed", test: "assert(value)"})
        self.run_policy(True)

    def test_clean_merge(self):
        self.git("checkout", "-qb", "feature")
        self.commit({"app.py": "value", "test_app.py": "assert value"})
        self.git("checkout", "-qb", "target", self.base)
        self.commit({"guide.md": "docs"})
        self.git("merge", "-q", "--no-edit", "feature")
        self.run_policy(True)


if __name__ == "__main__":
    unittest.main()
