"""scripts/bootstrap.sh, the shim over odw init (HL-28; the bootstrap --json test HL-36 deferred here).

Runs the shim on a scratch workspace whose remotes are local bare repositories (ODAP_GIT_BASE=file://…, no
network): a fresh machine without tools clones it first, then odw init clones the public repositories, the overlay
and the private repositories it can reach; --json prints opendap.workspace-clones/v1. The tools remote is made
from the tools checkout this workspace uses (ODAP_TOOLS_DIR, else public/tools), at its HEAD.

Run: python3 scripts/tests/test_bootstrap.py (standard library only; git and python3 on PATH).
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

WORKSPACE = pathlib.Path(__file__).resolve().parents[2]
SHIM = WORKSPACE / "scripts" / "bootstrap.sh"
TOOLS = pathlib.Path(os.environ.get("ODAP_TOOLS_DIR") or WORKSPACE / "public" / "tools")
STATUSES = {"cloned", "present", "would-clone", "skipped", "failed", "occupied", "missing", "updated",
            "would-update", "current", "dirty", "diverged", "detached", "no-upstream"}

MANIFEST = '''schema = "opendap.workspace-manifest/v1"

[overlay]
path = "private/overlay"
repository = "example-org/overlay"

[[repository]]
path = "public/tools"
repository = "example-org/tools"
visibility = "public"

[[repository]]
path = "public/alpha"
repository = "example-org/alpha"
visibility = "public"
'''
OVERLAY = '''schema = "opendap.workspace-manifest/v1"

[[repository]]
path = "private/overlay"
repository = "example-org/overlay"
visibility = "private"

[[repository]]
path = "private/notes"
repository = "example-org/notes"
visibility = "private"

[[repository]]
path = "private/secret"
repository = "example-org/secret"
visibility = "private"
'''


def env(**extra):
    """No hook's GIT_* variables and no tools override: a clean machine, a fixed identity."""
    out = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "ODAP_"))}
    out.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.org", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.org", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
    out.update(extra)
    return out


def git(*args, cwd=None):
    subprocess.run(["git", *args], cwd=cwd, env=env(), check=True, capture_output=True)


def remote(base, name, files):
    bare = base / "example-org" / f"{name}.git"
    git("init", "-q", "--bare", "-b", "main", str(bare))
    work = base / "work" / name
    git("clone", "-q", str(bare), str(work))
    for rel, text in files.items():
        (work / rel).write_text(text)
    git("add", ".", cwd=work)
    git("commit", "-q", "-m", "first", cwd=work)
    git("push", "-q", "origin", "HEAD:main", cwd=work)


class Bootstrap(unittest.TestCase):
    def setUp(self):
        if not (TOOLS / "workspace" / "bin" / "odw-init").is_file():
            self.fail(f"no tools checkout with odw init at {TOOLS}: run scripts/bootstrap.sh, or set ODAP_TOOLS_DIR")
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.base = self.tmp / "remotes"
        (self.base / "example-org").mkdir(parents=True)
        git("clone", "-q", "--bare", str(TOOLS), str(self.base / "example-org" / "tools.git"))
        remote(self.base, "alpha", {"README.md": "alpha\n"})
        remote(self.base, "overlay", {"manifest.toml": OVERLAY})
        remote(self.base, "notes", {"README.md": "notes\n"})
        self.ws = self.tmp / "ws"
        (self.ws / "scripts").mkdir(parents=True)
        shutil.copy2(SHIM, self.ws / "scripts" / "bootstrap.sh")
        (self.ws / "manifest.toml").write_text(MANIFEST)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_shim(self, *args, **extra):
        return subprocess.run(["sh", str(self.ws / "scripts" / "bootstrap.sh"), *args], capture_output=True,
                              text=True, stdin=subprocess.DEVNULL, timeout=180,
                              env=env(**{"ODAP_GIT_BASE": self.base.as_uri(), **extra}))

    def report(self, r):
        self.assertEqual(r.returncode, 0, r.stderr)
        doc = json.loads(r.stdout)
        self.assertEqual(doc["schema"], "opendap.workspace-clones/v1")
        self.assertTrue(all(i["status"] in STATUSES for i in doc["items"]))
        return {i["path"]: i["status"] for i in doc["items"]}

    def test_a_fresh_workspace_bootstraps_tools_then_everything_it_can_reach(self):
        r = self.run_shim("--json")
        self.assertIn("cloned example-org/tools into public/tools", r.stderr)
        self.assertEqual(self.report(r), {
            "public/tools": "present", "public/alpha": "cloned", "private/overlay": "cloned",
            "private/notes": "cloned", "private/secret": "skipped"})
        self.assertTrue((self.ws / "public/tools/workspace/bin/odw-init").is_file())
        self.assertEqual((self.ws / "private/notes/README.md").read_text(), "notes\n")
        again = self.report(self.run_shim("--json"))
        self.assertEqual({p: s for p, s in again.items() if p != "private/secret"},
                         dict.fromkeys(["public/tools", "public/alpha", "private/overlay", "private/notes"],
                                       "present"))

    def test_public_only_and_update(self):
        self.assertEqual(self.report(self.run_shim("--public-only", "--json")),
                         {"public/tools": "present", "public/alpha": "cloned"})
        self.assertFalse((self.ws / "private").exists())
        update = self.report(self.run_shim("--update", "--json"))
        self.assertEqual(update["public/alpha"], "current")
        self.assertEqual(update["private/overlay"], "cloned")  # --update also clones what is missing

    def test_dry_run_without_tools_says_what_comes_first(self):
        r = self.run_shim("--dry-run", "--json")
        self.assertEqual(self.report(r), {"public/tools": "would-clone"})
        self.assertFalse((self.ws / "public").exists())

    def test_credentials_in_the_remote_base_are_never_printed(self):
        base = "https://user:s3cret@127.0.0.1:9/"  # a closed port: the clone fails at once
        for args in (("--dry-run", "--json"), ("--json",)):
            r = self.run_shim(*args, ODAP_GIT_BASE=base)
            self.assertNotIn("s3cret", r.stdout + r.stderr)
            self.assertIn("https://127.0.0.1:9/example-org/tools.git", r.stdout + r.stderr)
        self.assertEqual(r.returncode, 1)
        self.assertIn("error tools.clone_failed", r.stderr)

    def test_an_existing_tools_checkout_is_used(self):
        r = self.run_shim("--public-only", "--dry-run", "--json", ODAP_TOOLS_DIR=str(TOOLS))
        self.assertEqual(self.report(r), {"public/tools": "would-clone", "public/alpha": "would-clone"})

    def test_usage_and_a_missing_manifest(self):
        r = self.run_shim("--nope")
        self.assertEqual(r.returncode, 2)
        self.assertIn("error input.invalid", r.stderr)
        self.assertIn("bootstrap.sh", self.run_shim("--help").stdout)
        (self.ws / "manifest.toml").unlink()
        r = self.run_shim()
        self.assertEqual(r.returncode, 2)
        self.assertIn("error manifest.not_found", r.stderr)


if __name__ == "__main__":
    sys.exit(unittest.main())
