import os

def place_vm(flavor: str, network: str='private', dry: bool=True):
    if dry or os.environ.get('INTEGRATION_MODE','dry')!='live':
        return {'status':'dry-run', 'flavor': flavor, 'network': network}
    # Real OpenStack: requires env vars & openstacksdk
    import openstack
    conn = openstack.connect()
    server = conn.create_server(name='frl-node', image='ubuntu-22.04', flavor=flavor, network=network)
    return {'status':'ok', 'server': server.id}
