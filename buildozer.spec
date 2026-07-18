[app]
package.name = sakuraacademy
package.domain = com.galgame

title = 樱色学园

source.include_exts = py
source.include_patterns = *.py

version = 1.0
version.code = 1

requirements = python3,pygame

android.permissions = INTERNET
android.api = 34
android.minapi = 24
orientation = landscape
fullscreen = 1

android.allow_backup = True
android.presplash_color = #000000

android.logcat_filters = *:S python:D

[buildozer]
log_level = 2
warn_on_root = 1
