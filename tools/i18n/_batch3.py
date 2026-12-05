# -*- coding: utf-8 -*-
"""One-off: the third screenshot batch's remaining strings into locales/ru.tsv."""
import io

ROWS = [
    # Navigation.
    ("Options", "Параметры"),
    ("Plans every jump for {} from its loadout: FSD, mass, fuel and cargo, with scooping stops and neutron boosts. Very long trips can take Spansh a while: Neutron is quicker for those.",
     "Планирует каждый прыжок для {} по его сборке: ПСД, масса, топливо и груз, с остановками на заправку и нейтронными разгонами. Очень долгие рейсы Spansh считает небыстро: для них быстрее нейтронный планировщик."),
    ("Routes through neutron stars, whose jets supercharge the frame shift drive for a much longer jump: the fewest jumps on long trips. Waypoints are a few jumps apart; the game's galaxy map plots the jumps between them, and fuel is up to you.",
     "Маршрут через нейтронные звёзды: их выбросы перезаряжают прыжковый двигатель и дают куда более длинный прыжок — меньше всего прыжков на долгих рейсах. Промежуточные точки стоят через несколько прыжков; карта галактики игры прокладывает прыжки между ними, а топливо — на ваше усмотрение."),
    ("Route data © Spansh (spansh.co.uk)", "Данные маршрута © Spansh (spansh.co.uk)"),
    # Exploration.
    ("Search", "Поиск"),
    ("Last sale", "Последняя продажа"),
    ("History", "История"),
    ("Systems with unsold data", "Системы с непроданными данными"),
    ("The most valuable first. Pick one to see its bodies.", "Сначала самые ценные. Выберите систему, чтобы увидеть её тела."),
    ("A tour of systems with bodies worth scanning: Earth-likes, water and ammonia worlds, terraformables (Spansh's Road to Riches). Spansh skips populated systems, so from the bubble the search widens until it finds some.",
     "Тур по системам с телами, которые стоит сканировать: землеподобные, водные и аммиачные миры, терраформируемые (Road to Riches от Spansh). Spansh пропускает населённые системы, поэтому из «пузыря» поиск расширяется, пока не найдёт такие."),
    # Market: the shopping trip and the route planner.
    ("A commodity: Cobalt...", "Товар: Cobalt..."),
    ("Add the goods you need, a mission's or a build's, with the tonnes if you like. The trip goes to the nearest seller of one, then the nearest seller of the next from there, or a shorter order when there is one; a station that sells several of them is one stop.",
     "Добавьте нужные товары — для миссии или сборки — и при желании тоннаж. Рейс идёт к ближайшему продавцу одного, затем к ближайшему продавцу следующего оттуда, либо в более коротком порядке, если он есть; станция, где есть несколько товаров, считается одной остановкой."),
    ("Pin the orders you want to fill", "Закрепите ордера, которые хотите закрыть"),
    ("Pin entries with the pin in front of a row (Find commodity, Abnormal prices, a station's market): places that buy what you'll sell, and, if you like, places to buy from. The planner finds a seller for every pinned buyer and a buyer for every pinned seller, fits your hold and credits, and orders the stops.",
     "Закрепляйте строки значком булавки (на «Найти товар», «Аномальных ценах», рынке станции): места, где купят то, что вы продаёте, и, при желании, где купить. Планировщик найдёт продавца для каждого закреплённого покупателя и покупателя для каждого продавца, учтёт трюм и кредиты и упорядочит остановки."),
    # Market: services.
    ("Raw material trader", "Торговец сырьём"),
    ("Manufactured material trader", "Торговец произведёнными материалами"),
    ("Encoded material trader", "Торговец зашифрованными материалами"),
    ("Human technology broker", "Брокер человеческих технологий"),
    ("Guardian technology broker", "Брокер технологий Стражей"),
    ("Universal Cartographics", "Universal Cartographics"),
    ("Vista Genomics", "Vista Genomics"),
    ("Shipyard", "Верфь"),
    ("Outfitting", "Оснащение"),
    ("Black market", "Чёрный рынок"),
    # Mining: where to mine.
    ("Near you", "Рядом с вами"),
    ("Along a route", "По маршруту"),
    ("Landable bodies with planetary mining locations around you, nearest first, from the scans commanders share.",
     "Тела для посадки с планетарными местами добычи рядом с вами, сначала ближайшие, по сканам, которыми делятся командиры."),
    ("Your own scans mark where each one's ground and most mining locations are.", "Ваши сканы отмечают, где находится грунт и большинство мест добычи."),
    ("Icy", "Ледяной"),
    ("Icy water geysers", "Ледяные водяные гейзеры"),
    ("Its ground's locations listed most", "Больше всего мест на его грунте"),
    # Colonisation.
    ("The game records a depot's progress only while you're docked there, so every figure is from your last visit. The journal doesn't say whose project a depot is: Elite Nexus counts it as yours when your journals show you claimed its system or delivered to it.",
     "Игра записывает прогресс склада только пока вы на нём, поэтому все цифры — с последнего визита. Журнал не говорит, чей это проект: Elite Nexus считает его вашим, если по журналам видно, что вы заявили систему или доставляли на него."),
    ("Colonisation ship · the system's first port", "Корабль колонизации · первый порт системы"),
    # Engineering.
    ("38 engineers: those who work for you first, then by how far each is", "38 инженеров: сначала те, кто на вас работает, затем по расстоянию до каждого"),
    ("Works on", "Работает с"),
    ("Unlock", "Открыть"),
    # Fleet: where to buy.
    ("A ship or module", "Корабль или модуль"),
    ("The nearest stations that sell one ship or module: type it and pick it from the list.", "Ближайшие станции, где продаётся корабль или модуль: начните вводить и выберите из списка."),
    ("A whole build", "Целая сборка"),
    ("A build you paste or one of your ships, as a shopping list: the stations that sell all of it, or the stops that cover it between them.",
     "Вставленная сборка или один из ваших кораблей как список покупок: станции, где есть всё, или остановки, которые покрывают его вместе."),
    ("Any age", "Любой возраст"),
    ("30 days", "30 дней"),
    ("7 days", "7 дней"),
    ("Pick a ship or module first", "Сначала выберите корабль или модуль"),
    ("Type what you want to buy and pick it from the list: Elite Nexus finds the nearest stations that sell it, starports, outposts, settlements and fleet carriers.",
     "Введите, что хотите купить, и выберите из списка: Elite Nexus найдёт ближайшие станции, где это продаётся — звёздные порты, аванпосты, поселения и авианосцы."),
    # Combat: the rules banner and the sure-of-it note.
    ("This is how the game works now (version 4.4). Frontier's Law & Disorder update, due in December 2026, rewrites crime and punishment: crimes will count only once the authorities confirm them, the Kill Warrant Scanner and Interstellar Factors go, inhabited anarchies get enforcer ships, and Powerplay kills stop being crimes. After it, trust the game's own Pilot's Handbook over this page.",
     "Так игра работает сейчас (версия 4.4). Обновление Frontier «Law & Disorder», ожидаемое в декабре 2026 года, переписывает систему преступлений и наказаний: преступления будут учитываться только после подтверждения властями, сканер ордеров и межзвёздные факторы исчезнут, у обитаемых анархий появятся корабли-каратели, а убийства в Powerplay перестанут считаться преступлениями. После него доверяйте встроенному «Пилотскому справочнику» больше, чем этой странице."),
    ("As the game works in November 2026. Frontier doesn't document every detail: how long a war stays pending, and exactly which stations take a side's bonds, vary between reports, so the advice on this page takes the safe side.",
     "Так игра работает в ноябре 2026 года. Frontier не документирует всё: сколько висит ожидающая война и какие именно станции принимают бонды стороны — в отчётах по-разному, поэтому советы здесь даны с запасом."),
]

path = "locales/ru.tsv"
lines = io.open(path, encoding="utf-8").read().splitlines()
have = {l.split("\t", 1)[0] for l in lines if "\t" in l and not l.startswith("#")}
add = [en + "\t" + ru for en, ru in ROWS if en not in have and en != ru]
io.open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines + add) + "\n")
print("added", len(add), "of", len(ROWS))
