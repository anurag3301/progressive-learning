"""net08: Socket options that matter. All output is real: demo/run.sh on a small VPS
(Ubuntu 24.04, kernel 6.8.0-31, gcc 13.3, 2 vCPU Xeon E5-2680 v4), saved in demo/out.txt.
Option semantics from man7.org socket(7), tcp(7) and listen(2); Nagle's algorithm is
RFC 896; delayed ACK in RFC 1122 / RFC 9293. The 40 ms delayed-ACK minimum is
TCP_DELACK_MIN (HZ/25) in include/net/tcp.h, and the 60 s TIME_WAIT is TCP_TIMEWAIT_LEN
there (recalled, consistent with the measured ~41 ms). That Linux acks the first segments
of a connection at once ("quick ack" mode) is recalled and phrased as the likely reason.
Go enabling TCP_NODELAY by default is recalled. SO_RCVBUF locking the size
(SOCK_RCVBUF_LOCK, so receive auto-tuning skips the socket) is recalled from the kernel
source; tcp(7) does not say it."""

SCENES = [
    ("intro", [
        "Last time in the networking track we looked at IP multicast. Today: the socket options that actually change how your program behaves.",
        "We start with a bug that costs exactly forty milliseconds per request, caused by two TCP features that are each perfectly reasonable on their own.",
        "Then the socket buffer sizes, and why the kernel never gives you the number you asked for.",
        "Then the classic restart error, address already in use, and the real difference between SO_REUSEADDR and SO_REUSEPORT.",
        "And finally keepalive, and the handful of system wide settings worth knowing.",
        "Every number comes from small C programs run on a small VPS, with Linux 6.8.",
    ]),
    ("api", [
        "All of these are set with one system call, setsockopt, and read back with getsockopt.",
        "It takes the socket, a level, an option name, and a pointer to the value with its size.",
        "The level says which layer of the stack owns the option. SOL_SOCKET is the generic socket layer: buffers, reuse, keepalive.",
        "IPPROTO_TCP is TCP itself: TCP_NODELAY, and the keepalive timers.",
        "One habit worth having: after setting an option, read it back with getsockopt. As we will see, the kernel sometimes changes your value.",
    ]),
    ("nagle", [
        "First, Nagle's algorithm, from RFC 896, written in 1984.",
        "The problem it solved: a terminal session sends one keystroke per packet. One byte of data, forty bytes of headers.",
        "Nagle's rule: if some data you sent has not been acknowledged yet, do not send another small segment. Hold the new bytes, and send them together when the acknowledgment arrives.",
        "Full sized segments always go out. Only small ones wait, and only while something is still in flight.",
        "On Linux it is on by default for every TCP socket. Our program will print TCP_NODELAY zero for a new socket.",
    ]),
    ("delack", [
        "The second feature lives on the receiving side: delayed acknowledgments.",
        "Instead of acknowledging every segment at once, the receiver waits a little, hoping it can piggyback the ACK on a reply, or acknowledge two segments with one packet.",
        "TCP's standards allow this delay, with an upper bound of half a second. Linux uses a minimum of forty milliseconds.",
        "Now combine them. The sender holds its second small write until the first is acknowledged.",
        "The receiver holds the acknowledgment, because it has no reply to send yet. It is still waiting for the rest of the request.",
        "Both sides wait, until the delayed ACK timer fires. That pattern is called write, write, read, and it is the classic way to hit this.",
    ]),
    ("code", [
        "Here is the test program, nodelay dot c.",
        "It listens on loopback, on a port the kernel picks, and forks a server that reads a twenty byte request and answers one byte.",
        "The client sends each request as two writes: a ten byte header, then a ten byte body. Then it waits for the reply.",
        "With the argument nodelay, the client first sets TCP_NODELAY to one, which turns Nagle off for that socket.",
        "With the argument writev, Nagle stays on, but header and body go out in one writev call. It times twenty round trips in each mode.",
    ]),
    ("run_nagle", [
        "Here is the default mode, with Nagle on.",
        "Round zero takes a fraction of a millisecond. Nothing was in flight, so both writes went out immediately.",
        "Every round after that takes about forty one milliseconds. On loopback, where a round trip should take microseconds.",
        "The average over twenty rounds is thirty nine milliseconds. That is at most twenty five requests per second, on one connection, on an idle machine.",
        "Why is the first round fast? Most likely because Linux acknowledges the first segments of a new connection immediately, in what it calls quick ack mode. After that, delayed ACKs kick in.",
    ]),
    ("timeline", [
        "Let us draw round one on a timeline.",
        "The client writes the header. Nothing is unacknowledged, so the segment leaves at once.",
        "The client writes the body. The header is not acknowledged yet, so Nagle holds the body back.",
        "The server reads ten bytes, but it wants twenty. It has nothing to reply, so it delays its ACK.",
        "Forty milliseconds later, the delayed ACK timer fires, and the ACK goes out.",
        "Now the client may send the body. The server gets all twenty bytes and replies at once. Total: just over forty milliseconds.",
    ]),
    ("strace", [
        "strace shows the same thing from inside the client, with minus capital T printing the time spent in each call.",
        "Both writes return in microseconds. A write only copies into the socket buffer; Nagle decides later when the bytes leave.",
        "The cost shows up in the read that waits for the reply: zero point zero four seconds, in the second and third rounds.",
        "The first round's read returns at once, just like in the timing run.",
        "This is why the bug is hard to spot in a profiler. No function is slow. The program is just waiting for a timer in the kernel.",
    ]),
    ("fixes", [
        "Now the two fixes.",
        "With TCP_NODELAY set, the average falls to ninety eight microseconds. Four hundred times faster.",
        "With Nagle left on, but the request sent in one writev call, the average is forty microseconds. Even faster.",
        "writev wins because the request leaves as one segment from one system call. No small segment ever waits, so Nagle never gets involved.",
        "So the first fix is to build the whole message, and write it once: writev, or your own buffer.",
        "There is also TCP_CORK on Linux, which holds partial segments until you uncork. Useful for a header followed by sendfile.",
    ]),
    ("when_nodelay", [
        "When should you set TCP_NODELAY anyway?",
        "When latency matters more than packet count, and messages are small: remote procedure calls, interactive protocols, games, trading.",
        "Many runtimes set it for you. Go's net package, for example, turns Nagle off on every TCP connection by default.",
        "The cost: if your code really does many tiny writes, every one becomes its own packet, with forty bytes of headers each.",
        "So the best combination is TCP_NODELAY plus your own buffering. You decide when a message is complete, not a timer.",
    ]),
    ("buffers", [
        "Next, the socket buffers. Each TCP socket has a send buffer and a receive buffer in the kernel.",
        "A new socket on this machine starts with a receive buffer of a hundred thirty one thousand bytes, and a send buffer of sixteen thousand.",
        "Ask for a thousand bytes of receive buffer, and you get two thousand three hundred and four. There is a minimum.",
        "Ask for sixty five thousand five hundred thirty six, and you get exactly double: a hundred thirty one thousand and seventy two. The socket man page says the kernel doubles the value to leave room for its bookkeeping.",
        "Ask for a million, and you get four hundred twenty five thousand nine hundred eighty four. That is the limit, rmem max, two hundred twelve thousand nine hundred ninety two, doubled.",
        "So setsockopt with SO_RCVBUF is a request, not a command. Always read the value back.",
    ]),
    ("autotune", [
        "Where do the defaults come from? For TCP, from the sysctl tcp_rmem, which holds three numbers: minimum, default and maximum.",
        "The default, a hundred thirty one thousand and seventy two, is exactly what our new socket got.",
        "The maximum here is about four point four megabytes. Linux grows the receive buffer up to that on its own, as the connection shows it needs more. This is called auto tuning.",
        "And here is the common mistake. In the kernel, setting SO_RCVBUF marks the size as locked by the user, and auto tuning then leaves that socket alone.",
        "On top of that, your value is capped by rmem max, only about two hundred kilobytes here. So a hand tuned buffer can be much smaller than what auto tuning would have reached.",
        "How much do you need? Roughly the bandwidth times the round trip time. One gigabit per second with a hundred milliseconds of delay needs twelve and a half megabytes in flight.",
        "Unless you have measured a problem, leave TCP buffer sizes to the kernel.",
    ]),
    ("restart", [
        "Now the error everyone has seen: a server restarts, and bind fails with address already in use.",
        "Remember TIME_WAIT from the TCP video. The side that closes a connection first keeps it in TIME_WAIT for a while, so late packets of the old connection cannot confuse a new one.",
        "If the server closes first, the server's port has a TIME_WAIT entry. Our program reproduces that: the first server accepts a connection, closes it first, and exits.",
        "ss shows the leftover connection, in state time wait, on the server's port.",
        "The restarted server tries to listen on the same port. Without options: address already in use.",
        "And here is the surprise: with SO_REUSEADDR on the new socket, it still fails.",
    ]),
    ("restart2", [
        "The reason: the TIME_WAIT entry remembers the options of the socket it came from. The socket man page says it plainly: the option must be set in both the earlier and the later program.",
        "So we run the same experiment, but this time the first server also sets SO_REUSEADDR.",
        "Again the restarted server fails without the option.",
        "But with SO_REUSEADDR, it now listens fine, right next to the old TIME_WAIT connection.",
        "The lesson: every server should set SO_REUSEADDR on its listening socket, before bind, every time it starts. Not just after the first failure.",
        "It is safe. It does not let two servers listen on the same port. It only stops TIME_WAIT leftovers from blocking the restart.",
    ]),
    ("reuseport", [
        "SO_REUSEPORT is a different thing. It lets several sockets listen on the same port at the same time.",
        "Without options, the second listener on a port fails, as expected.",
        "When both sockets set SO_REUSEPORT, both listen calls succeed.",
        "The kernel then spreads incoming connections across the listeners. The idea is one listening socket per worker thread or process, without them fighting over one accept queue.",
        "The man page adds a safety rule: all the sockets must belong to processes with the same effective user ID, so another user cannot steal your port.",
        "SO_REUSEPORT has been in Linux since version three point nine. Web servers such as nginx offer it as an option.",
    ]),
    ("keepalive", [
        "Next, keepalive. A TCP connection with no traffic sends no packets at all. If the peer vanishes, say its cable is pulled, you never find out.",
        "SO_KEEPALIVE makes the kernel probe an idle connection. It is off by default: our program prints zero.",
        "Turn it on, and the timers come from sysctls: seven thousand two hundred seconds of idle time, then probes every seventy five seconds, nine of them.",
        "That is more than two hours before a dead peer is noticed. Far too slow for most programs.",
        "TCP_KEEPIDLE, TCP_KEEPINTVL and TCP_KEEPCNT tune it per socket. Here, thirty seconds idle, probes every five seconds, three probes: a dead peer is found in about forty five seconds.",
        "Two more tools for the same job: TCP_USER_TIMEOUT limits how long sent data may stay unacknowledged, and many protocols simply send their own heartbeat messages.",
    ]),
    ("sysctls", [
        "Finally, a few system wide settings, read straight from slash proc slash sys slash net.",
        "somaxconn, four thousand ninety six here, caps the backlog you pass to listen. A bigger backlog is silently cut to this value.",
        "tcp max syn backlog, a hundred twenty eight here, limits connections that are still in the middle of the handshake.",
        "ip local port range, thirty two thousand seven hundred sixty eight to sixty thousand nine hundred ninety nine. That is about twenty eight thousand ephemeral ports for outgoing connections to one destination address and port.",
        "And a common mix up: tcp fin timeout, sixty seconds, is not the length of TIME_WAIT. It limits the FIN WAIT 2 state, waiting for the peer to close. TIME_WAIT itself is fixed at sixty seconds in the kernel.",
        "Change these only with a measured reason, and with sysctl, so the change is recorded in one place.",
    ]),
    ("mistakes", [
        "Let us collect the common mistakes.",
        "Writing one message in several small writes, then waiting for a reply. Build the message and send it once, or set TCP_NODELAY, or both.",
        "Setting SO_RCVBUF or SO_SNDBUF by habit. It disables auto tuning and is capped by rmem max.",
        "Adding SO_REUSEADDR only to the restarted server. It must be set on every listening socket, before bind.",
        "Confusing SO_REUSEADDR with SO_REUSEPORT. One survives TIME_WAIT, the other shares a port between listeners.",
        "And trusting keepalive with its defaults to detect a dead peer. Two hours is too long. Tune it, or send heartbeats.",
    ]),
    ("recap", [
        "Let us recap.",
        "setsockopt sets an option at a level, socket or TCP. Read it back, because the kernel may adjust it.",
        "Nagle plus delayed ACK turned a write, write, read pattern into forty one milliseconds per request. One writev brought it to forty microseconds, TCP_NODELAY to under a hundred.",
        "Buffer sizes are doubled and capped, and setting them disables auto tuning.",
        "SO_REUSEADDR lets a server restart over TIME_WAIT, if every listening socket sets it. SO_REUSEPORT shares one port among several listeners.",
        "Keepalive is off by default, and its defaults take over two hours.",
        "Next in the networking track: zero copy I O, with sendfile, splice and MSG_ZEROCOPY.",
    ]),
]
