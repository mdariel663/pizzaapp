import time
from modules.rpc_server import RPCServer
from modules.rpc_client import RPCClient


def start_server_in_thread(db_path):
    server = RPCServer(db_path, host='127.0.0.1', port=6001)
    t = server.start()
    return server, t


def test_add_unit_and_product(tmp_path):
    db_path = ':memory:'
    server, t = start_server_in_thread(db_path)
    # give server a moment to start
    time.sleep(0.1)

    rpc = RPCClient(host='127.0.0.1', port=6001)

    # Add a unit
    uid = rpc.call('unit.add', {'name': 'test_u', 'active': 1})
    assert uid is not None

    units = rpc.call('unit.get_active_unit_names')
    assert 'test_u' in units

    # Add a product using that unit
    pid = rpc.call('product.add', {'name': 'prod_test', 'quantity': 5, 'unit': 'test_u', 'cost_per_unit': 1.2, 'sellable': 0})
    assert pid is not None

    prod = rpc.call('product.get_by_name', {'name': 'prod_test'})
    assert prod is not None
    assert prod[1] == 'prod_test'

    server.stop()