#!/usr/bin/env python3
"""
Hash Identifier with Hashcat Command Generator
Detects hash type from input and suggests hashcat mode
Supports: MD5, SHA-1, SHA-256, SHA-512, NTLM, bcrypt, and more
Usage: python3 hash_identify.py <hash>
"""

import re
import sys
import argparse

# Hash patterns: (regex pattern, hashcat_mode, name)
HASH_PATTERNS = [
    (re.compile(r'^[a-f0-9]{32}$', re.I), 0, "MD5"),
    (re.compile(r'^[a-f0-9]{40}$', re.I), 100, "SHA-1"),
    (re.compile(r'^[a-f0-9]{64}$', re.I), 1400, "SHA-256"),
    (re.compile(r'^[a-f0-9]{128}$', re.I), 1700, "SHA-512"),
    (re.compile(r'^[0-9a-f]{32}:[0-9a-f]{32}$', re.I), 0, "MD5(MD5)"),
    (re.compile(r'^\$2[aby]\$[0-9]{2}\$[./A-Za-z0-9]{53}$'), 3200, "bcrypt"),
    (re.compile(r'^\$6\$[./A-Za-z0-9]{0,16}\$[./A-Za-z0-9]{86}$'), 1800, "SHA-512crypt"),
    (re.compile(r'^\$5\$[./A-Za-z0-9]{0,16}\$[./A-Za-z0-9]{43}$'), 7400, "SHA-256crypt"),
    (re.compile(r'^\$1\$[./A-Za-z0-9]{0,8}\$[./A-Za-z0-9]{22}$'), 500, "MD5crypt"),
    (re.compile(r'^[0-9a-f]{32}:[0-9a-f]{32}$', re.I), 0, "MD5(MD5)"),
    (re.compile(r'^[a-f0-9]{32}:[a-f0-9]{32}:[a-f0-9]{32}$', re.I), 0, "MD5(MD5(MD5))"),
    # NTLM (32 hex chars, but often uppercase; distinct from MD5 by context - pattern same)
    (re.compile(r'^[A-F0-9]{32}$'), 1000, "NTLM (likely)"),
    (re.compile(r'^[a-f0-9]{16}$', re.I), 0, "MySQL < 4.1 (16 chars)"),
    (re.compile(r'^[a-f0-9]{41}$', re.I), 0, "MySQL 5+ (41 chars)"),
    (re.compile(r'^[a-f0-9]{40}:[a-f0-9]{32}$', re.I), 0, "LM:NTLM"),
    (re.compile(r'^[a-zA-Z0-9+/]{43}==$'), 0, "SHA-1 Base64"),
    (re.compile(r'^[a-zA-Z0-9+/]{88}==$'), 0, "SHA-512 Base64"),
    (re.compile(r'^\$2y\$'), 3200, "bcrypt ($2y$)"),
]

def identify_hash(hash_string):
    """Identify possible hash types based on pattern matching."""
    hash_string = hash_string.strip()
    candidates = []
    
    for pattern, mode, name in HASH_PATTERNS:
        if pattern.match(hash_string):
            candidates.append((name, mode))
    
    # Remove duplicates
    seen = set()
    unique = []
    for name, mode in candidates:
        if name not in seen:
            seen.add(name)
            unique.append((name, mode))
    
    return unique

def generate_hashcat_command(hash_string, mode, wordlist="/usr/share/wordlists/rockyou.txt"):
    """Generate hashcat command for cracking."""
    return f"hashcat -m {mode} -a 0 -o cracked.txt {hash_string} {wordlist}"

def main():
    parser = argparse.ArgumentParser(description="Hash Identifier + Hashcat Command Generator")
    parser.add_argument("hash", nargs="?", help="Hash string to identify")
    parser.add_argument("-f", "--file", help="File containing hashes (one per line)")
    parser.add_argument("-w", "--wordlist", default="/usr/share/wordlists/rockyou.txt", 
                        help="Path to wordlist (default: rockyou.txt)")
    parser.add_argument("-m", "--mode", type=int, help="Force specific hashcat mode (skip detection)")
    
    args = parser.parse_args()
    
    hashes = []
    if args.file:
        try:
            with open(args.file, 'r') as f:
                hashes = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print(f"[!] File not found: {args.file}")
            sys.exit(1)
    elif args.hash:
        hashes = [args.hash]
    else:
        parser.print_help()
        sys.exit(1)
    
    print("=" * 60)
    print("HASH IDENTIFIER & HASHCAT COMMAND GENERATOR")
    print("=" * 60)
    
    for h in hashes:
        print(f"\n[+] Hash: {h[:64]}{'...' if len(h) > 64 else ''}")
        
        if args.mode:
            print(f"[*] Forced mode: {args.mode}")
            cmd = generate_hashcat_command(h, args.mode, args.wordlist)
            print(f"[*] hashcat command:\n    {cmd}")
        else:
            candidates = identify_hash(h)
            if candidates:
                print("[?] Possible hash types:")
                for name, mode in candidates:
                    if mode:
                        print(f"    - {name} (hashcat mode {mode})")
                        cmd = generate_hashcat_command(h, mode, args.wordlist)
                        print(f"      Command: {cmd}")
                    else:
                        print(f"    - {name} (hashcat mode unknown)")
            else:
                print("[!] Unknown hash type. Could be:")
                print("    - MD4, SHA-224, SHA-384, SHA3 variants")
                print("    - Custom or encoded hash")
                print("    - Try using hashid or hash-identifier tools for deeper analysis.")
    
    print("\n" + "=" * 60)
    print("Tips:")
    print("  - Install hashcat: sudo apt install hashcat")
    print("  - Use -m 0 for MD5, -m 100 for SHA1, -m 1400 for SHA256")
    print("  - For NTLM, use -m 1000")
    print("  - For bcrypt ($2a$), use -m 3200")
    print("=" * 60)

if __name__ == "__main__":
    main()