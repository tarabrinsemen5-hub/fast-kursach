# Новогодняя сцена первого экрана

Картинка целиком собирается кодом в Блендере, без готовых изображений:
ноутбук с клавишами (подписи — текстовые объекты), документ Word на экране (заголовок, абзацы,
панель навигации, уведомление — тоже текст Блендера, шрифт Liberation Serif), мышь, коврик,
полая кружка с кофе, ёлка, гирлянда.

```bash
pip install bpy pillow     # Блендер как модуль Python (нужен Python 3.13)
python scene.py desk.png desk 64 200   # 3840×2160, Cycles; на 4 ядрах около 10 минут
python scene.py mob.png mob 64 150     # 1620×3240 для телефона
python poster.py desk.png mob.png      # уменьшает и кладёт в assets/hero/poster*.webp
```

`python scene.py prev.png desk 16 50` — быстрый черновик за 15 секунд.
Переменная `BORDER=x0,x1,y0,y1` рендерит только часть кадра, например экран: `BORDER=0.38,0.75,0.5,0.95`.


## Сцена «Готово к утру» (Sculta + Blender)

Геометрия: `_tools/sculta/morning.sculta`, собрана в Sculta через его MCP-сервер в `_tools/sculta/morning.glb`.
Свет рассвета, небо, огни домов, материалы и надпись на обложке — `morning.py`. Шрифты лежат в `fonts/` (SIL OFL 1.1).
Пересобирать GLB не нужно, он уже в репозитории.

С установленным приложением Blender (4.2 и новее):

```bash
cd _tools/blender
blender --background --python morning.py -- desk.png desk 256
blender --background --python morning.py -- mob.png mob 256
python poster.py desk.png mob.png        # нужен pillow: pip install pillow
```

Или через модуль `bpy` (Python 3.13, `pip install bpy pillow`): `python morning.py desk.png desk 256`.
Скрипт сам находит видеокарту (NVIDIA, AMD, Apple, Intel) и рендерит на ней, без неё — на процессоре.
Черновик за секунды: `... -- prev.png desk 16 30`.
