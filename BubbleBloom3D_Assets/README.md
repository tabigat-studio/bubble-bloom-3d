# Bubble Bloom 3D — набор v2 (Tabigat Studio)

- `Models/` — 5 шариков; `Plants/` — 4 стадии роста
- `Environment/` — остров, облако, ель, берёза, куст, ромашки, клевер, забор, пруд (вода и камни)
- `Textures/` — PBR: BaseColor, Normal, MetallicSmoothness (бесшовные; цвет задаётся материалом)
- `Materials/Materials.csv` — цвета, блеск, текстуры, свечение
- `Unity/` — скрипты для planar reflection, bloom и материалов
- `Blender/` — сцена .blend и скрипты сборки (запускать build_v2.py)
- `Export/cinematic.png` — рендер из Blender (не из Unity)

## В Unity (проект URP)
1. Перетащите папку `BubbleBloom3D_Assets` целиком прямо в `Assets` (имя не меняйте).
2. Откройте сцену с камерой, меню **Tools > Bubble Bloom > Setup**.
3. Поставьте в сцену `Pond_Water`, добавьте ему компонент **Planar Reflection** и проверьте, что материал Water_Blue.
4. В URP Asset включите HDR (нужно для bloom).

На слабых устройствах: Planar Reflection > Resolution Scale 0.35 или выключить компонент.
Сжатие текстур Unity делает сама при сборке.

**Скрипты и шейдер в Unity не запускались и не компилировались.** Если в Console появится красная ошибка,
скопируйте её текст целиком.

## PVR (iOS)
Tools > Bubble Bloom > PVR for iOS - enable. Unity сама сожмёт текстуры в PVRTC только для iOS.
PVRTC в Unity устарел (deprecated); на картах нормалей возможны артефакты. Вернуть: пункт disable.
Скрипт в Unity не проверялся. Готовых файлов .pvr в наборе нет.
