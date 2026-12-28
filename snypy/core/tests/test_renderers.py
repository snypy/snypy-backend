import os
import subprocess
import sys

import pytest

from django.conf import settings


@pytest.mark.django_db
@pytest.mark.parametrize("debug, browsable", [("False", False), ("True", True)])
def test_browsable_api_is_for_development(debug, browsable):
    code = "import snypy.settings as s; print('DEFAULT_RENDERER_CLASSES' not in s.REST_FRAMEWORK)"
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=settings.BASE_DIR,
        env={**os.environ, "DEBUG": debug, "SECRET_KEY": "test"},
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == str(browsable)
