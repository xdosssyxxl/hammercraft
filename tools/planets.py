# Единый источник данных о планетах. Всё остальное генерируется отсюда.
PLANETS = [
 dict(id='kharr', ru='Кхарр', sub='пустоши зеленокожих', mob='ork', mob_ru='Зеленокожий', res='scrap', res_ru='Трофейный лом',
      ground=('Грязь Кхарра', (120, 96, 52), (86, 110, 48)), soil=('Глинозём Кхарра', (100, 70, 45), (70, 50, 35)),
      rock=('Бурый камень', (112, 88, 72), (74, 56, 46)), brick=('Кладка Кхарра', (128, 92, 66), (60, 42, 32)),
      ore=('scrap_ore', 'Залежь лома', (170, 175, 180)), deco=('kharr_spike', 'Костяной шип', 'bone', (214, 205, 175), (150, 135, 105)),
      log=('kharr_spike', None), canopy=('kharr_thorn', 'Колючая поросль', (96, 92, 40), (160, 140, 60)),
      sky=0xB08A52, fog=0x9C7A50, water=0x4A6E7A, sea=63, fluid='minecraft:water', snow=False, tree='thorn'),
 dict(id='helda', ru='Хельда', sub='ледяные шпили', mob='frost_walker', mob_ru='Инеевый бродяга', res='cryo_crystal', res_ru='Криокристалл',
      ground=('Инеевый наст', (214, 232, 244), (160, 200, 235)), soil=('Мёрзлый грунт', (130, 150, 175), (180, 200, 220)),
      rock=('Ледяной камень', (96, 128, 170), (150, 190, 230)), brick=('Ледяная кладка', (150, 185, 220), (70, 100, 145)),
      ore=('cryo_ore', 'Криокристаллическая жила', (190, 250, 255)), deco=('helda_crystal', 'Ледяной кристалл', 'crystal', (120, 200, 245), (235, 250, 255)),
      log=('helda_frostwood', 'Морозная древесина', (190, 200, 215), (130, 150, 175)), canopy=('helda_frostleaf', 'Иней-хвоя', (150, 200, 230), (235, 250, 255)),
      sky=0x6E8FD0, fog=0xC8DCF0, water=0x3A6FC0, sea=63, fluid='minecraft:water', snow=True, tree='spruce'),
 dict(id='tarr', ru='Тарр', sub='ржавые каньоны', mob='rust_automaton', mob_ru='Ржавый автоматон', res='old_mechanism', res_ru='Древний механизм',
      ground=('Ржавый песок', (172, 92, 48), (200, 130, 70)), soil=('Окалина', (128, 66, 40), (90, 48, 34)),
      rock=('Железистая порода', (92, 58, 50), (150, 80, 45)), brick=('Клёпаная плита', (105, 95, 90), (50, 42, 40)),
      ore=('mechanism_ore', 'Погребённый механизм', (90, 240, 220)), deco=('tarr_wreck', 'Ржавый остов', 'wreck', (140, 82, 48), (72, 52, 46)),
      log=('tarr_wreck', None), canopy=('tarr_rustweed', 'Ржавый бурьян', (160, 84, 36), (210, 130, 60)),
      sky=0xC0603A, fog=0xA85C3C, water=0x5E6A4A, sea=63, fluid='minecraft:water', snow=False, tree='acacia'),
 dict(id='silvana', ru='Сильвана', sub='древние леса', mob='spore_hunter', mob_ru='Споровый охотник', res='spore_amber', res_ru='Споровый янтарь',
      ground=('Лиловый мох', (96, 62, 128), (60, 140, 110)), soil=('Чёрный перегной', (50, 38, 42), (90, 60, 90)),
      rock=('Замшелый камень', (70, 84, 86), (96, 62, 128)), brick=('Лесная кладка', (86, 100, 92), (40, 48, 46)),
      ore=('amber_ore', 'Янтарная жила', (245, 175, 40)), deco=('silvana_stump', 'Корень споровика', 'trunk', (150, 130, 160), (90, 70, 100)),
      log=('silvana_trunk', 'Ствол споровика', (196, 184, 200), (140, 120, 150)), canopy=('silvana_cap', 'Шляпка споровика', (48, 150, 130), (240, 200, 70)),
      sky=0x3FA896, fog=0x7FB8A0, water=0x2E8A7A, sea=63, fluid='minecraft:water', snow=False, tree='silvana'),
 dict(id='vorun', ru='Ворун', sub='вулканический мир', mob='ash_born', mob_ru='Пеплорождённый', res='ember_core', res_ru='Ядро жара',
      ground=('Вулканический пепел', (66, 62, 66), (120, 44, 26)), soil=('Обугленный грунт', (44, 38, 40), (96, 52, 30)),
      rock=('Базальт Воруна', (50, 48, 56), (86, 42, 52)), brick=('Кладка Воруна', (70, 64, 72), (28, 26, 30)),
      ore=('ember_ore', 'Раскалённая жила', (255, 140, 40)), deco=('vorun_spike', 'Обсидиановый шип', 'bone', (40, 30, 52), (90, 50, 110)),
      log=('vorun_charwood', 'Обугленный ствол', (40, 34, 34), (120, 56, 24)), canopy=('vorun_cinder', 'Тлеющая крона', (72, 32, 26), (255, 150, 40)),
      sky=0x6A2A24, fog=0x8A3A28, water=0x4A3A3A, sea=50, fluid='minecraft:lava', snow=False, tree='fork'),
 dict(id='ossa', ru='Осса', sub='костяные дюны', mob='bone_raider', mob_ru='Костяной налётчик', res='bone_relic', res_ru='Костяная реликвия',
      ground=('Белый песок', (222, 204, 154), (192, 166, 116)), soil=('Песчаник Оссы', (192, 166, 120), (150, 125, 85)),
      rock=('Выветренный камень', (204, 182, 142), (140, 116, 84)), brick=('Кладка Оссы', (216, 198, 154), (120, 100, 70)),
      ore=('relic_ore', 'Костяная жила', (232, 228, 204)), deco=('ossa_spike', 'Костяной шпиль', 'bone', (230, 224, 200), (170, 160, 130)),
      log=('ossa_bonewood', 'Костяной ствол', (226, 216, 190), (170, 158, 128)), canopy=('ossa_shroud', 'Сухая крона', (150, 130, 72), (200, 176, 100)),
      sky=0xD8B870, fog=0xE6D0A0, water=0x3A8A9A, sea=63, fluid='minecraft:water', snow=False, tree='bush'),
 dict(id='nerea', ru='Нерея', sub='архипелаг', mob='tide_stalker', mob_ru='Приливный охотник', res='tide_pearl', res_ru='Приливная жемчужина',
      ground=('Водорослевый ил', (60, 140, 110), (30, 100, 90)), soil=('Морской ил', (60, 84, 76), (90, 118, 96)),
      rock=('Мокрый камень', (62, 86, 98), (90, 122, 132)), brick=('Кладка Нереи', (92, 132, 142), (40, 60, 66)),
      ore=('pearl_ore', 'Жемчужная жила', (120, 235, 225)), deco=('nerea_coral', 'Светящийся коралл', 'crystal', (230, 110, 150), (255, 205, 215)),
      log=('nerea_mangrove', 'Ствол мангра', (100, 70, 50), (60, 44, 34)), canopy=('nerea_frond', 'Морская листва', (40, 150, 100), (180, 255, 140)),
      sky=0x5FB6D6, fog=0xA8DCE6, water=0x2E9EC8, sea=88, fluid='minecraft:water', snow=False, tree='blob'),
]
EXTRA_MOBS = {}

