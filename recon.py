import argparse
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime

# 1. Argumentlarni olish
parser = argparse.ArgumentParser(description="Mini Recon Tool")
parser.add_argument("target", help="Target IP yoki hostname")
parser.add_argument("--full", action="store_true",
                    help="Barcha 65535 portni skanerlash (sekinroq)")
parser.add_argument("--yes", action="store_true",
                    help="Ruxsat so'rovini o'tkazib yuborish")
args = parser.parse_args()

# 2. Subnet hozircha qo'llab-quvvatlanmaydi
if "/" in args.target:
    print("[!] Hozircha faqat bitta host qo'llab-quvvatlanadi (subnet emas).")
    sys.exit(1)

# 3. Ruxsatni tasdiqlash
if not args.yes:
    answer = input("[?] Bu tizimni skanerlashga ruxsatingiz bormi? (ha/yo'q): ")
    if answer.strip().lower() not in ("ha", "h", "yes", "y"):
        print("[!] To'xtatildi. Faqat ruxsat berilgan tizimlarni skanerlang.")
        sys.exit(0)

# 4. Nmap o'rnatilganini tekshirish
if shutil.which("nmap") is None:
    print("[!] Nmap topilmadi. O'rnating: sudo apt install nmap")
    sys.exit(1)

# 5. Fayl nomlarini tayyorlash
safe_target = re.sub(r"[^A-Za-z0-9._-]", "_", args.target)
os.makedirs("reports", exist_ok=True)
xml_file = f"reports/{safe_target}.xml"
report_file = f"reports/{safe_target}.md"

# 6. Skan turini tanlash
if args.full:
    scan_flags = ["-p-"]
    scan_name = "To'liq (barcha 65535 port)"
else:
    scan_flags = ["-F"]
    scan_name = "Tez (eng mashhur 100 port)"

# 7. Nmap'ni ishga tushirish
cmd = ["nmap", "-sV"] + scan_flags + ["-oX", xml_file, args.target]

print(f"[*] Skanerlanmoqda: {args.target} [{scan_name}]")
proc = subprocess.run(cmd, capture_output=True, text=True)

if proc.returncode != 0:
    print("[!] Nmap xato bilan tugadi:")
    print(proc.stderr.strip())
    sys.exit(1)

print(f"[+] Natija saqlandi: {xml_file}")

# 8. XML'ni o'qish
try:
    root = ET.parse(xml_file).getroot()
except (ET.ParseError, FileNotFoundError):
    print("[!] XML faylni o'qib bo'lmadi.")
    sys.exit(1)

hints = {
    "22": "SSH: versiyadagi zaifliklarni qidiring, zaif parollarni tekshiring",
    "80": "HTTP: sayt, yashirin papkalar (gobuster), sahifa manbasini ko'ring",
    "110": "POP3: login/parol bilan pochtani o'qishga urinib ko'ring",
    "143": "IMAP: pochta qutisiga kirish imkoniyatini tekshiring",
    "139": "SMB: anonymous kirish va ochiq papkalarni tekshiring",
    "445": "SMB: smbclient -L bilan papkalar ro'yxatini ko'ring",
    "21": "FTP: anonymous login ruxsat etilganmi va yozish mumkinmi, tekshiring",
    "3306": "MySQL: tashqaridan ulanish, bo'sh/standart parol va versiyani tekshiring (mysql, nmap mysql-info)",
}

# 9. Host holatini tekshirish
host_status = root.find("host/status")
if host_status is None or host_status.get("state") != "up":
    print("[!] Host javob bermadi (o'chiq yoki VPN ulanmagan).")
    sys.exit(1)

print(f"[*] Host holati: {host_status.get('state')} ({host_status.get('reason')})")
print("\nPORT   SERVIS        VERSIYA")
print("-" * 45)

results = []

for port in root.iter("port"):
    port_id = port.get("portid")
    state = port.find("state").get("state")
    service = port.find("service")

    if state == "open":
        if service is not None:
            name = service.get("name", "?")
            product = service.get("product", "")
            version = service.get("version", "")
        else:
            name, product, version = "?", "", ""

        print(f"{port_id:<6} {name:<13} {product} {version}")

        if port_id in hints:
            print(f"       -> {hints[port_id]}")

        results.append((port_id, name, f"{product} {version}".strip(),
                        hints.get(port_id, "-")))

# 10. Ochiq port bo'lmasa, to'xtaymiz
if not results:
    print("[!] Ochiq port topilmadi (portlar yopiq yoki filtrlangan).")
    sys.exit(0)

# 11. Markdown hisobot
now = datetime.now().strftime("%Y-%m-%d %H:%M")

with open(report_file, "w", encoding="utf-8") as f:
    f.write(f"# Recon hisoboti: {args.target}\n\n")
    f.write(f"- **Sana:** {now}\n")
    f.write(f"- **Skan turi:** {scan_name}\n")
    f.write(f"- **Ochiq portlar soni:** {len(results)}\n\n")
    f.write("| Port | Servis | Versiya | Keyingi qadam |\n")
    f.write("|------|--------|---------|---------------|\n")
    for port_id, name, ver, hint in results:
        f.write(f"| {port_id} | {name} | {ver} | {hint} |\n")

print(f"\n[+] Hisobot saqlandi: {report_file}")