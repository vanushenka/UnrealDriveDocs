Картинок, которые ещё надо снять: 6 из 164.

## integrations/Eyes.md

| Файл | Вид | Что в кадре | Как снять |
|---|---|---|---|
| `img/integrations/eyes-contours-map.png` | still | Вид contours небольшого района поверх тайлов карты (источник из настроек проекта): контуры дорог на серой карте. В уровне нужен Tile Map Window на реальном месте. Команда: meta.road.Eyes.py view -Style=contours -Underlay="<source name>;grey;opacity=0.5". Такой сцены среди демо-сцен пока нет. | сцена: a small imported area with a Tile Map Window placed on its real place, the tiles of one tile source cached (not in the demo scenes yet). Шаги: 1) Open the area with its Tile Map Window. 2) Console: meta.road.Eyes.py view -Style=contours -Underlay="<source name>;grey;opacity=0.5". 3) Take <frame>.contours.png from Saved/MetaRoad/Eyes/<Map>/door/. |

## integrations/OpenStreetMap.md

| Файл | Вид | Что в кадре | Как снять |
|---|---|---|---|
| `img/io/openstreetmap-pick-area.mp4` | video | Окно импорта OpenStreetMap, вкладка Area from a Server: в поле Go to вводят 52.5163, 13.3777 и жмут Find, карта переезжает; с зажатым Shift протягивают прямоугольник около 500 x 500 м; строка над кнопками меняется на Will import: .... Кроп: окно целиком. Уровень пустой, с одним Tile Map Window. | сцена: an empty level with a Tile Map Window; the OSM import window open on the Area from a Server tab; кадр: dialog. Шаги: 1) Click I/O > Import > OSM. 2) Click the Area from a Server tab. 3) Type 52.5163, 13.3777 into Go to and click Find. 4) Hold Shift and drag a box of about 500 x 500 m on the map. 5) Release; the status line reads Will import: .. |
| `img/io/openstreetmap-window.png` | screenshot | Окно Import OpenStreetMap (Experimental) целиком, вкладка Area from a Server: на карте нарисована область около 500 x 500 м, под картой раскрыт Server с ответами Ping, справа настройки, внизу строка статуса и кнопка Import. Пять номеров: вкладки, карта с областью, Server и Ping, настройки, строка статуса с Import. Уровень пустой, с одним Tile Map Window. | сцена: an empty level with a Tile Map Window; the OSM import window open on the Area from a Server tab, an area drawn; кадр: dialog. Выноски: 1) The tabs Area from a Server, Whole File, Part of a File, 2) The map with the drawn area, 3) Server and Ping, 4) The options: Where the Roads Go, Roads, Junctions, Roads to Import, 5) The status line and Import. Шаги: 1) Click I/O > Import > OSM. 2) Click the Area from a Server tab. 3) Draw an area of about 500 x 500 m with Shift and a drag. 4) Unfold Server under the map and click Ping; wait for the answers. |

## integrations/TileWindow.md

| Файл | Вид | Что в кадре | Как снять |
|---|---|---|---|
| `img/io/tile-window-under-road.png` | still | Вид сверху, схема: под уровнем окно Tile Map Window (Zoom 18, Window Size 6 x 6), плитки карты заполняют землю, прямая дорога проведена вдоль улицы на карте. Источник -- первый в списке по умолчанию; место выбрать с ясно видной улицей. Подпись источника на снимок не наносить. | сцена: a Tile Map Window at Zoom 18, Window Size 6 x 6, under a straight road drawn along a street of the map; камера: top; вид: schematic; кадр: viewport. Шаги: 1) Place a Tile Map Window from Place Actors. 2) Set Zoom to 18 and Window Size to 6 x 6. 3) Draw a straight road along a street the tiles show. |
| `img/io/tile-window-world-space.mp4` | video | Вид сверху: у окна Tile Map Window включено Use World Coordinate Space (Zoom 18, Window Size 4 x 4). Окно тащат гизмо вбок; после отпускания в окне появляется соседний участок карты, а прежние улицы остаются на своих местах в мире. Кадр -- только вьюпорт. | сцена: a Tile Map Window with Use World Coordinate Space on, Zoom 18, Window Size 4 x 4; камера: top; вид: schematic; кадр: viewport. Шаги: 1) Select the Tile Map Window. 2) Turn on Use World Coordinate Space in the Details panel. 3) Drag the window sideways with the move gizmo. 4) Release; the new tiles appear. |

## profiles/AttributeProfile.md

| Файл | Вид | Что в кадре | Как снять |
|---|---|---|---|
| `img/profiles/attribute-profile-pick-parent.png` | screenshot | Окно Pick Parent Class нового Attribute Profile (Content Browser → правый щелчок → Meta Road → Attribute Profile): в дереве классов видны имена классов RoadLaneAttributeSplineMeshDescriptor, RoadLaneAttributeComponentTemplateDescriptor, RoadLaneAttributeActorTemplateDescriptor, RoadLaneAttributeLoftingDescriptor и RoadLaneAttributeGenerateDescriptor. Редакция Pro, чтобы был Lofting. Кадр: одно окно. | сцена: any level, Pro edition (so Lofting is listed); кадр: dialog. Шаги: 1) Right-click in the Content Browser. 2) Click Meta Road > Attribute Profile. |
