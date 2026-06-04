#!/usr/bin/env python3
"""
Concurrent Subdomain Enumerator
Uses wordlist-based DNS resolution to discover subdomains
Usage: python3 subdomain_enum.py -d example.com -w subdomains.txt [-t 100]
"""

import argparse
import threading
import socket
import sys
from queue import Queue

# Colors
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def resolve_subdomain(subdomain, timeout=2):
    """Resolve subdomain to IP address."""
    try:
        ip = socket.gethostbyname(subdomain)
        return ip
    except socket.gaierror:
        return None

def worker(domain, word_queue, results, lock, timeout):
    """Worker thread to resolve subdomains."""
    while not word_queue.empty():
        try:
            word = word_queue.get_nowait()
        except:
            break
        
        full_sub = f"{word}.{domain}"
        ip = resolve_subdomain(full_sub, timeout)
        if ip:
            with lock:
                results.append((full_sub, ip))
            print(f"{GREEN}[+] Found: {full_sub} -> {ip}{RESET}")
        else:
            # Optional: silent fail or verbose
            pass
        word_queue.task_done()

def main():
    parser = argparse.ArgumentParser(description="Concurrent Subdomain Enumerator")
    parser.add_argument("-d", "--domain", required=True, help="Target domain (e.g., example.com)")
    parser.add_argument("-w", "--wordlist", required=True, help="Path to subdomain wordlist file")
    parser.add_argument("-t", "--threads", type=int, default=50, help="Number of threads (default: 50)")
    parser.add_argument("-T", "--timeout", type=float, default=2, help="DNS resolution timeout (default: 2)")
    parser.add_argument("-o", "--output", help="Output file for results")
    
    args = parser.parse_args()
    
    # Load wordlist
    try:
        with open(args.wordlist, 'r') as f:
            words = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"{RED}[!] Wordlist not found: {args.wordlist}{RESET}")
        sys.exit(1)
    
    print(f"{BLUE}[*] Target domain: {args.domain}{RESET}")
    print(f"{BLUE}[*] Wordlist size: {len(words)}{RESET}")
    print(f"{BLUE}[*] Threads: {args.threads}{RESET}")
    print(f"{BLUE}[*] Started at: {__import__('datetime').datetime.now()}{RESET}\n")
    
    # Prepare queue
    word_queue = Queue()
    for word in words:
        word_queue.put(word)
    
    results = []
    lock = threading.Lock()
    
    # Start threads
    threads = []
    for _ in range(min(args.threads, len(words))):
        t = threading.Thread(target=worker, args=(args.domain, word_queue, results, lock, args.timeout))
        t.start()
        threads.append(t)
    
    # Wait for completion
    for t in threads:
        t.join()
    
    # Summary
    print(f"\n{BLUE}[*] Completed at: {__import__('datetime').datetime.now()}{RESET}")
    print(f"{GREEN}[+] Found {len(results)} subdomains{RESET}")
    
    if results:
        print(f"\n{YELLOW}=== DISCOVERED SUBDOMAINS ==={RESET}")
        for sub, ip in sorted(results):
            print(f"  {sub} -> {ip}")
        
        if args.output:
            with open(args.output, 'w') as f:
                for sub, ip in sorted(results):
                    f.write(f"{sub},{ip}\n")
            print(f"\n{BLUE}[*] Results saved to: {args.output}{RESET}")
    
    if len(results) == 0:
        print(f"{YELLOW}[!] No subdomains found. Try a larger wordlist or adjust timeout.{RESET}")

if __name__ == "__main__":
    main()