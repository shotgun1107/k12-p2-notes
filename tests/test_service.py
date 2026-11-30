import json
import unittest
from http import HTTPStatus
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread
from unittest.mock import patch

from server import NotesHandler


class NotesServiceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), NotesHandler)
        cls.addClassCleanup(httpd.server_close)
        worker = Thread(target=httpd.serve_forever)
        worker.start()
        cls.addClassCleanup(worker.join)
        cls.addClassCleanup(httpd.shutdown)
        cls.address = httpd.server_address

    def request(self, method, path):
        connection = HTTPConnection(*self.address, timeout=3)
        try:
            connection.request(method, path)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_static_page_and_stylesheet(self):
        status, headers, body = self.request("GET", "/")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(headers["Content-Type"], "text/html; charset=utf-8")
        self.assertIn("골목 관찰 노트", body.decode("utf-8"))
        self.assertIn(b'href="/style.css"', body)

        status, headers, body = self.request("GET", "/style.css")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(headers["Content-Type"], "text/css; charset=utf-8")
        self.assertIn(b".notebook", body)

    def test_health_and_full_commit(self):
        status, headers, body = self.request("GET", "/healthz")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(headers["Content-Type"], "application/json")
        self.assertEqual(json.loads(body), {"ok": True})

        commit = "0123456789abcdef0123456789abcdef01234567"
        with patch.dict("os.environ", {"K12_COMMIT": commit}):
            status, headers, body = self.request("GET", "/version")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(headers["Content-Type"], "application/json")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(json.loads(body), {"version": commit})

    def test_head_and_unknown_route(self):
        status, headers, body = self.request("HEAD", "/")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertGreater(int(headers["Content-Length"]), 0)
        self.assertEqual(body, b"")

        status, _, _ = self.request("GET", "/server.py")
        self.assertEqual(status, HTTPStatus.NOT_FOUND)
