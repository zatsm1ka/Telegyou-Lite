# Telegyou Lite: памятка для Claude

Лёгкий неофициальный Telegram в стиле Material You для слабых телефонов, на основе Telegyou (t.me/telegyoumod, авторы faermeng-design и daniilaivazyanwww-jpg) и Telegram для Android, GPL v2. Автор Lite: zatsm1ka (Мика). Код пишет Claude, Мика проверяет на телефоне.

## Как общаться
- По-русски, коротко, по-дружески, можно шутить и ставить 😼💜.
- Тестовый телефон: Redmi 9A, Android 13 (ArrowOS). APK для проверки отдавать файлом прямо в чат.

## Правила
- Никогда не собирать APK и не делать релиз без явного «да» от Мики.
- api_id/api_hash, ключ подписи и пароль только в секретах GitHub. Не просить, не печатать, не коммитить.
- Подпись, SHA-256: 0f66139560c8965a3a1c69df71e7c4c2b8790f2ca227d5f6f6da8f56dd727742.
- Не вводить пользователей в заблуждение. Всегда упоминать, что это основано на Telegyou.
- Правила репозитория запрещают перезапись и удаление веток.

## Где код
- master: только README (пуш в master запускает сборку, поэтому коммиты в master с `[skip ci]`).
- lite-v0.1: весь слой Lite. Скрипты telegyou-mod.sh и telegyou-ui.sh (мод Telegyou), потом lite/apply.py правит исходники Telegram: lite/features.py, lite/material.py, lite/v11.py, свои классы в lite/java (TelegyouLitePrefs, TelegyouLiteTools, TelegyouLitePage). Версия в lite/VERSION, описание релиза в lite/notes/<версия>.md.
- Проверить, что слой накладывается: в копии репозитория `bash telegyou-mod.sh && bash telegyou-ui.sh && python3 lite/apply.py`.

## Сборка
- `gh workflow run build.yml -R zatsm1ka/Telegyou-Lite --ref lite-v0.1 -f test=true`: два APK (armeabi-v7a и arm64), проверка запуска на эмуляторе, ~35 минут.
- Положить APK готовой сборки в новую ветку: `-f apk_from_run=<номер сборки>`.
- `-f release=true` собирает и выкладывает релиз.

## Где мы сейчас (30.12.2026)
- Вышла 1.1.0: поворот фото без нехватки памяти (догадка, Мика проверяет), свой оттенок и цвета обоев, «Плохой интернет», автоочистка старых медиа, турбо при экономии заряда, «Что нового», «Сообщить о баге», нет тёмной полосы под описанием в профилях, отдельный arm64 файл.
- Удалить тестовые ветки apk-test и apk-test-52763787745 (нужно временно выключить правило Protect).
