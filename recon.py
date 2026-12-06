import subprocess

target = input("Target IP: ")
result = subprocess.run(["nmap", "-F", target], capture_output=True, text=True)
print(result.stdout)
