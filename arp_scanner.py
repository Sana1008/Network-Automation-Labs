from scapy.all import Ether, ARP, srp, conf
import os, sys, socket

# Set these:
interface = sys.argv[1]          # <- change to your real interface name
ip_range  = "192.168.12.1/24" 
ports = range(1, 1025)

     # keep sane for speed
   # <- change to your real subnet

conf.verb = 0  # quieter output

broadcast = "ff:ff:ff:ff:ff:ff"
packet = Ether(dst=broadcast) / ARP(pdst=ip_range)

ans, _ = srp(packet, timeout=2, iface=interface, inter=0.1)

live_hosts = []
for _, rcv in ans:
    ip = rcv.psrc
    mac = rcv.hwsrc
    if ip != "192.168.12.1":
        live_hosts.append(ip)
    print(f"  {ip}  ({mac})")


def scan_ports(ip):
    open_ports = []
    for port in ports:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.2)
            if s.connect_ex((ip, port)) == 0:
                open_ports.append(port)
            s.close()
        except:
            pass
    return open_ports

print("\n[+] Scanning ports on discovered hosts...\n")

for ip in live_hosts:
    open_ports = scan_ports(ip)
    if open_ports:
        print(f"{ip} → OPEN: {open_ports}")
    else:
        print(f"{ip} → No open ports found")
