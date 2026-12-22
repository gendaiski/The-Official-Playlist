import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import libretime_check as check


class Checks(unittest.TestCase):
    def test_rejects_credentials_and_insecure_origins(self):
        for url in ['http://station/', 'https://user:secret@station/', 'https://station/?key=secret']:
            with self.subTest(url=url), self.assertRaises(ValueError):
                check.check_http(url)

    def test_gateway_is_not_admin_or_audio(self):
        with patch.object(check, 'request', return_value=(502, '', b'')):
            result = check.check_http('https://station.example')
        self.assertFalse(result['login']['passed'])
        self.assertFalse(result['stream']['passed'])

    def test_login_and_fake_audio_do_not_prove_broadcast(self):
        with patch.object(check, 'request', return_value=(200, 'text/html', b'<form><input type="password">')):
            result = check.check_http('https://station.example')
        self.assertTrue(result['login']['passed'])
        self.assertEqual(result['login']['admin_authentication'], 'not_tested')
        self.assertFalse(result['stream']['passed'])

    def test_refuses_redirect(self):
        self.assertIsNone(check.NoRedirect().redirect_request(None, None, 302, '', {}, 'https://other/'))

    def test_host_identifies_missing_media_mount_without_disclosing_env(self):
        with tempfile.TemporaryDirectory() as folder:
            evaluation = Path(folder) / 'evaluation'
            evaluation.mkdir()
            (evaluation / 'compose.yml').touch()
            (evaluation / '.env').write_text('SECRET=never-print-this\n')
            rows = [{'Service': name, 'ID': name} for name in check.SERVICES]
            def docker(command):
                if command[1] == 'compose':
                    return rows
                return [{'State': {'Running': True}, 'Mounts': [],
                         'Config': {'Env': ['SECRET=never-print-this']}}]
            with patch.object(check, 'docker_json', side_effect=docker):
                result = check.check_host(folder)
        self.assertFalse(result['passed'])
        self.assertNotIn('never-print-this', json.dumps(result))
        self.assertEqual(result['missing_services'], [])

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg required for real decoder test')
    def test_real_mp3_and_silence(self):
        for source, expected in [('sine=frequency=440:duration=3', True),
                                 ('anullsrc=r=44100:cl=stereo', False)]:
            data = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', source,
                                   '-t', '3', '-f', 'mp3', 'pipe:1'],
                                  capture_output=True, check=True).stdout
            self.assertEqual(check.decode_audio(data)['passed'], expected)


if __name__ == '__main__':
    unittest.main()
