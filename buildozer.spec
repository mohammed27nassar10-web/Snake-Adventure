[app]

title = Snake Adventure

package.name = snakeadventure
package.domain = org.factora

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,json

version = 1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 23

android.archs = arm64-v8a

android.accept_sdk_license = True

android.permissions =

android.private_storage = True

p4a.bootstrap = sdl2


[buildozer]

log_level = 2

warn_on_root = 1
