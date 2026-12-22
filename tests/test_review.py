"""Black-box tests use invented projects and the same isolated command as CI."""

import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "website-security"
SCRIPT = SKILL / "scripts" / "review.py"


class Project(unittest.TestCase):
    def setUp(self):
        # Inherit the Windows test runner's ACLs for these synthetic files.
        parent = Path(tempfile.gettempdir()).resolve()
        self.work = parent / ("website-skill-" + uuid.uuid4().hex)
        self.work.mkdir(mode=0o777 if os.name == "nt" else 0o700)
        self.assertEqual(self.work.resolve().parent, parent)
        self.addCleanup(shutil.rmtree, self.work)
        self.site = self.work / "my site"
        self.site.mkdir()

    def write(self, relative, text):
        path = self.site / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def audit(self, name, data):
        path = self.work / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def run_cli(self, *args, code=0):
        proc = subprocess.run(
            [sys.executable, "-I", "-S", SCRIPT, self.site, *args],
            cwd=self.site, capture_output=True, encoding="utf-8", timeout=20,
        )
        self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)
        return proc

    def data(self, *args, code=0):
        return json.loads(self.run_cli("--format", "json", *args, code=code).stdout)

    def test_offline_html_report(self):
        self.write("settings.py", "DEBUG = True\n# private marker\n")
        page = self.run_cli("--format", "html", "--fail-on", "high", code=1).stdout
        self.assertTrue(page.startswith("<!doctype html>"))
        self.assertIn("Content-Security-Policy", page)
        self.assertIn("default-src 'none'", page)
        self.assertIn("High / DEBUG", page)
        self.assertIn("settings.py:1", page)
        self.assertIn("No audit supplied", page)
        self.assertNotIn("private marker", page)
        self.assertNotIn("DEBUG = True", page)
        self.assertNotIn("Verify these changes", page)
        self.assertNotRegex(page.lower(), r"<(?:script|link|iframe|img)\b")
        target = self.work / "review.html"
        self.run_cli("--format", "html", "--output", target)
        self.assertEqual(target.read_text(encoding="utf-8"), page)
        self.run_cli("--format", "html", "--output", target, code=2)

    def test_html_comparison_escapes_paths(self):
        self.write("settings.py", "DEBUG = True")
        data = self.data()
        data["findings"][0]["path"] = "old/<script>marker</script>&\u202e.py"
        old = self.audit("old.json", data)
        page = self.run_cli("--format", "html", "--baseline", old).stdout
        self.assertIn("New / High / DEBUG", page)
        self.assertIn("Verify these changes", page)
        self.assertIn("old/&lt;script&gt;marker&lt;/script&gt;&amp;", page)
        self.assertNotIn("<script>", page)
        self.assertNotIn("\u202e", page)
        self.assertIn("No longer flagged", page)

    def test_html_incomplete_and_empty(self):
        self.write("a&b/package.json", "{")
        page = self.run_cli("--format", "html", code=2).stdout
        self.assertIn("Incomplete review", page)
        self.assertIn("Coverage gaps", page)
        self.assertIn("a&amp;b/package.json", page)
        self.write("a&b/package.json", "{}")
        page = self.run_cli("--format", "html").stdout
        self.assertIn("No matching policy flags", page)
        self.assertNotIn("Coverage gaps", page)

    def test_stack_hints_for_specialists(self):
        self.write("supabase/config.toml", "")
        self.write("storage.rules", "")
        self.write("compose.yaml", "services: {}")
        self.write("package.json", '{"dependencies":{"openai":"*"}}')
        self.assertTrue({"Supabase", "Firebase", "Docker", "OpenAI SDK"}.issubset(self.data()["stacks"]))

    def test_monorepo(self):
        self.write("store/package.json", '{"dependencies":{"next":"*","react":"*"}}')
        self.write("panel/composer.json", '{"require":{"laravel/framework":"*"}}')
        self.write("jobs/composer.json", '{"require":{"symfony/framework-bundle":"*"}}')
        self.write("api/requirements.txt", "Django>=5\n")
        self.write("deploy/nginx.conf", "server_tokens off;")
        self.write("deploy/.htaccess", "Options -Indexes")
        self.write("infra/main.tf", 'resource "aws_db_instance" "db" {}')
        result = self.data("--fail-on", "low")
        self.assertEqual(set(result["stacks"]), {
            "Next.js", "React", "Node.js", "PHP", "Laravel", "Symfony",
            "Python", "Django", "Nginx", "Apache", "AWS",
        })
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["audits"], [])

    def test_private_files_and_values_stay_private(self):
        marker = "synthetic-marker-Q748893"
        self.write(".env", "DB_PASSWORD=" + marker)
        self.write(".env.production", "DB_PASSWORD=" + marker)
        self.write("public/.env", marker)
        self.write("public/copy.sql", marker)
        self.write("public/.git/config", marker)
        self.write("src/app.tsx", "const name = process.env.NEXT_PUBLIC_" + "SERVICE_SECRET")
        self.write("api/settings.py", f"SECRET_KEY = '{marker}'")
        self.write("vendor/lib/settings.py", "DEBUG = True")
        data = self.data("--fail-on", "critical", code=1)
        self.assertEqual(data["private_files_skipped"], 3)
        self.assertEqual(data["files_read"], 2)
        self.assertCountEqual([i["rule"] for i in data["findings"]],
                              ["PUBLIC-FILE"] * 3 + ["PUBLIC-ENV", "CONFIG-SECRET"])
        for output in (json.dumps(data), self.run_cli().stdout):
            self.assertNotIn(marker, output)
            self.assertNotIn(str(self.site), output)

    def test_more_site_types_and_private_cms_configuration(self):
        self.write("app/package.json", json.dumps({"dependencies": {
            "nuxt": "*", "express": "*", "@angular/core": "*", "@sveltejs/kit": "*",
        }}))
        self.write("site/src/app.vue", "<template></template>")
        self.write("site/src/card.svelte", "<div></div>")
        self.write("docs/index.astro", "<title>Docs</title>")
        self.write("store/theme.liquid", "{{ page.title }}")
        self.write("blog/wp-content/themes/custom/index.php", "<?php")
        self.write("blog/wp-config.php", "").write_bytes(b"\xff\x00")
        self.write("api/requirements.txt", "fastapi>=0.1\nFlask>=2")
        result = self.data()
        self.assertEqual(set(result["stacks"]), {
            "Nuxt", "Express", "Angular", "SvelteKit", "Svelte", "Vue", "Astro", "Liquid",
            "PHP", "WordPress", "Node.js", "Python", "FastAPI", "Flask",
        })
        self.assertEqual(result["private_files_skipped"], 1)
        self.assertEqual(result["findings"], [])

    def test_examples_references_comments_and_public_identifiers(self):
        self.write(".env.example", "DB_PASSWORD=your_password\nAPP_KEY=change-me\nAPP_DEBUG=true\n")
        self.write("src/settings.py", '# DEBUG = True\nSECRET_KEY = os.environ["APP_KEY"]\n')
        self.write("src/app.js", "const id = process.env.NEXT_PUBLIC_ANALYTICS_ID")
        self.write("php.ini", "; display_errors = On\nsession.cookie_secure = 1")
        self.write("nginx.conf", "ssl_protocols TLSv1.2 TLSv1.3;\n# autoindex on;")
        self.assertEqual(self.data()["findings"], [])

    def test_fresh_checkout_flags_private_names_without_reading(self):
        self.write("index.html", "<title>Example</title>")
        self.write(".env", "").write_bytes(b"\0\xff")
        self.write("deploy/service.key", "").write_bytes(b"\0\xff")
        self.assertEqual(self.data()["findings"], [])
        data = self.data("--tracked-tree", "--fail-on", "high", code=1)
        self.assertEqual(data["stacks"], ["HTML"])
        self.assertEqual(data["files_read"], 1)
        self.assertEqual([i["rule"] for i in data["findings"]], ["TRACKED-PRIVATE"] * 2)
        baseline = self.audit("before.json", data)
        self.run_cli("--baseline", baseline, code=2)

    def test_django_settings(self):
        self.write("settings/production.py", "\n".join([
            "DEBUG = True", "ALLOWED_HOSTS = ['*']", "SESSION_COOKIE_SECURE = False",
            "CSRF_COOKIE_SECURE = False", "SESSION_COOKIE_HTTPONLY = False",
            "CORS_ALLOW_ALL_ORIGINS = True", "DEBUG = True",
        ]))
        result = self.data("--fail-on", "high", code=1)
        self.assertIn("Django", result["stacks"])
        self.assertEqual({f["rule"]: f["line"] for f in result["findings"]},
                         {"DEBUG": 1, "HOSTS": 2, "COOKIE-TLS": 3, "COOKIE-JS": 5, "CORS": 6})

    def test_php_and_database(self):
        self.write("php.ini", "display_errors=On\nsession.cookie_secure=0\nsession.cookie_httponly=off")
        self.write("config/packages/prod.yaml", "framework:\n  session:\n    cookie_secure: false")
        self.write("config/app.php", "<?php\n  'debug' => true,")
        self.write(".env.production.example", "DB_USERNAME=root\nPGSSLMODE=disable\nNODE_TLS_REJECT_UNAUTHORIZED=0")
        self.assertCountEqual([f["rule"] for f in self.data()["findings"]],
                              ["COOKIE-TLS"] * 2 + ["DEBUG"] * 2 + ["COOKIE-JS", "DB-ROLE", "DB-TLS", "NODE-TLS"])

    def test_servers(self):
        self.write("nginx.conf", "\n".join([
            "autoindex on;", "client_max_body_size 0;", "ssl_protocols TLSv1 TLSv1.2;",
            "server_tokens on;", 'add_header Strict-Transport-Security "max-age=0" always;',
        ]))
        self.write("httpd.conf", "\n".join([
            "Options FollowSymLinks Indexes", "LimitRequestBody 0", "SSLProtocol +TLSv1.1 +TLSv1.2",
            "ServerTokens Full", 'Header always set Access-Control-Allow-Origin "*"',
        ]))
        self.assertCountEqual([f["rule"] for f in self.data()["findings"]],
                              ["LISTING", "BODY-LIMIT", "TLS-LEGACY", "BANNER"] * 2 + ["HSTS", "CORS"])

    def test_cloud_templates(self):
        self.write("infra/main.tf", 'resource "aws_db_instance" "main" {\n publicly_accessible = true\n storage_encrypted = false\n}')
        self.write("infra/app.yaml", "Resources:\n  Type: AWS::S3::Bucket\n  BlockPublicPolicy: false\n  ViewerProtocolPolicy: allow-all")
        self.assertCountEqual([f["rule"] for f in self.data()["findings"]],
                              ["RDS-PUBLIC", "STORAGE", "S3-BLOCK", "CDN-HTTP"])

    def test_threshold_is_inclusive(self):
        self.write("nginx.conf", "autoindex on;")
        self.run_cli("--fail-on", "high")
        self.run_cli("--fail-on", "medium", code=1)
        self.run_cli("--fail-on", "low", code=1)

    def test_baseline_output_is_private_and_cannot_be_overwritten(self):
        self.write("config.py", "DEBUG = True")
        out = self.work / "before.json"
        proc = self.run_cli("--format", "json", "--output", out)
        self.assertEqual(proc.stdout, "")
        original = out.read_bytes()
        self.assertEqual(json.loads(original)["findings"][0]["rule"], "DEBUG")
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(out.stat().st_mode) & 0o077, 0)
        self.run_cli("--output", out, code=2)
        self.assertEqual(out.read_bytes(), original)

    def test_before_after_does_not_equate_disappearance_with_a_fix(self):
        self.write("settings.py", "DEBUG = True\nSESSION_COOKIE_SECURE = False")
        before = self.work / "before.json"
        self.run_cli("--format", "json", "--output", before)
        self.write("settings.py", "# moved\nDEBUG = True\nSESSION_COOKIE_SECURE = True\n")
        self.write("nginx.conf", "autoindex on;")
        diff = self.data("--baseline", before)["comparison"]
        self.assertEqual(diff["before"], {"high": 2})
        self.assertEqual([i["rule"] for i in diff["no_longer_flagged"]], ["COOKIE-TLS"])
        self.assertEqual([i["rule"] for i in diff["new"]], ["LISTING"])
        out = self.work / "after.md"
        self.run_cli("--baseline", before, "--output", out)
        markdown = out.read_text(encoding="utf-8")
        self.assertIn("No longer flagged", markdown)
        self.assertIn("Verify these changes", markdown)
        self.assertNotIn("Fixed", markdown)

    def test_bad_input_and_empty_project_fail_closed(self):
        self.assertTrue(self.data(code=2)["gaps"])
        self.write("package.json", '{"dependencies":')
        self.write("huge.php", "x" * (1024 * 1024 + 1))
        self.write("broken.py", "").write_bytes(b"\xff\xff")
        self.assertEqual(len(self.data(code=2)["gaps"]), 3)
        self.run_cli("--baseline", self.audit("bad.json", {}), code=2)

    def test_project_code_is_not_imported(self):
        self.write("settings.py", "raise AssertionError('must not execute')\nDEBUG = False")
        self.write("json.py", "raise AssertionError('must not import')")
        self.write("sitecustomize.py", "raise AssertionError('must not execute')")
        self.assertEqual(self.data()["files_read"], 3)

    def test_install_in_each_agent_and_run_from_project(self):
        self.write("index.html", "<title>Store</title>")
        for agent, folder in (("codex", ".agents"), ("claude", ".claude"), ("cursor", ".cursor")):
            with self.subTest(agent=agent):
                args = [sys.executable, "-I", "-S", ROOT / "install.py", self.site, "--agent", agent]
                subprocess.run(args, check=True, capture_output=True)
                dest = self.site / folder / "skills" / "website-security"
                self.assertEqual({p.name for p in dest.parent.iterdir()},
                                 {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")})
                self.assertTrue((dest / "agents/openai.yaml").is_file())
                self.assertEqual((dest / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
                entry = (dest / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue(entry.startswith("---\nname: website-security\ndescription: "))
                targets = re.findall(r"\]\((references/[^)]+)\)", entry)
                self.assertEqual(set(targets), {
                    "references/" + path.name for path in (SKILL / "references").glob("*.md")
                })
                for target in targets:
                    self.assertTrue((dest / target).is_file())
                proc = subprocess.run([sys.executable, "-I", "-S", dest / "scripts/review.py", ".",
                                       "--format", "json"], cwd=self.site, capture_output=True, check=True)
                self.assertEqual(json.loads(proc.stdout)["files_read"], 1)
                (dest / "SKILL.md").write_text("local change")
                self.assertEqual(subprocess.run(args, capture_output=True).returncode, 2)
                self.assertEqual((dest / "SKILL.md").read_text(), "local change")

    def test_individual_skill_installations(self):
        install = [sys.executable, "-I", "-S", ROOT / "install.py"]
        listing = subprocess.check_output(install + ["--list"], text=True).splitlines()
        self.assertEqual(listing, sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")))
        for name in listing:
            with self.subTest(name=name):
                project = self.site / name
                project.mkdir()
                subprocess.run(install + [project, "--skill", name], check=True, capture_output=True)
                parent = project / ".agents" / "skills"
                self.assertEqual([p.name for p in parent.iterdir()], [name])
                source = ROOT / "skills" / name
                for path in source.rglob("*"):
                    if path.suffix in {".md", ".yaml", ".py", ".js"}:
                        self.assertEqual((parent / name / path.relative_to(source)).read_bytes(), path.read_bytes())

    def test_existing_skill_prevents_partial_install(self):
        install = [sys.executable, "-I", "-S", ROOT / "install.py", self.site]
        subprocess.run(install + ["--skill", "secure-forms"], check=True, capture_output=True)
        result = subprocess.run(install + ["--skill", "secure-api", "--skill", "secure-forms"],
                                capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.site / ".agents/skills/secure-api").exists())

    def test_skill_discovery_and_local_references(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        main = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for entry in (ROOT / "skills").glob("*/SKILL.md"):
            name = entry.parent.name
            with self.subTest(name=name):
                content = entry.read_text(encoding="utf-8")
                self.assertRegex(name, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertRegex(content, rf"^---\nname: {name}\ndescription: [^:<>\n]{{1,1024}}\n---\n")
                self.assertNotIn("TODO", content)
                self.assertIn(f"[{name}](skills/{name}/SKILL.md)", readme)
                self.assertIn(name, main)
                meta = (entry.parent / "agents/openai.yaml").read_text(encoding="utf-8")
                self.assertIn("$" + name, meta)
                for link in re.findall(r"\]\(([^)]+)\)", content):
                    if not link.startswith("https://"):
                        target = (entry.parent / link).resolve()
                        self.assertTrue(target.is_relative_to(entry.parent))
                        self.assertTrue(target.is_file())

    def test_plugin_metadata_agrees(self):
        manifests = [
            json.loads((ROOT / rel).read_text(encoding="utf-8")) for rel in (
                "plugin.json", ".claude-plugin/plugin.json", ".cursor-plugin/plugin.json"
            )
        ]
        self.assertEqual({m["name"] for m in manifests}, {"website-security"})
        self.assertEqual(len({m["version"] for m in manifests}), 1)
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(market["plugins"][0]["name"], manifests[0]["name"])
        self.assertEqual((ROOT / market["plugins"][0]["source"]).resolve(), ROOT)

    def test_skip_file_and_directory_links(self):
        self.write("settings.py", "DEBUG = False")
        other = self.work / "outside"
        other.mkdir()
        (other / "config.py").write_text("DEBUG = True")
        try:
            (self.site / "linked").symlink_to(other, target_is_directory=True)
            (self.site / "config.py").symlink_to(other / "config.py")
        except OSError:
            self.skipTest("File system does not grant symlink creation")
        data = self.data()
        self.assertEqual(data["links_skipped"], 2)
        self.assertEqual(data["findings"], [])

    def test_markdown_escapes_file_names(self):
        self.write("`[report](test)`/config.py", "DEBUG = True")
        md = self.run_cli().stdout
        self.assertNotIn("[report](test)", md)
        self.assertIn("%60%5B", md)

    def test_three_audit_formats(self):
        self.write("package.json", "{}")
        npm = self.audit("npm.json", {"auditReportVersion": 2, "vulnerabilities": {
            "@scope/demo": {"severity": "moderate", "via": ["private-note"]},
        }})
        php = self.audit("composer.json", {"advisories": {"org/demo": [
            {"severity": "low"}, {"severity": "high"},
        ]}})
        pip = self.audit("pip.json", {"dependencies": [
            {"name": "demo", "version": "1", "vulns": [{"id": "example"}]},
        ]})
        args = ["--audit", npm, "--audit", php, "--audit", pip]
        data = self.data(*args, "--fail-on", "critical", code=1)
        self.assertEqual(data["audits"], ["npm", "composer", "pip-audit"])
        self.assertEqual([i["severity"] for i in data["findings"]], ["high", "medium", "review"])
        self.assertNotIn("private-note", json.dumps(data))
        before = self.audit("before.json", data)
        self.run_cli("--baseline", before, code=2)

    def test_empty_and_incomplete_audits(self):
        self.write("package.json", "{}")
        for evidence in ({"auditReportVersion": 2, "vulnerabilities": {}}, {"advisories": []},
                         [{"name": "pkg", "version": "1", "vulns": []}]):
            with self.subTest(evidence=evidence):
                data = self.data("--audit", self.audit("clean.json", evidence))
                self.assertEqual(data["findings"], [])
                self.assertTrue(data["audits"])
        for evidence in ([], {"error": "no data"}, {"advisories": {"org/demo": []}},
                         {"advisories": [], "errors": ["incomplete"]},
                         {"dependencies": [{"name": "demo", "skip_reason": "unknown"}]},
                         {"auditReportVersion": 2, "vulnerabilities": {"a": {"severity": "invalid"}}}):
            with self.subTest(evidence=evidence):
                self.run_cli("--audit", self.audit("bad.json", evidence), code=2)

    def test_failed_import_never_prints_audit_contents(self):
        self.write("package.json", "{}")
        bad = self.audit("bad.json", {"error": "synthetic-private-note"})
        result = self.run_cli("--audit", bad, code=2)
        self.assertIn("Audit 1", result.stderr)
        self.assertNotIn("synthetic-private-note", result.stdout + result.stderr)

    def test_gap_cannot_become_a_baseline(self):
        path = self.write("package.json", "{")
        baseline = self.work / "partial.json"
        self.run_cli("--format", "json", "--output", baseline, code=2)
        path.write_text("{}")
        result = self.run_cli("--baseline", baseline, code=2)
        self.assertIn("complete JSON baseline", result.stderr)


if __name__ == "__main__":
    unittest.main()
