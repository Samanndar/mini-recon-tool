import argparse
import subprocess
import xml.etree.ElementTree as ET

# 1. Argumentni olish
parser = argparse.ArgumentParser(description="Mini Recon Tool")
parser.add_argument("target", help="Target IP yoki hostname")
args = parser.parse_args()

# 2. Nmap'ni ishga tushirish
xml_file = "natija.xml"
cmd = ["nmap", "-sV", "-F", "-oX", xml_file, args.target]

print(f"[*] Skanerlanmoqda: {args.target}")
subprocess.run(cmd, capture_output=True, text=True)
print(f"[+] Natija saqlandi: {xml_file}")

# 3. XML'ni o'qish
tree = ET.parse(xml_file)
root = tree.getroot()

hints = {
    "22": "SSH: versiyadagi zaifliklarni qidiring, zaif parollarni tekshiring",
    "80": "HTTP: sayt, yashirin papkalar (gobuster), sahifa manbasini ko'ring",
    "110": "POP3: login/parol bilan pochtani o'qishga urinib ko'ring",
    "143": "IMAP: pochta qutisiga kirish imkoniyatini tekshiring",
    "139": "SMB: anonymous kirish va ochiq papkalarni tekshiring",
    "445": "SMB: smbclient -L bilan papkalar ro'yxatini ko'ring",
    # Shu yerga o'zingiz 2 ta port qo'shing, masalan:
    # "21": "o'z so'zlaringizda eslatma",
    # "3306": "o'z so'zlaringizda eslatma",
}

print("\nPORT   SERVIS        VERSIYA")
print("-" * 45)

results = []

for port in root.iter("port"):
    port_id = port.get("portid")
    state = port.find("state").get("state")
    service = port.find("service")

    if state == "open":
        name = service.get("name")
        product = service.get("product", "")
        version = service.get("version", "")

        # Avval port qatori
        print(f"{port_id:<6} {name:<13} {product} {version}")

        # Keyin uning eslatmasi
        if port_id in hints:
            print(f"       -> {hints[port_id]}")

        results.append((port_id, name, f"{product} {version}".strip(), hints.get(port_id, "-")))

# 4. Markdown hisobot
with open("report.md", "w", encoding="utf-8") as f:
    f.write(f"# Recon hisoboti: {args.target}\n\n")
    f.write("| Port | Servis | Versiya | Keyingi qadam |\n")
    f.write("|------|--------|---------|---------------|\n")
    for port_id, name, ver, hint in results:
        f.write(f"| {port_id} | {name} | {ver} | {hint} |\n")

print("\n[+] Hisobot saqlandi: report.md")