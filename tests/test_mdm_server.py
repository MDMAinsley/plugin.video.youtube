import ast
from pathlib import Path
import socket
import socketserver
import threading
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]

def server_class():
    source=(ROOT/'resources/lib/youtube_plugin/kodion/network/http_server.py').read_text(encoding='utf-8')
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.ClassDef) and n.name=='HTTPServer')
    scope=dict(socket=socket,TCPServer=socketserver.TCPServer,ThreadingMixIn=socketserver.ThreadingMixIn)
    exec(compile(ast.Module(body=[node],type_ignores=[]),'http_server.py','exec'),scope)
    return scope['HTTPServer']

class Handler:
    _close_all=False
    timeout=1

class ServerCleanupTests(unittest.TestCase):
    def test_shutdown_releases_listener_without_worker_threads(self):
        cls=server_class()
        for _ in range(30):
            server=cls(('127.0.0.1',0),Handler)
            port=server.server_address[1]
            server.server_close()
            self.assertEqual(server.socket.fileno(),-1)
            with cls(('127.0.0.1',port),Handler) as replacement:
                self.assertFalse(replacement.allow_reuse_port)

    def test_shutdown_closes_listener_before_handler_cleanup(self):
        cls=server_class()
        server=cls(('127.0.0.1',0),Handler)
        closed=[]
        class ActiveHandler:
            def finish(self):
                closed.append(server.socket.fileno()==-1)
        cls._handlers=[ActiveHandler()]
        server.server_close()
        self.assertEqual(closed,[True])
        self.assertEqual(cls._handlers,[])
        self.assertTrue(Handler._close_all)

    def test_shutdown_closes_active_worker_request(self):
        cls=server_class()
        server=cls(('127.0.0.1',0),Handler)
        local,peer=socket.socketpair()
        finished=threading.Event()
        def worker(request):
            try:
                request.recv(1)
            except OSError:
                pass
            finally:
                finished.set()
        thread=threading.Thread(target=worker,args=(local,))
        class Threads:
            def pop_all(self):
                return [thread]
        server._threads=Threads()
        thread.start()
        try:
            server.server_close()
            self.assertTrue(finished.wait(2))
            self.assertFalse(thread.is_alive())
            self.assertEqual(local.fileno(),-1)
            self.assertEqual(server.socket.fileno(),-1)
        finally:
            peer.close()
            local.close()
            thread.join(2)

    def test_package_identity_and_license(self):
        addon=ET.parse(ROOT/'addon.xml').getroot()
        self.assertEqual(addon.get('id'),'plugin.video.youtube')
        self.assertEqual(addon.get('version'),'7.4.4a+mdm.2')
        self.assertIn('MDM Patched',addon.get('name'))
        self.assertTrue((ROOT/'LICENSES/GPL-2.0-only').is_file())
        self.assertEqual(addon.findtext('./extension[@point="xbmc.addon.metadata"]/source'),'https://github.com/MDMAinsley/plugin.video.youtube')

if __name__=='__main__':
    unittest.main()
