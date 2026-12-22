"""Generate local-only evaluation secrets and configuration without printing them."""
import json, os, pathlib, secrets
root = pathlib.Path(__file__).resolve().parent
private = root / 'private'
private.mkdir(mode=0o700, exist_ok=True)
env = root / '.env'
if env.exists():
    values = dict(line.split('=', 1) for line in env.read_text().splitlines() if '=' in line)
else:
    values = {name: secrets.token_hex(24) for name in ['POSTGRES_PASSWORD', 'RABBITMQ_DEFAULT_PASS', 'ICECAST_SOURCE_PASSWORD', 'ICECAST_ADMIN_PASSWORD', 'ICECAST_RELAY_PASSWORD', 'LIBRETIME_API_KEY', 'LIBRETIME_SECRET_KEY', 'DEMO_ADMIN_PASSWORD']}
    env.write_text(''.join(f'{k}={v}\n' for k, v in values.items()))
    env.chmod(0o600)
url = os.environ.get('LIBRETIME_PUBLIC_URL', 'http://localhost:18080')
config = {
 'general': {'public_url': url, 'api_key': values['LIBRETIME_API_KEY'], 'secret_key': values['LIBRETIME_SECRET_KEY'], 'timezone': 'UTC'},
 'database': {'host': 'postgres', 'name': 'libretime', 'user': 'libretime', 'password': values['POSTGRES_PASSWORD']},
 'rabbitmq': {'host': 'rabbitmq', 'vhost': '/libretime', 'user': 'libretime', 'password': values['RABBITMQ_DEFAULT_PASS']},
 'storage': {'path': '/srv/libretime'},
 'playout': {'liquidsoap_host': 'liquidsoap'},
 'liquidsoap': {'server_listen_address': '0.0.0.0'},
 'stream': {'outputs': {'icecast': [{'enabled': True, 'host': 'icecast', 'port': 8000, 'source_password': values['ICECAST_SOURCE_PASSWORD'], 'admin_password': values['ICECAST_ADMIN_PASSWORD'], 'mount': 'main', 'name': 'Ahmed Radio Lab', 'description': 'LibreTime original application evaluation station', 'audio': {'format': 'mp3', 'bitrate': 128}, 'public_url': os.environ.get('LIBRETIME_STREAM_URL', 'http://localhost:18000/main')}]}}
}
config_path = private / 'config.yml'
config_path.write_text(json.dumps(config, indent=2)+'\n')
# The containers use uid 1000; parent directory restricts host access.
config_path.chmod(0o644)
print('Local configuration generated. Secrets remain in evaluation/.env and evaluation/private/.')
