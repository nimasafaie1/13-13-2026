# تست روی ربات آزمایشی (نه روی سرور اصلی)
1. ربات جدید از BotFather + یک گروه آزمایشی (ربات را ادمین کنید).
2. `.env.example` را به `.env` کپی و پر کنید (GROUP_ID حتماً شناسه‌ی گروه آزمایشی؛ خالی بماند به گروه اصلی اشاره می‌کند).
3. اجرا:
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   .venv/bin/python bot.py        (ویندوز: .venv\Scripts\...)
4. دیتابیس خالی کنار فایل‌ها ساخته می‌شود. چک‌لیست تست در README_DEPLOY.md کیت استقرار است.
توکن و orders.db واقعی را اینجا نیاورید.
