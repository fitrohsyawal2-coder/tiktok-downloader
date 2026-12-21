[app]
title = TikTok Downloader
package.name = ttdownloader
package.domain = org.contoh
source.dir = .
source.include_exts = py
version = 1.0
requirements = python3,kivy,yt-dlp,certifi,openssl,androidstorage4kivy
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,(name=android.permission.WRITE_EXTERNAL_STORAGE;maxSdkVersion=28)
android.api = 34
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
