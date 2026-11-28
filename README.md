# Discord Nuke Tool v3.0

## هيكل الملفات

```
discord-nuke/
├── app.py                  ← Flask entry point
├── requirements.txt        ← المكتبات
├── Procfile                ← Render/Heroku
├── render.yaml             ← Render config
├── .env.example            ← متغيرات البيئة
├── modules/
│   ├── __init__.py
│   ├── base.py             ← Discord API client (async + rate-limit)
│   ├── auth.py             ← تسجيل الدخول (كود 501)
│   ├── bot.py              ← التحقق من التوكن + معلومات السيرفر
│   ├── channels.py         ← حذف / سبام روم
│   ├── roles.py            ← حذف / سبام رتب
│   ├── members.py          ← باند / كيك كل الأعضاء
│   ├── messages.py         ← سبام رسائل
│   ├── emojis.py           ← حذف الإيموجي
│   ├── webhooks.py         ← حذف الويبهوك
│   ├── lock.py             ← تعليق السيرفر
│   ├── zghab.py            ← زغب (روم + سبام بضربة)
│   └── nuke.py             ← Full Nuke (كل شي)
├── templates/
│   └── index.html          ← الواجهة
└── static/
    ├── css/style.css
    └── js/main.js
```

## رفع على Render

1. ارفع المجلد على GitHub (repo جديد)
2. اذهب لـ render.com → New → Web Service
3. اربط الـ repo
4. Environment Variables:
   - `ACCESS_CODE` = `501`
   - `SECRET_KEY` = أي نص عشوائي
5. اضغط Deploy

## تشغيل محلي

```bash
pip install -r requirements.txt
cp .env.example .env
python app.py
```

ثم افتح: http://localhost:5000
