"""Check experiment visibility using an explicitly unauthenticated GraphQL request."""
import json
from pathlib import Path
import requests

query = '''query {
 project(name: "gdpc-reproduction", entityName: "datamining-gdpc") {
  name
  exp01: run(name: "sp9lco5c") { name state }
  exp02: run(name: "1m49rggo") { name state }
  exp03: run(name: "ysv6ckc4") { name state }
  exp04: run(name: "fhwu0vjq") { name state }
 }
}'''
session = requests.Session()
session.trust_env = False
response = session.post('https://api.wandb.ai/graphql', json={'query': query}, timeout=40)
data = response.json()
result = {'anonymous_request': True, 'http_status': response.status_code,
          'project_visible': bool(data.get('data', {}).get('project')),
          'data': data.get('data'), 'errors': data.get('errors')}
Path('results/colab/public_access.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
