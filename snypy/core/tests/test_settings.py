import os
import subprocess
import sys

import pytest

from django.conf import settings


@pytest.mark.django_db
@pytest.mark.parametrize(
    "debug, key, starts",
    [
        ("False", "secret", False),
        ("False", "paouzd*26gjs4r1ut%ki%%cw^kueb8!8zy$hdjc-p_p1b8)!2g", False),
        ("True", "secret", True),
        ("False", "a-random-key", True),
    ],
)
def test_example_secret_key_is_rejected(debug, key, starts):
    result = subprocess.run(
        [sys.executable, "-c", "import snypy.settings"],
        cwd=settings.BASE_DIR,
        env={**os.environ, "DEBUG": debug, "SECRET_KEY": key},
        capture_output=True,
        text=True,
    )
    assert (result.returncode == 0) is starts
    if not starts:
        assert "SECRET_KEY" in result.stderr
