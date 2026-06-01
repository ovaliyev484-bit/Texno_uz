# Android APK Build Instructions for Malika AI

## Tayyorlash

Bu loyiha Kivy asosida Android APK yaratish uchun `buildozer` ni ishlatadi.

1. WSL2/Ubuntu yoki Linux muhitini ishlating.
2. Python va buildozer o'rnating:

```bash
sudo apt update && sudo apt install -y build-essential git python3-pip openjdk-11-jdk unzip
python3 -m pip install --upgrade pip
python3 -m pip install buildozer
```

3. Loyihaga o'ting:

```bash
cd /mnt/d/Malika_ai
```

4. Buildozer konfiguratsiyasini tekshiring:

- `buildozer.spec` faylida `title`, `package.name`, `package.domain`, `requirements` va `android.permissions` yangilangan.
- `requirements` maydoniga `python3,kivy,requests,beautifulsoup4,pyjnius` qo'shildi.

## APK yaratish

```bash
buildozer android debug
```

Agar xatolik bo'lsa, kerakli SDK/NDK versiyalarini o'rnatish uchun buildozer sizga yo'l-yo'riq beradi.

## Eslatma

- `actions/offline_video_tts.py` Androidda faqat TTS (matnni ovozga aylantirish) bilan ishlaydi. To'liq video generatsiya va MoviePy sinxronizatsiyasi Androidda hozircha qo'llab-quvvatlanmaydi.
- Android paket bilan ishlovchi app `mobile_app/kivy_offline_main.py` ichidagi GUI va Android TTS uchun moslashtirilgan.

## Muammolarni hal qilish

- Agar `pyttsx3` yoki `moviepy` kerakligini bildirishsa, Androidda bu paketlar qo'llanilmaydi; hozir ishlab chiqilgan app faqat TTS/GUI ni ishlatishi kerak.
- Agar buildozer `android.permission.WRITE_EXTERNAL_STORAGE` yoki `READ_EXTERNAL_STORAGE` so'rasa, `buildozer.spec` dagi `android.permissions` bo'limini tekshiring.
