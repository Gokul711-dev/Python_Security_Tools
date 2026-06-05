# **Python_Security_Tools**
# **DISCLAIMER**
Security tools built using python for ethical use only

## **Usage**
---
## **Port Scanner**
### Scan all ports on a target with 500 threads
```bash
python3 fast_scan.py 192.168.56.101
```

### Scan with banner grabbing
```bash
python3 fast_scan.py 192.168.56.101 -b
```

### Scan only specific ports
```bash
python3 fast_scan.py 192.168.56.101 -p 21,22,80,445# Scan all ports on a target with 500 threads
python3 fast_scan.py 192.168.56.101
```

### Scan with banner grabbing
```bash
python3 fast_scan.py 192.168.56.101 -b
```

### Scan only specific ports
```bash
python3 fast_scan.py 192.168.56.101 -p 21,22,80,445
```


## **Subdomain Enumerator**
### Need a wordlist first
```bash
wget https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/DNS/subdomains-top1million-5000.txt
```

### Run enumeration
```bash
python3 subdomain_enum.py -d example.com -w subdomains-top1million-5000.txt -t 100 -o results.txt
```


## **Hash Identifier**
### Identify a single hash
```bash
python3 hash_identify.py 5f4dcc3b5aa765d61d8327deb882cf99
```

### Identify from file
```bash
python3 hash_identify.py -f hashes.txt
```

### Generate hashcat command with custom wordlist
```bash
python3 hash_identify.py 5f4dcc3b5aa765d61d8327deb882cf99 -w /path/to/wordlist.txt
```
