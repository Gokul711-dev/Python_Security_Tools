#!/usr/bin/env python3
"""
Fast Multi-threaded TCP Port Scanner
Scans all 65,535 ports in under 60 seconds with banner grabbing
Usage: python3 fast_scan.py <target> [--threads N] [--timeout F] [--banners]
"""

import socket
import sys
import argparse
import threading
from datetime import datetime
from queue import Queue

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def grab_banner(host, port, timeout=2):
    """Attempt to grab service banner from open port."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))
        # Send generic probe
        sock.send(b"HEAD / HTTP/1.0\r\n\r\n")
        banner = sock.recv(256).decode().strip().replace('\n', ' ')[:100]
        sock.close()
        return banner if banner else "No banner"
    except:
        return "Banner grab failed"

def scan_port(host, port, timeout, grab_banners, open_ports, results_lock):
    """Attempt to connect to a single port."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        if result == 0:
            banner = ""
            if grab_banners:
                banner = grab_banner(host, port, timeout)
            with results_lock:
                open_ports.append((port, banner))
            status = f"{GREEN}[+] Port {port} OPEN{RESET}"
            if banner:
                status += f" - {banner}"
            print(status)
        sock.close()
    except Exception:
        pass

def worker(host, timeout, grab_banners, open_ports, results_lock):
    """Worker thread to process ports from queue."""
    while not port_queue.empty():
        try:
            port = port_queue.get_nowait()
        except:
            break
        scan_port(host, port, timeout, grab_banners, open_ports, results_lock)
        port_queue.task_done()

def main():
    parser = argparse.ArgumentParser(description="Fast Multi-threaded TCP Port Scanner")
    parser.add_argument("target", help="Target IP address or hostname")
    parser.add_argument("-t", "--threads", type=int, default=500, 
                        help="Number of threads (default: 500)")
    parser.add_argument("-T", "--timeout", type=float, default=0.5,
                        help="Connection timeout in seconds (default: 0.5)")
    parser.add_argument("-b", "--banners", action="store_true",
                        help="Enable banner grabbing (slower)")
    parser.add_argument("-p", "--ports", default="1-65535",
                        help="Port range (default: 1-65535, format: 1-1000 or 22,80,443)")
    
    args = parser.parse_args()
    
    # Parse port range
    ports_to_scan = []
    if '-' in args.ports:
        start, end = map(int, args.ports.split('-'))
        ports_to_scan = range(start, end + 1)
    elif ',' in args.ports:
        ports_to_scan = [int(p) for p in args.ports.split(',')]
    else:
        ports_to_scan = [int(args.ports)]
    
    total_ports = len(ports_to_scan)
    print(f"{BLUE}[*] Scanning {args.target} ({total_ports} ports){RESET}")
    print(f"{BLUE}[*] Threads: {args.threads} | Timeout: {args.timeout}s | Banner grab: {args.banners}{RESET}")
    print(f"{BLUE}[*] Started at: {datetime.now()}{RESET}\n")
    
    # Resolve hostname
    try:
        target_ip = socket.gethostbyname(args.target)
        print(f"{BLUE}[*] Resolved to: {target_ip}{RESET}\n")
    except:
        target_ip = args.target
    
    # Prepare queue
    global port_queue
    port_queue = Queue()
    for port in ports_to_scan:
        port_queue.put(port)
    
    open_ports = []
    results_lock = threading.Lock()
    
    # Start threads
    threads = []
    for _ in range(min(args.threads, total_ports)):
        t = threading.Thread(target=worker, args=(target_ip, args.timeout, args.banners, open_ports, results_lock))
        t.start()
        threads.append(t)
    
    # Wait for completion
    for t in threads:
        t.join()
    
    # Summary
    print(f"\n{BLUE}[*] Completed at: {datetime.now()}{RESET}")
    print(f"{GREEN}[+] Scan finished. {len(open_ports)} open ports found.{RESET}")
    
    if open_ports:
        print(f"\n{YELLOW}=== OPEN PORTS SUMMARY ==={RESET}")
        for port, banner in sorted(open_ports, key=lambda x: x[0]):
            if banner:
                print(f"  {port}/tcp - {banner}")
            else:
                print(f"  {port}/tcp")
    
if __name__ == "__main__":
    port_queue = Queue()
    main()