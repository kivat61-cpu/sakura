[app]
package.name = sakuraacademy
package.domain = com.galgame

title = 樱色学园

source.include_exts = py

version = 1.0
version.code = 1

requirements = python3,pygame

android.permissions = INTERNET
android.api = 34
android.minapi = 24
android.ndk = 25b

orientation = landscape
fullscreen = 1

android.allow_backup = True
android.presplash_color = #FF6699

android.logcat_filters = *:S python:D
android.arch = arm64-v8a

p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
