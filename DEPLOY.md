# PythonAnywhere ga yuklash (24/7 bepul)

## 1. PythonAnywhere akkaunt ochish
- https://www.pythonanywhere.com/ ga kiring
- "Free" akkaunt yarating

## 2. Fayllarni yuklash
- Dashboardda **Files** bo'limiga o'ting
- `/home/sizning_username/` papkasiga quyidagilarni yuklang:
  - `requirements.txt`
  - `start.py`
  - `data/` papka va ichidagi `birds.json`
  - `bot/` papka va ichidagi `bot.py`
  - `website/` papka va ichidagi barcha fayllar

## 3. Web App sozlash
- **Web** bo'limiga o'ting
- "Add a new web app" → "Manual configuration" → Python 3.10
- Source code: `/home/sizning_username/`
- WSGI file: `/var/www/sizning_username_pythonanywhere_com_wsgi.py`
  - Uni ochib quyidagini yozing:
```python
import sys
sys.path.insert(0, '/home/sizning_username/')
from website.app import app as application
```

## 4. Kutubxonalarni o'rnatish
- **Consoles** bo'limida **Bash** konsoli oching
- `pip install -r requirements.txt` (Enter)

## 5. Botni ishga tushirish (Always-on task)
- **Tasks** bo'limiga o'ting
- "Always-on task" qatoriga yozing:
```
python /home/sizning_username/bot/bot.py
```
- Saqlang

## 6. Ishga tushirish
- Web bo'limida "Reload" bosing
- Sayt: `https://sizning_username.pythonanywhere.com`
- Bot: `@sizning_botingiz` da /add buyrug'ini sinab ko'ring

---

## render.com (alternativ)
1. GitHub ga yuklang
2. render.com da "New Blueprint" → GitHub repo ni tanlang
3. `render.yaml` avtomat ishlaydi
