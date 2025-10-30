import requests

def query_vector(expr: str, base: str='http://localhost:9090'):
    try:
        r = requests.get(f'{base}/api/v1/query', params={'query': expr}, timeout=2.0)
        return r.json()
    except Exception as e:
        return {'error': str(e)}
