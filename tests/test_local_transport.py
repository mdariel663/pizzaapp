import unittest

from client.local_transport import LocalTransport

class TestLocalTransport(unittest.TestCase):
    def setUp(self):
        self.transport = LocalTransport()

    def test_send_data(self):
        # Test sending data
        result = self.transport.send_data({'key': 'value'})
        self.assertTrue(result)

    def test_receive_data(self):
        # Test receiving data
        data = self.transport.receive_data()
        self.assertIsNotNone(data)

if __name__ == '__main__':
    unittest.main()