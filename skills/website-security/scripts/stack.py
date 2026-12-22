"""Recognize project metadata without importing any application modules."""

import json
import re

TEMPLATES = {".vue": "Vue", ".astro": "Astro", ".svelte": "Svelte", ".liquid": "Liquid",
             ".html": "HTML", ".htm": "HTML", ".twig": "Twig"}
SOURCE = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".php", ".py", *TEMPLATES}
JS_PACKAGES = {
    "next": "Next.js", "react": "React", "vue": "Vue", "nuxt": "Nuxt", "@angular/core": "Angular",
    "svelte": "Svelte", "@sveltejs/kit": "SvelteKit", "astro": "Astro", "gatsby": "Gatsby",
    "express": "Express", "fastify": "Fastify", "@nestjs/core": "NestJS", "hono": "Hono",
    "@supabase/supabase-js": "Supabase", "@supabase/ssr": "Supabase",
    "firebase": "Firebase", "firebase-admin": "Firebase", "firebase-functions": "Firebase",
    "openai": "OpenAI SDK", "@anthropic-ai/sdk": "Anthropic SDK", "ai": "AI SDK",
}
PHP_PACKAGES = {
    "laravel/framework": "Laravel", "symfony/framework-bundle": "Symfony",
    "symfony/symfony": "Symfony", "drupal/core": "Drupal", "drupal/core-recommended": "Drupal",
    "roots/wordpress": "WordPress",
}
CONFIG = {".conf", ".ini", ".yaml", ".yml", ".tf", ".tfvars", ".toml"}
PUBLIC_ROOTS = {"public", "public_html", "wwwroot", "htdocs", "webroot", "static"}
MANIFESTS = {
    "package.json", "composer.json", "pyproject.toml", "requirements.txt",
    "pipfile", "manage.py", "artisan", "cdk.json", "amplify.yml", "template.json",
    "serverless.yml", "serverless.yaml", "dockerfile", ".htaccess",
    "firebase.json", "firestore.rules", "storage.rules", "database.rules.json",
}


def is_env(name):
    return name == ".env" or name.startswith(".env.")


def is_example(name):
    return name.endswith((".example", ".sample", ".template", ".dist"))


def private_file(name):
    return ((is_env(name) and not is_example(name))
            or name in {"id_rsa", "id_ed25519", ".htpasswd", "wp-config.php"}
            or name.endswith((".key", ".p12", ".pfx")))


def web_file(path):
    name = path.name.lower()
    return bool(PUBLIC_ROOTS.intersection(part.lower() for part in path.parts[:-1])) and (
        private_file(name) or name in {".npmrc", ".git"}
        or name.endswith((".sql", ".sql.gz", ".sqlite", ".sqlite3"))
    )


def server_path(path):
    return (path.name == ".htaccess" or path.suffix == ".conf"
            or "sites-available" in path.parts or "sites-enabled" in path.parts)


def eligible(path):
    name = path.name.lower()
    if is_env(name):
        return is_example(name)
    return (name in MANIFESTS or path.suffix.lower() in SOURCE | CONFIG
            or name.startswith("requirements") and name.endswith(".txt")
            or name.endswith((".template.json", ".cfn.json")) or server_path(path))


def detect(path, text):
    name = path.name.lower()
    stacks = set()
    if name in {"package.json", "composer.json"}:
        manifest = json.loads(text)
        if not isinstance(manifest, dict):
            raise ValueError("Invalid manifest")
        js = name == "package.json"
        keys = ("dependencies", "devDependencies", "peerDependencies") if js else ("require", "require-dev")
        packages = set()
        for key in keys:
            group = manifest.get(key, {})
            if not isinstance(group, dict) and group != []:
                raise ValueError("Invalid package list")
            packages.update(group)
        stacks.add("Node.js" if js else "PHP")
        known = JS_PACKAGES if js else PHP_PACKAGES
        stacks.update(known[package] for package in packages.intersection(known))
    if name.startswith("next.config."):
        stacks.add("Next.js")
    if name in {"firebase.json", "firestore.rules", "storage.rules", "database.rules.json"}:
        stacks.add("Firebase")
    if name == "config.toml" and path.parent.name.lower() == "supabase":
        stacks.add("Supabase")
    if name in {"dockerfile", "compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml"}:
        stacks.add("Docker")
    if path.suffix.lower() in TEMPLATES:
        stacks.add(TEMPLATES[path.suffix.lower()])
    if "wp-content" in path.parts or name == "wp-settings.php":
        stacks.add("WordPress")
    if name == "artisan":
        stacks.update(("PHP", "Laravel"))
    if name.endswith(".php"):
        stacks.add("PHP")
    if name.endswith(".py") or name in {"pyproject.toml", "pipfile"} or name.startswith("requirements"):
        stacks.add("Python")
        django = r"(?im)^[ \t]*(?:from django\b|import django\b|[\"']?django(?:[=<>~!;\s\"'\[]|$)|DJANGO_SETTINGS_MODULE\b)"
        if re.search(django, text) or re.search(r"(?m)^(?:INSTALLED_APPS|ALLOWED_HOSTS|ROOT_URLCONF|CSRF_COOKIE_SECURE)\s*=", text):
            stacks.add("Django")
        for package in ("Flask", "FastAPI"):
            if re.search(rf"(?im)^[ \t]*(?:from |import |[\"']?){package}\b", text):
                stacks.add(package)
    if name in {"nginx.conf", "apache2.conf", "httpd.conf", ".htaccess"}:
        stacks.add("Nginx" if name == "nginx.conf" else "Apache")
    if name in {"cdk.json", "amplify.yml"}:
        stacks.add("AWS")
    if path.suffix in CONFIG or name.endswith(".json") or server_path(path):
        if re.search(r'(?m)^[ \t]*(?:server\s*\{|location\s+|proxy_pass\s|autoindex\s|client_max_body_size\s|server_tokens\s)', text):
            stacks.add("Nginx")
        if re.search(r"(?im)^[ \t]*(?:<VirtualHost|<Directory|ServerTokens\s|RewriteEngine\s|Options\s+[+-]?Indexes)", text):
            stacks.add("Apache")
        if re.search(r'AWS::|AWSTemplateFormatVersion|(?:resource|data)\s+"aws_|provider\s+"aws"|amazonaws\.com', text):
            stacks.add("AWS")
    return stacks
