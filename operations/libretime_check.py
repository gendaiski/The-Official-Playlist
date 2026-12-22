#!/usr/bin/env python3
"""Read-only LibreTime host/HTTPS checks. Never print config, env, or response bodies."""
import argparse
import array
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

SERVICES = {'postgres', 'rabbitmq', 'api', 'worker', 'legacy', 'nginx',
            'analyzer', 'playout', 'liquidsoap', 'icecast'}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Never silently leave the protected origin or follow a login gateway.


def request(url, limit):
    try:
        with urllib.request.build_opener(NoRedirect).open(url, timeout=15) as response:
            return response.status, response.headers.get('Content-Type', ''), response.read(limit)
    except urllib.error.HTTPError as error:
        return error.code, '', b''


def decode_audio(data):
    if not shutil.which('ffmpeg'):
        return {'passed': False, 'reason': 'ffmpeg_missing'}
    result = subprocess.run(
        ['ffmpeg', '-v', 'error', '-f', 'mp3', '-i', 'pipe:0', '-t', '3',
         '-ac', '1', '-ar', '16000', '-f', 'f32le', 'pipe:1'],
        input=data, capture_output=True, timeout=20, check=False)
    samples = array.array('f')
    samples.frombytes(result.stdout[:len(result.stdout) // 4 * 4])
    if sys.byteorder != 'little':
        samples.byteswap()
    if result.returncode or len(samples) < 16000 or not all(map(math.isfinite, samples)):
        return {'passed': False, 'reason': 'mp3_decode_failed_or_less_than_one_second'}
    rms = math.sqrt(sum(value * value for value in samples) / len(samples))
    dbfs = 20 * math.log10(max(rms, 1e-12))
    return {'passed': dbfs > -60, 'decoded_seconds': round(len(samples) / 16000, 2),
            'rms_dbfs': round(dbfs, 1), 'note': 'A short audio sample does not prove continuous playout.'}


def check_http(base):
    parsed = urllib.parse.urlsplit(base)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username
            or parsed.password or parsed.query or parsed.fragment or parsed.path not in ('', '/')):
        raise ValueError('Use an HTTPS origin without credentials, query, fragment, or path.')
    output = {}
    for name, path, limit in [('login', '/login', 262144), ('stream', '/main', 262144)]:
        try:
            status, mime, body = request(base.rstrip('/') + path, limit)
            item = {'status': status, 'content_type': mime, 'passed': False}
            if name == 'login':
                # Presence of a login form is distinct from successful admin authentication.
                lowered = body.lower()
                item['passed'] = status == 200 and b'<form' in lowered and b'password' in lowered
                item['admin_authentication'] = 'not_tested'
            elif status == 200:
                item['audio'] = decode_audio(body)
                item['passed'] = item['audio']['passed']
            output[name] = item
        except (OSError, TimeoutError, subprocess.SubprocessError) as error:
            output[name] = {'passed': False, 'error_type': type(error).__name__}
    return output


def docker_json(command):
    # Capture stderr privately; Docker errors/config can include sensitive details.
    result = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    if result.returncode:
        raise RuntimeError('docker_command_failed')
    text = result.stdout.strip()
    if not text:
        return []
    if text.startswith('['):
        return json.loads(text)
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def check_host(workspace):
    root = Path(workspace).resolve()
    compose = root / 'evaluation' / 'compose.yml'
    env = root / 'evaluation' / '.env'
    if not compose.is_file() or not env.is_file():
        return {'passed': False, 'reason': 'existing_compose_or_private_env_missing'}
    rows = docker_json(['docker', 'compose', '--env-file', str(env), '-f', str(compose),
                        'ps', '--all', '--format', 'json'])
    summaries = []
    found = set()
    for row in rows:
        service = row.get('Service')
        if service not in SERVICES:
            continue
        found.add(service)
        records = docker_json(['docker', 'inspect', row['ID']])
        record = records[0]
        state = record.get('State', {})
        health = state.get('Health', {}).get('Status', 'not_configured')
        mounts = record.get('Mounts', [])
        expected = {'postgres': '/var/lib/postgresql/data', 'legacy': '/srv/libretime',
                    'api': '/srv/libretime', 'analyzer': '/srv/libretime'}.get(service)
        persistent = None if not expected else any(
            mount.get('Destination') == expected and mount.get('Type') in ('volume', 'bind')
            for mount in mounts)
        summaries.append({'service': service, 'running': bool(state.get('Running')),
                          'health': health, 'persistent_mount_present': persistent,
                          'passed': bool(state.get('Running')) and health not in ('unhealthy', 'starting')
                          and persistent is not False})
    missing = sorted(SERVICES - found)
    return {'passed': not missing and all(item['passed'] for item in summaries),
            'services': sorted(summaries, key=lambda item: item['service']), 'missing_services': missing,
            'restart_persistence': 'not_tested; no containers restarted',
            'note': 'Mount presence does not verify backups, stored content, or shared-volume identity.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True, help='Protected HTTPS station origin')
    parser.add_argument('--workspace', help='Existing LibreTime checkout on the actual Docker host')
    args = parser.parse_args()
    try:
        report = {'https': check_http(args.url)}
    except ValueError as error:
        parser.error(str(error))
    if args.workspace:
        try:
            report['host'] = check_host(args.workspace)
        except (OSError, RuntimeError, ValueError, KeyError, IndexError, subprocess.SubprocessError) as error:
            report['host'] = {'passed': False, 'error_type': type(error).__name__}
    report['passed'] = all(item['passed'] for item in report['https'].values())
    if args.workspace:
        report['passed'] = report['passed'] and report['host']['passed']
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
