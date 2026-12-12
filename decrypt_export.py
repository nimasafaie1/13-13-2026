"""رمزگشایی بک‌آپ/گزارش رمزگذاری‌شده‌ی ربات روی کامپیوتر خودتان.

استفاده:
    BACKUP_ENCRYPTION_KEY=... python decrypt_export.py backup_2026-12-12.db.enc --output orders.db
"""
import argparse

from security_utils import decrypt_file

parser = argparse.ArgumentParser()
parser.add_argument("source")
parser.add_argument("--output", required=True)
args = parser.parse_args()
print("✅ ساخته شد:", decrypt_file(args.source, args.output))
