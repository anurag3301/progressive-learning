#!/bin/sh
# net03: capture the DNS exchange on the wire. NOT run for the video: capturing
# packets needs root (or CAP_NET_RAW), which the VPS user does not have.
# On your own machine, in one terminal:
sudo tcpdump -i any -n -vv -X 'udp port 53'
# or with Wireshark's command-line tool, decoding every field:
#   sudo tshark -i any -f 'udp port 53' -V
# and in another terminal:
#   ./dnsq example.com 1.1.1.1      # straight to a public resolver, so it leaves the host
