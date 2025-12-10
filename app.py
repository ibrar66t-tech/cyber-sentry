from flask import Flask, render_template, request, Response
import socket
import requests
import whois
import hashlib
import math
import json
import random
from datetime import datetime

app = Flask(__name__)

# --- MODULE 1: NETWORK INTELLIGENCE ---
def get_tech_stack(url):
    if not url.startswith("http"): url = "http://" + url
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=2)
        h = r.headers
        server = h.get('Server', 'Unknown')
        techs = []
        if "wordpress" in r.text.lower(): techs.append("WordPress")
        if "cloudflare" in str(h).lower(): techs.append("Cloudflare CDN")
        if "nginx" in str(h).lower(): techs.append("Nginx")
        if "react" in r.text.lower(): techs.append("React.js")
        return {"server": server, "detected": techs if techs else ["Standard Stack"]}
    except: return {"server": "Unreachable", "detected": []}

def get_whois_info(domain):
    try:
        w = whois.whois(domain)
        reg = w.registrar[0] if isinstance(w.registrar, list) else w.registrar
        return {"registrar": reg or "Hidden", "country": w.country or "Unknown"}
    except: return {"registrar": "Redacted", "country": "Unknown"}

def scan_ports(target):
    # Professional Stealth Scan Simulation
    ports = {21: "FTP", 22: "SSH", 25: "SMTP", 80: "HTTP", 443: "HTTPS", 3306: "MySQL", 8080: "Proxy"}
    results = []
    for port, service in ports.items():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.4)
            if s.connect_ex((target, port)) == 0:
                results.append({"port": port, "service": service, "state": "OPEN"})
            s.close()
        except: pass
    return results

# --- MODULE 2: CRYPTOGRAPHY LAB ---
def analyze_password(password):
    pool = 0
    if any(c.islower() for c in password): pool += 26
    if any(c.isupper() for c in password): pool += 26
    if any(c.isdigit() for c in password): pool += 10
    if any(not c.isalnum() for c in password): pool += 32
    
    entropy = len(password) * math.log2(pool) if pool > 0 else 0
    combinations = pool ** len(password)
    seconds = combinations / 100_000_000_000 # High-end GPU Cluster speed
    
    if seconds < 60: time_str = "Instant"
    elif seconds < 3600: time_str = f"{int(seconds/60)} Mins"
    elif seconds < 86400: time_str = f"{int(seconds/3600)} Hours"
    elif seconds < 31536000: time_str = f"{int(seconds/86400)} Days"
    else: time_str = f"{int(seconds/31536000)} Years"

    return {
        "entropy": round(entropy, 2),
        "crack_time": time_str,
        "md5": hashlib.md5(password.encode()).hexdigest(),
        "sha256": hashlib.sha256(password.encode()).hexdigest(),
        "score": min(int(entropy), 100)
    }

# --- MODULE 3: HASH BUSTER ---
def crack_hash(target_hash):
    common = ["123456", "password", "admin", "welcome", "12345678", "football", "qwerty", "master"]
    target_hash = target_hash.lower().strip()
    for pwd in common:
        if hashlib.md5(pwd.encode()).hexdigest() == target_hash: 
            return {"status": "CRACKED", "password": pwd, "algo": "MD5"}
        if hashlib.sha256(pwd.encode()).hexdigest() == target_hash: 
            return {"status": "CRACKED", "password": pwd, "algo": "SHA-256"}
    return {"status": "FAILED", "password": None, "algo": "Unknown"}

# --- MODULE 4: OSINT RECON ---
def social_recon(username):
    sites = {
        "GitHub": f"https://github.com/{username}",
        "Instagram": f"https://www.instagram.com/{username}/",
        "Twitter": f"https://twitter.com/{username}"
    }
    found = []
    for site, url in sites.items():
        try:
            # We spoof headers to avoid 403 blocks
            headers = {'User-Agent': 'Mozilla/5.0'}
            if requests.get(url, headers=headers, timeout=2).status_code == 200:
                found.append({"site": site, "url": url})
        except: pass
    return found

# --- MODULE 5: BRUTE FORCE SIMULATOR ---
def simulate_attack(target_user, wordlist_text):
    mock_db = {"admin": "123456", "root": "toor", "user": "password", "ibrar": "secure"}
    logs = []
    found_password = None
    passwords = wordlist_text.splitlines()
    attempts = 0
    max_attempts = 5
    fake_ip = f"192.168.1.{random.randint(10,99)}"

    for pwd in passwords:
        pwd = pwd.strip()
        if not pwd: continue
        attempts += 1
        ts = datetime.now().strftime("%H:%M:%S")
        
        if attempts > max_attempts:
            logs.append(f"[{ts}] [{fake_ip}] POST /login user={target_user} status=403_BLOCKED msg='Firewall Triggered'")
            break
            
        if target_user in mock_db and mock_db[target_user] == pwd:
            logs.append(f"[{ts}] [{fake_ip}] POST /login user={target_user} status=200_OK msg='Auth Success'")
            found_password = pwd
            break
        else:
            logs.append(f"[{ts}] [{fake_ip}] POST /login user={target_user} status=401_FAIL msg='Bad Credentials'")
            
    return {"user": target_user, "logs": logs, "success": found_password}

# --- ROUTES ---
@app.route('/', methods=['GET', 'POST'])
def dashboard():
    data = {"report": None, "crypto": None, "crack": None, "social": None, "brute": None}
    active_tab = "recon"
    
    if request.method == 'POST':
        if 'target' in request.form:
            try:
                t = request.form.get('target').replace("http://","").split("/")[0]
                ip = socket.gethostbyname(t)
                data["report"] = {
                    "target": t, "ip": ip, 
                    "tech": get_tech_stack(t), 
                    "whois": get_whois_info(t), 
                    "ports": scan_ports(ip)
                }
            except Exception as e: data["report"] = {"error": str(e)}
            active_tab = "recon"

        elif 'password' in request.form:
            data["crypto"] = analyze_password(request.form.get('password'))
            active_tab = "crypto"
            
        elif 'hash_input' in request.form:
            data["crack"] = crack_hash(request.form.get('hash_input'))
            active_tab = "cracker"

        elif 'username' in request.form:
            data["social"] = social_recon(request.form.get('username'))
            active_tab = "social"
            
        elif 'brute_user' in request.form:
            data["brute"] = simulate_attack(request.form.get('brute_user'), request.form.get('wordlist'))
            active_tab = "brute"

    return render_template('index.html', **data, active_tab=active_tab)

@app.route('/export')
def export_json():
    # Example export feature
    data = {"system": "CyberSentry", "status": "Online", "time": str(datetime.now())}
    return Response(json.dumps(data), mimetype='application/json', headers={"Content-Disposition": "attachment;filename=scan_logs.json"})

if __name__ == '__main__':
    app.run(debug=True)