def block_rows(p):
    """(id, ru, kind, colourA, colourB, light, hardness, drop, family)"""
    pid = p['id']; rows = []
    rows.append((f'{pid}_ground', p['ground'][0], 'top', p['ground'][1], p['ground'][2], 0, .6, None, 'soft'))
    rows.append((f'{pid}_soil', p['soil'][0], 'soil', p['soil'][1], p['soil'][2], 0, .5, None, 'soft'))
    rows.append((f'{pid}_rock', p['rock'][0], 'rock', p['rock'][1], p['rock'][2], 0, 1.5, None, 'stone'))
    rows.append((f'{pid}_brick', p['brick'][0], 'brick', p['brick'][1], p['brick'][2], 0, 1.5, None, 'stone'))
    rows.append((p['ore'][0], p['ore'][1], 'ore', p['rock'][1], p['ore'][2], 4, 3.0, p['res'], 'stone'))
    d = p['deco']; rows.append((d[0], d[1], d[2], d[3], d[4], 10 if d[2] == 'crystal' else 0, 3.0 if d[2] == 'wreck' else 1.5, None, 'stone'))
    lg = p['log']
    if lg[1]: rows.append((lg[0], lg[1], 'trunk', lg[2], lg[3], 0, 2.0, None, 'wood'))
    cn = p['canopy']
    rows.append((cn[0], cn[1], 'cap', cn[2], cn[3], 8 if p['id'] == 'vorun' else 0, .5, None, 'soft'))
    return rows

# порог эрозии для гор и порог влажности для лесов: у каждой планеты своя пропорция ландшафта
CLIMATE = {'kharr': (-0.30, 0.20), 'helda': (-0.20, 0.10), 'tarr': (-0.10, 0.50), 'silvana': (-0.35, -0.40),
           'vorun': (-0.15, 0.40), 'ossa': (-0.45, 0.60), 'nerea': (-0.30, 0.00)}
for _p in PLANETS: _p['mtn'], _p['forest'] = CLIMATE[_p['id']]
