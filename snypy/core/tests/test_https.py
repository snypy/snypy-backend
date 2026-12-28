import os
import subprocess
import sys

import pytest

from django.conf import settings


@pytest.mark.django_db
@pytest.mark.parametrize("https_only", ["True", "False"])
def test_https_only(https_only):
    code = (
        "import snypy.settings as s; "
        "print(all(getattr(s, n, False) for n in "
        "('SECURE_SSL_REDIRECT', 'SECURE_HSTS_SECONDS', 'SESSION_COOKIE_SECURE', 'CSRF_COOKIE_SECURE')))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=settings.BASE_DIR,
        env={**os.environ, "HTTPS_ONLY": https_only},
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == https_only
