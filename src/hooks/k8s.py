import os, json
from typing import Dict, Any

def scale_deployment(name: str, replicas: int, namespace: str='default', dry: bool=True):
    if dry or os.environ.get('INTEGRATION_MODE','dry')!='live':
        return {'status':'dry-run', 'deployment': name, 'replicas': replicas}
    # Live path: requires ~/.kube/config and RBAC permissions.
    from kubernetes import client, config
    config.load_kube_config()
    api = client.AppsV1Api()
    body = {'spec': {'replicas': replicas}}
    resp = api.patch_namespaced_deployment_scale(name=name, namespace=namespace, body=body)
    return {'status':'ok', 'raw': str(resp)}
