import json, threading, unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from suarte_provenance.web import Handler
class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.base=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.thread.join();cls.server.server_close()
    def test_ui_and_review(self):
        page=urlopen(self.base).read().decode()
        self.assertIn("Provenance Lab",page)
        doc=json.load(urlopen(self.base+"/example.json"))
        req=Request(self.base+"/review",data=json.dumps({"document":doc}).encode(),headers={"Content-Type":"application/json"})
        report=json.load(urlopen(req))["report"]
        self.assertEqual(report["comparisons"][0]["verdict"],"possible_same_object")
    def test_bad_request(self):
        req=Request(self.base+"/review",data=b"{}",headers={"Content-Type":"application/json"})
        with self.assertRaises(HTTPError) as ctx:urlopen(req)
        self.assertEqual(ctx.exception.code,400)
    def test_cross_origin(self):
        req=Request(self.base+"/review",data=b"{}",headers={"Content-Type":"application/json","Origin":"https://example.com"})
        with self.assertRaises(HTTPError) as ctx:urlopen(req)
        self.assertEqual(ctx.exception.code,403)
if __name__=="__main__":unittest.main()
