import subprocess
import sys
import os

print("""
╔═══════════════════════════════════════════╗
║     MENI YAXSHI KO'RGAN QUSHIG'IM        ║
║        Sayt + Telegram Bot                ║
╚═══════════════════════════════════════════╝
""")

print("[1] Web saytni ishga tushirish (Flask)")
print("[2] Telegram botni ishga tushirish")
print("[3] Ikkalasini birda ishga tushirish")
print("[0] Chiqish")

choice = input("\nTanlang (0-3): ").strip()

if choice == "1":
    print("\nSayt ishga tushmoqda... http://localhost:5000")
    subprocess.run([sys.executable, os.path.join("website", "app.py")])
elif choice == "2":
    print("\nBot ishga tushmoqda...")
    subprocess.run([sys.executable, os.path.join("bot", "bot.py")])
elif choice == "3":
    print("\nIkkalasi ishga tushmoqda...")
    subprocess.Popen([sys.executable, os.path.join("website", "app.py")])
    subprocess.run([sys.executable, os.path.join("bot", "bot.py")])
else:
    print("Dastur yakunlandi.")
