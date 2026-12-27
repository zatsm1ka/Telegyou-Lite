"""Свой ключ подписи из секретов GitHub. Без секретов остаётся общий тестовый ключ."""
import base64
import os
import pathlib
import re
import subprocess
import sys

store = os.environ.get("SIGN_KEYSTORE", "")
password = os.environ.get("SIGN_PASSWORD", "").strip()
if not store.strip() and not password:
    print("::warning::Секретов SIGN_KEYSTORE и SIGN_PASSWORD нет: APK подписан общим тестовым ключом, людям его раздавать нельзя")
    sys.exit(0)
if not store.strip() or not password:
    sys.exit("::error::Нужны оба секрета: SIGN_KEYSTORE и SIGN_PASSWORD")
if not re.fullmatch(r"[A-Za-z0-9_-]{12,}", password):
    sys.exit("::error::SIGN_PASSWORD: минимум 12 символов, только латиница, цифры, _ и -")
try:
    data = base64.b64decode("".join(store.split()), validate=True)
except ValueError:
    sys.exit("::error::SIGN_KEYSTORE: это не base64, скопируй значение заново")
path = pathlib.Path("TMessagesProj/config/release.keystore")
path.write_bytes(data)
check = subprocess.run(["keytool", "-list", "-keystore", str(path), "-storepass:env", "SIGN_PASSWORD", "-alias", "telegyoulite"],
                       env=dict(os.environ, SIGN_PASSWORD=password), capture_output=True, text=True)
if check.returncode:
    sys.exit("::error::Ключ не открылся: проверь пароль и имя ключа telegyoulite")
p = pathlib.Path("gradle.properties")
s = p.read_text(encoding="utf-8")
for name, value in (("RELEASE_KEY_PASSWORD", password), ("RELEASE_STORE_PASSWORD", password), ("RELEASE_KEY_ALIAS", "telegyoulite")):
    s, n = re.subn(r"(?m)^%s=.*$" % name, lambda m: name + "=" + value, s)
    if n != 1:
        sys.exit("::error::gradle.properties: " + name)
p.write_text(s, encoding="utf-8")
print("Подпись: свой ключ")
