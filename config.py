"""
تنظیمات ربات.

هیچ توکن، شماره کارت یا اطلاعات حساسی داخل این فایل نگه‌داری نمی‌شود.
همه‌ی مقادیر حساس از متغیرهای محیطی (environment) خوانده می‌شوند و
برای راحتی، مقادیر از فایل `.env` کنار همین فایل هم خوانده می‌شوند.

اولویت مقداردهی:
    ۱) متغیر محیطی واقعی سیستم‌عامل
    ۲) فایل `.env` کنار پروژه (در git نیست)
    ۳) مقدار پیش‌فرض امن (فقط برای مقادیر غیرحساس)

نکته: اگر توکن واقعی قبلاً داخل این فایل بوده، باید از BotFather آن را
rotate/revoke کنید؛_env کردن فایل، توکن لو رفته را امن نمی‌کند.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(BASE_DIR, ".env")


def _load_dotenv(path=None):
    """
    خواندن ساده‌ی فایل .env بدون افزودن وابستگی جدید (بدون python-dotenv).

    قالب پشتیبانی‌شده: KEY=VALUE در هر خط.
    خطوط خالی و شروع‌شده با # نادیده گرفته می‌شوند.

    مسیر فایل در زمان اجرا از ENV_FILE خوانده می‌شود (نه به‌عنوان آرگومان پیش‌فرض)
    تا بشود آن را در تست‌ها بازنویسی کرد.
    """
    path = path or ENV_FILE
    try:
        with open(path, "r", encoding="utf-8") as fh:
            raw_lines = fh.readlines()
    except (OSError, UnicodeDecodeError):
        return

    for raw in raw_lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().startswith("export "):
            line = line[len("export "):].strip()
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


_load_dotenv()


class ConfigError(RuntimeError):
    """خطای پیکربندی — معمولاً یعنی متغیر محیطی حساس تنظیم نشده است."""


def _env_str(name, default=None):
    value = os.environ.get(name)
    if value is None:
        return default
    value = value.strip()
    return value or default


def _env_int(name, default=None):
    raw = _env_str(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigError(
            f"متغیر محیطی {name} باید عدد صحیح باشد، ولی مقدار نامعتبر دارد."
        ) from exc


def _parse_admin_ids(raw):
    """
    ADMIN_IDS را از رشته‌ای مثل «1014001526, 973046681» به مجموعه‌ی عددی تبدیل می‌کند.
    مقادیر نامعتبر نادیده گرفته می‌شوند تا یک ورودی اشتباه کل ربات را از کار نیندازد.
    """
    ids = set()
    for chunk in (raw or "").replace(";", ",").replace(" ", ",").split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        try:
            ids.add(int(chunk))
        except ValueError:
            continue
    return frozenset(ids)


# ---------------------------------------------------------------------------
# توکن ربات (حساس — فقط از environment)
# ---------------------------------------------------------------------------
BOT_TOKEN = _env_str("BOT_TOKEN")
if not BOT_TOKEN:
    raise ConfigError(
        "متغیر محیطی BOT_TOKEN تنظیم نشده است.\n"
        "لطفاً در فایل .env کنار پروژه مقدار BOT_TOKEN=... را وارد کنید "
        "(نمونه در .env.example هست) یا آن را به‌عنوان متغیر محیطی سیستم ست کنید."
    )

# ---------------------------------------------------------------------------
# اطلاعات حساس پرداخت (حساس — فقط از environment)
# ---------------------------------------------------------------------------
CARD_NUMBER = _env_str("CARD_NUMBER", "")
CARD_HOLDER = _env_str("CARD_HOLDER", "")

# ---------------------------------------------------------------------------
# شناسه‌های غیرحساس (پیش‌فرض‌های قبلی حفظ شده‌اند تا اجرای فعلی خراب نشود)
# ---------------------------------------------------------------------------
GROUP_ID = _env_int("GROUP_ID", -5566684277)
EXAM_CHANNEL_ID = _env_int("EXAM_CHANNEL_ID", -1004397930648)

# ---------------------------------------------------------------------------
# رفتار ری‌استارت
#
# اگر True باشد، همه‌ی پیام‌هایی که در زمان خاموش بودن ربات صف شده‌اند حذف
# می‌شوند. این کار یعنی فیش پرداختی که مشتری در زمان قطعی ربات فرستاده، بدون
# هیچ هشداری از بین می‌رود و پرداخت مشتری ثبت نمی‌شود.
#
# پیش‌فرض False است چون با فعال بودن PicklePersistence، آفست getUpdates روی
# دیسک نگه‌داری می‌شود و پیام‌های دوران خاموشی بدون تکرار پردازش می‌شوند.
# ---------------------------------------------------------------------------
DROP_PENDING_UPDATES = str(
    _env_str("DROP_PENDING_UPDATES", "false")
).strip().lower() in ("1", "true", "yes", "on")

# ---------------------------------------------------------------------------
# کنترل دسترسی ادمین‌ها
#
# ADMIN_IDS بر اساس Telegram user ID کار می‌کند (نه Chat ID گروه).
# اگر خالی باشد، همه‌ی دستورهای ادمین قفل می‌شوند (fail-closed).
# قالب: ADMIN_IDS=1014001526,973046681
# ---------------------------------------------------------------------------
ADMIN_IDS = _parse_admin_ids(_env_str("ADMIN_IDS", ""))


def is_admin_user(user_id) -> bool:
    """آیا این کاربر، ادمین ربات هست؟ بر اساس Telegram user ID."""
    if user_id is None:
        return False
    try:
        return int(user_id) in ADMIN_IDS
    except (TypeError, ValueError):
        return False


# ---------------------------------------------------------------------------
# شناسه مالک ربات (فقط برای دستورات حساس مانند /stats)
#
# اگر OWNER_ID تنظیم نشده باشد و ADMIN_IDS دقیقاً یک عضو داشته باشد، همان
# عضو به‌عنوان مالک در نظر گرفته می‌شود.
# ---------------------------------------------------------------------------
OWNER_ID = _env_int("OWNER_ID", None)
if OWNER_ID is None and len(ADMIN_IDS) == 1:
    OWNER_ID = next(iter(ADMIN_IDS))


def is_owner_user(user_id) -> bool:
    """آیا این کاربر، مالک ربات است؟ بر اساس Telegram user ID."""
    if user_id is None or OWNER_ID is None:
        return False
    try:
        return int(user_id) == OWNER_ID
    except (TypeError, ValueError):
        return False


if not ADMIN_IDS:
    print(
        "⚠️ ADMIN_IDS تنظیم نشده است؛ دستورهای ادمین (/orders، /addexam، "
        "/notify_available) برای همه قفل شده‌اند. مقدار Telegram user ID "
        "ادمین‌ها را در فایل .env وارد کنید."
    )
