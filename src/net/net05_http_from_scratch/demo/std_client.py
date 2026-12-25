# std_client.py: the same server, driven by Python's own http.client (net05).
# Five requests over one connection; http.client parses our responses independently.
import http.client
import sys

c = http.client.HTTPConnection("127.0.0.1", int(sys.argv[1]))
c.connect()
port = c.sock.getsockname()[1]


def go(method, path, body=None, **kw):
    c.request(method, path, body, **kw)
    r = c.getresponse()
    data = r.read()
    same = c.sock is not None and c.sock.getsockname()[1] == port
    print(f"{method:<4} {path:<15} {r.status} {r.reason}  Content-Length {r.getheader('Content-Length'):<7} "
          f"read {len(data):<7} {'same connection' if same else 'NEW connection'}")
    return data


go("GET", "/hello")
go("HEAD", "/files/note.txt")
go("GET", "/files/note.txt")
big = b"x" * 1_000_000
assert go("POST", "/echo", big) == big
pieces = iter([b"a" * 1000] * 300)
assert go("POST", "/echo", pieces, headers={"Transfer-Encoding": "chunked"}, encode_chunked=True) == b"a" * 300_000
print("all bodies matched")
