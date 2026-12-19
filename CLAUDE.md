# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

eLanman web: a Django site where logged-in users build up a catalogue of infrastructure/config "objects" (roles, logical groups, config sections, API definitions, templates, values) that feed a multi-step "answer wizard". Docs live on Read the Docs (`docs/`, Sphinx). Originally written for Django 2.0 (2017); upgraded to **Django 6.1 / Python 3.13** (Homebrew `python@3.13`) in Dec 2026.

## Commands

```bash
/opt/homebrew/bin/python3.13 -m venv venv && source venv/bin/activate
pip install -r requirements.txt          # runtime only; docs/requirements.txt adds Sphinx on top
cp .env.example .env                     # then set SECRET_KEY
python manage.py migrate
python manage.py runserver               # also available as the "django" config in .claude/launch.json
python manage.py test                    # smoke tests live in elanmanweb/tests.py
python manage.py test elanmanweb.tests.SmokeTest.test_extender_pages
python manage.py check --deploy
cd docs && make html                     # or: sphinx-build -b html . _build/html
```

`requirements.txt` pins direct dependencies only, with `~=`. Settings come from `python-decouple` (`.env`, gitignored; template in `.env.example`). Only `SECRET_KEY` and `ALLOWED_HOSTS` (CSV) are required. `SITE_ID` defaults to 1 and must match a `django.contrib.sites` row, because allauth SocialApps hang off it. Email uses Django 6.1's `MAILERS` setting, built from the `EMAIL_BACKEND`/`EMAIL_HOST`/`EMAIL_PORT`/`EMAIL_HOST_USER`/`EMAIL_HOST_PASSWORD`/`EMAIL_USE_TLS` env vars. Don't reintroduce the deprecated `EMAIL_*` Django settings. In dev, set `EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend`, since signup needs email verification. `debug_toolbar` is only installed and routed when `DEBUG=True`.

Docs: `docs/conf.py` calls `django.setup()` with `elanmanweb/docsettings.py`, a minimal standalone settings module without decouple or allauth. That module exists only so autodoc can import the apps. RTD builds from `.readthedocs.yaml` (v2).

## Architecture

- **`elanmanweb/`** – project package: `settings.py` (decouple-driven), `docsettings.py` (docs-only), `urls.py`, and `utils.py` with `unique_slug_generator`, which all models use.
- **`extender/`** (mounted at `/dev/`, URL namespace `extend`) – the core. 11 near-identical models (`RoleObject`, `LogicalGroupObject`, `ConfigSectionObject`, `RoleTaskObject`, `RoleTemplateObject`, `ConfigSubObject`, `ConfigValueObject`, `ApiObject`, `ApiSectionObject`, `ApiSubObject`, `ApiValueObject`). Two hierarchies via nullable FKs: Role → RoleTask/RoleTemplate; ConfigSection → ConfigSub → ConfigValue; Api → ApiSection → ApiSub → ApiValue. Every model has the same shape: `owner` FK (`DO_NOTHING`), `shortname`/`exid`/`desc`, `slug`, `ispublic`, `popularity`, a custom QuerySet/Manager with `.search()`, `get_absolute_url`/`get_absolute_url_edit`, and a `title` property (returns `exid`) that the slug generator reads. Slugs are set by one `pre_save` receiver per model at the bottom of `models.py`.
  - Views are one List/Detail/Create/Update CBV quartet per model, all `LoginRequiredMixin`. Visibility rule repeated everywhere: list/detail show `owner == request.user` **OR** `ispublic=True`; update only `owner == request.user`. Create views set `owner` in `form_valid`, and forms take an unused `owner` kwarg via `get_form_kwargs`. URL names follow `create<x>`, `get<x>`, `edit<x>`, `list<x>`.
  - `views.hello` (`/api/hello/`) is a GitHub webhook: it checks the source IP against `api.github.com/meta`, verifies the HMAC-SHA256 `X-Hub-Signature-256` with `GITHUB_WEBHOOK_KEY` (empty key = webhook disabled), and on `push` runs `~/bin/post-receive` (a self-deploy hook).
  - `HomeView` (the site root) and `DevView` also live here.
- **`enhancer/`** (`/contrib/`, namespace `enhancer`) – a single `PublicContrib` model with the same pattern, plus a DeleteView. List/detail are not login-gated.
- **`runnow/`** (`/start/`) – `AnswerWizard`, a `django-formtools` `SessionWizardView` over 5 formsets (regions, brands, servernodes, configlevels, apilevels). No models; `done()` just renders the cleaned data. Choice fields in `runnow/forms.py` take **callables** (`public_roles` and similar) so the DB is queried per request. Never build choices from querysets at module level. Brand and region choices are still placeholders (`PLACEHOLDER_CHOICES`).
- **Templates**: project-level `templates/` holds `base.html`, the shared `form.html` (crispy), `snippets/` (Bootstrap **4.0.0-beta**, jQuery 3.2 and popper from CDN; crispy uses the `bootstrap4` pack), and overrides of the allauth `account/`, `socialaccount/` and `openid/` templates. App templates are in `<app>/templates/`.
- **Auth**: django-allauth with username-or-email login, mandatory email verification, and GitHub + Google social providers (configured through SocialApp rows in the admin, tied to `SITE_ID`).

## Remaining upgrade work

- **Front end** is still Bootstrap 4.0.0-beta / jQuery 3.2.1 from CDNs. Moving to Bootstrap 5 means changing the template markup, switching to `crispy-bootstrap5`, and updating `CRISPY_TEMPLATE_PACK`/`CRISPY_ALLOWED_TEMPLATE_PACKS`.
- **allauth template overrides** in `templates/account|socialaccount|openid` were copied from allauth 0.34. They still render, but they miss newer flows such as login by code and MFA. `openid` is no longer a bundled provider. The login page shows only social providers, and the password form is commented out (wrapped in `<!-- -->`, which does **not** stop template tags from running).
- Models keep `DEFAULT_AUTO_FIELD = AutoField`, so moving to `BigAutoField` would need a migration.
