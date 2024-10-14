from scapy.all import *

request = IP(src="192.168.84.88", dst="8.8.8.8") / UDP(dport=5053) / DNS(qd=DNSQR(qname="google.com"))
send(request, verbose=True)

