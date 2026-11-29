"""Static routing contracts; these do not replace nginx -t/runtime validation."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ['nginx/default.conf', 'nginx/bluegreen.conf.template']


def location_body(config, modifier, path):
    pattern = r'location\s+' + re.escape(modifier) + r'\s+' + re.escape(path) + r'\s*\{([^{}]*)\}'
    match = re.search(pattern, config)
    return match.group(1) if match else ''


class PrivateMediaPolicyTests(unittest.TestCase):
    def test_private_directories_and_files_are_denied_before_public_media(self):
        for name in CONFIGS:
            config = (ROOT / name).read_text()
            for directory in ('/media/uploads/dreams', '/media/uploads/dream-documents'):
                for modifier, path in (('=', directory), ('^~', directory + '/')):
                    with self.subTest(config=name, path=path):
                        body = location_body(config, modifier, path)
                        # An unconditional terminal response prevents alias/proxy delivery.
                        self.assertRegex(body, r'^\s*return\s+404\s*;\s*$')

    def test_public_media_and_authorized_application_routes_are_preserved(self):
        for name in CONFIGS:
            config = (ROOT / name).read_text()
            with self.subTest(config=name):
                self.assertRegex(config, r'location\s+/\s*\{\s*proxy_pass\s+http://')
                self.assertRegex(config, r'location\s+/media/\s*\{\s*alias\s+/media/\s*;\s*\}')


if __name__ == '__main__':
    unittest.main()
