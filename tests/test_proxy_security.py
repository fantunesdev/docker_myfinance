"""Static guard for a reproducible proxy image; runtime is validated separately."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProxySecurityTests(unittest.TestCase):
    def test_nginx_has_explicit_version_and_sha256_digest(self):
        images = re.findall(r'image:\s+(nginx:\S+)', (ROOT / 'docker-compose.yml').read_text())
        self.assertEqual(len(images), 1)
        self.assertRegex(images[0], r'^nginx:1\.30\.8-alpine@sha256:[0-9a-f]{64}$')

    def test_runtime_limits_are_forwarded_by_the_shared_environment(self):
        config = (ROOT / 'docker-compose.yml').read_text()
        for name in ('IMPORT_MAX_BYTES', 'IMPORT_MAX_ROWS', 'IMPORT_MAX_PREDICTIONS',
                     'IMPORT_TIMEOUT_SECONDS', 'LOGIN_RATE_WINDOW', 'LOGIN_ACCOUNT_LIMIT', 'LOGIN_IP_LIMIT'):
            self.assertRegex(config, r'(?m)^    ' + name + r': "\$\{' + name + r':-[0-9]+\}"$')
