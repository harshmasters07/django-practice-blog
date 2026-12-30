import os
import re
import secrets
import subprocess
import sys

import pytest
from django.conf import settings
from django.core.management import call_command


def check_in_production(*args, **env):
    """Runs Django's own check of the project with debugging off."""
    return subprocess.run(
        [sys.executable, "manage.py", "check", *args],
        cwd=settings.BASE_DIR,
        env={**os.environ, "DJANGO_DEBUG": "0", **env},
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.django_db
def test_every_model_change_has_a_migration():
    call_command("makemigrations", "blog", "--check", "--dry-run")


def test_refuses_to_run_in_production_without_a_secret_key():
    result = check_in_production(DJANGO_SECRET_KEY="")
    assert result.returncode != 0
    assert "DJANGO_SECRET_KEY" in result.stderr


def test_production_settings_lack_nothing_but_https():
    result = check_in_production(
        "--deploy", DJANGO_SECRET_KEY=secrets.token_urlsafe(50), DJANGO_ALLOWED_HOSTS="example.com"
    )
    https_settings = {"security.W004", "security.W008", "security.W012", "security.W016"}
    assert set(re.findall(r"security\.\w+", result.stderr)) == https_settings


def test_server_entry_point_loads():
    from config.wsgi import application

    assert application
