# raw.py: send exact bytes to the server and show exactly what comes back (net05).
# usage: python3 raw.py <port> get|split|pipeline|close|post|chunked|files|errors|slow
import socket
import sys
import time

PORT, CASE = int(sys.argv[1]), sys.argv[2]
HOST = b"Host: localhost\r\n"


def talk(pieces, gap=0.1, wait=0.3):
    """Send the pieces with a pause between them; return (reply, server closed?)."""
    s = socket.create_connection(("127.0.0.1", PORT))
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    s.settimeout(wait)
    got, closed = b"", False
    try:
        for i, p in enumerate(pieces):
            if i:
                time.sleep(gap)
            s.sendall(p)
        while not closed:
            d = s.recv(65536)
            got += d
            closed = d == b""
    except socket.timeout:
        pass
    except (ConnectionResetError, BrokenPipeError):
        closed = True
    return got, closed


def show(*pieces):
    for p in pieces:
        print("> " + ascii(p.decode("latin-1")).strip("'"))
    got, closed = talk(pieces)
    for line in got.decode("latin-1").split("\r\n"):
        print("< " + line.replace("\n", "\\n"))
    print("* server closed the connection" if closed else "* connection still open")


def status(label, req):
    got, closed = talk([req])
    line = got.split(b"\r\n")[0].decode()[9:] or "(no reply)"
    print(f"{label:<32} {line:<36} {'closed' if closed else 'open'}")


def get(path, extra=b""):
    return b"GET " + path + b" HTTP/1.1\r\n" + HOST + extra + b"\r\n"


POST = b"POST /echo HTTP/1.1\r\n" + HOST
if CASE == "get":
    show(get(b"/hello"))
elif CASE == "split":
    show(b"GET /hel", b"lo HTTP/1.1\r\nHost: loc", b"alhost\r\n\r\n")
elif CASE == "pipeline":
    show(get(b"/hello") + get(b"/files/note.txt"))
elif CASE == "close":
    show(get(b"/hello", b"Connection: close\r\n"))
elif CASE == "post":
    show(POST + b"Content-Length: 11\r\n\r\n", b"hello ", b"world")
elif CASE == "chunked":
    show(POST + b"Transfer-Encoding: chunked\r\n\r\n", b"6\r\nhello \r\n", b"5\r\nworld\r\n", b"0\r\n\r\n")
elif CASE == "files":
    for path in ("note.txt", "n%6Fte.txt", "../server.cpp", "%2e%2e/server.cpp", "missing.txt"):
        status("/files/" + path, get(b"/files/" + path.encode()))
elif CASE == "errors":
    line = b"GET /hello HTTP/1.1\r\n"
    status("no Host header", line + b"\r\n")
    status("two Host headers", line + HOST + HOST + b"\r\n")
    status("space before the colon", line + b"Host : localhost\r\n\r\n")
    status("folded header line", get(b"/hello", b"X-A: 1\r\n  2\r\n"))
    status("HTTP/2.0 in the request line", b"GET /hello HTTP/2.0\r\n" + HOST + b"\r\n")
    status("9000-byte header", get(b"/hello", b"X-Big: " + b"a" * 9000 + b"\r\n"))
    status("Content-Length: -1", POST + b"Content-Length: -1\r\n\r\n")
    status("Content-Length: 5000000", POST + b"Content-Length: 5000000\r\n\r\n")
    status("two Content-Lengths, 5 and 6", POST + b"Content-Length: 5\r\nContent-Length: 6\r\n\r\nhello")
    status("Content-Length and chunked", POST + b"Content-Length: 5\r\nTransfer-Encoding: chunked\r\n\r\n0\r\n\r\n")
    status("method BREW", b"BREW /hello HTTP/1.1\r\n" + HOST + b"\r\n")
    status("GET on /echo (POST only)", get(b"/echo"))
elif CASE == "slow":
    s = socket.create_connection(("127.0.0.1", PORT))
    s.sendall(b"GET /hello HTTP/1.1\r\n")
    t = time.time()
    try:
        while time.time() - t < 20:
            time.sleep(0.5)
            s.sendall(b"X-Drip: 1\r\n")              # never sends the empty line
        print("still connected after 20 s")
    except OSError as e:
        print(f"one header line every 0.5 s: cut off after {time.time() - t:.1f} s ({type(e).__name__})")
