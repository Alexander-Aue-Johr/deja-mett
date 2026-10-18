"""Release updates must not reuse stale browser modules."""
import functools
import http.client
import tempfile
import threading
import unittest
from pathlib import Path

from start import Handler, bind_server


class ModuleCacheTests(unittest.TestCase):
    def test_conditional_request_returns_updated_module_with_preserved_timestamp(self):
        import os

        with tempfile.TemporaryDirectory() as directory:
            module = Path(directory) / 'model.js'
            module.write_text('export const oldName = 1;')
            timestamp = module.stat().st_mtime_ns
            server = bind_server('127.0.0.1', 0, functools.partial(Handler, directory=directory))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            connection = http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=5)
            try:
                connection.request('GET', '/model.js')
                response = connection.getresponse()
                modified = response.getheader('Last-Modified')
                response.read()
                module.write_text('export const newName = 1;')
                os.utime(module, ns=(timestamp, timestamp))
                connection.request('GET', '/model.js', headers={'If-Modified-Since': modified})
                response = connection.getresponse()
                self.assertEqual(response.status, 200)
                self.assertEqual(response.getheader('Cache-Control'), 'no-store')
                self.assertIn(b'newName', response.read())
            finally:
                connection.close()
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)
