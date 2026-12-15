"""Original 48-unit glyphs and the semantic RTS control catalog."""

GLYPHS = {
    "pause": "M17 10v28m14-28v28",
    "play": "M16 9l23 15-23 15z",
    "gear": "M20 7h8l2 6 6-1 5 7-4 5 4 5-5 7-6-1-2 6h-8l-2-6-6 1-5-7 4-5-4-5 5-7 6 1z M29 24a5 5 0 1 1-10 0 5 5 0 1 1 10 0",
    "disk": "M9 8h24l6 6v25H9z M16 8v11h14V8 M15 39V27h18v12",
    "folder": "M6 13h14l4 5h18l-5 19H6z M6 13V9h14l4 4h13v5",
    "back": "M21 10L7 24l14 14 M8 24h33",
    "check": "M9 24l10 10 21-22",
    "cross": "M11 11l26 26m0-26L11 37",
    "door": "M7 41h34 M12 41V7h19v34 M32 24h11m-5-5 5 5-5 5",
    "chat": "M7 9h34v24H22l-10 7v-7H7z M14 17h20m-20 7h15",
    "flag": "M11 42V7l12 5 14-4v19l-14 4-12-5",
    "tree": "M24 12v12M9 33v-9h30v9 M19 6h10v6H19z M5 33h8v8H5z M20 33h8v8h-8z M35 33h8v8h-8z M24 24v9",
    "chart": "M8 8v32h33 M15 33V23h6v10zm10 0V15h6v18zm10 0V9h6v24z",
    "menu": "M8 12h32M8 24h32M8 36h32",
    "speed": "M7 34a18 18 0 0 1 34 0 M24 30l10-11 M22 34h4",
    "edit": "M8 39l4-11L34 6l8 8-22 22z M12 28l8 8m8-24 8 8",
    "eye": "M5 24q19-25 38 0-19 25-38 0z M29 24a5 5 0 1 1-10 0 5 5 0 1 1 10 0",
    "slash": "M9 39L39 9",
    "help": "M17 16a7 7 0 1 1 11 6q-4 2-4 8m0 6v1",
    "bell": "M12 33h24l-4-7v-9a8 8 0 0 0-16 0v9z M20 38q4 5 8 0",
    "person": "M28 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M14 37v-9a10 10 0 0 1 20 0v9z",
    "box": "M7 17V7h10m14 0h10v10m0 14v10H31m-14 0H7V31",
    "plus": "M24 12v24M12 24h24",
    "minus": "M12 24h24",
    "bread": "M9 34q-8-9 8-19 17-11 22-1 8 10-10 19-14 8-20 1z M15 22l6 4m1-9 6 4m1-9 6 4",
    "wood": "M8 25l20-14q7-4 13 5t-1 14L20 42 M20 42q-8 4-14-5t2-12q8-4 14 5t-2 12z M12 34l4 5",
    "gold": "M8 27l6-14h21l6 14-8 9H15z M8 27h33 M14 13l5 14-4 9m20-23-5 14 3 9",
    "stone": "M7 34l4-13 10-10 14 3 6 12-5 12H13z M11 21l13 6 11-13m-11 13-3 11",
    "basket": "M7 22h34l-5 15H12z M15 22l5-11m13 11-5-11 M20 27l1 6m7-6-1 6",
    "fish": "M31 24l10-9v18z M31 24Q19 6 6 24q13 18 25 0z M14 23v1",
    "tools": "M11 39l27-27 M13 8q17-3 27 13 M8 13l5-5",
    "crop": "M10 39l28-28 M18 31Q8 29 9 17q10 1 9 14 M26 23Q14 20 16 9q10 2 10 14 M20 29q12 2 17-6-10-5-17 6 M27 21q12 1 14-8-9-3-14 8",
    "hammer": "M13 38l18-19 M8 14l9-9 11 10-9 9z M24 9l8 7",
    "arrows": "M6 16h34l-7-7m7 7-7 7 M42 32H8l7-7m-7 7 7 7",
    "house": "M7 22L24 8l17 14 M11 20v20h26V20 M20 40V28h8v12",
    "tower": "M12 39l3-23h-3V8h6v5h4V8h5v5h4V8h5v8h-3l3 23z M22 25h4",
    "mill": "M13 39l5-23h12l5 23z M9 8l29 25 M38 8L9 33",
    "shelter": "M5 39l19-29 19 29z M18 39l6-12 6 12",
    "shop": "M7 21l4-11h26l4 11z M11 21v18h26V21 M21 39V29h9v10 M18 11l-2 10m14-10 2 10",
    "dock": "M9 12h24v19H9z M15 12v19m6-19v19m6-19v19 M5 39q4-4 9 0t9 0t9 0t9 0",
    "castle": "M7 39V15h6v6h5V8h5v6h3V8h5v13h5v-6h5v24z M20 39v-8q4-7 8 0v8",
    "wall": "M5 39V16h7v-6h7v6h10v-6h7v6h7v23z M5 27h38 M15 27v12m17-12v12m-9-22v10",
    "gate": "M8 39V11h32v28 M15 39V26a9 9 0 0 1 18 0v13 M20 26v13m8-13v13",
    "book": "M24 13q-8-7-17-3v26q9-4 17 3 8-7 17-3V10q-9-4-17 3z M24 13v26",
    "abbey": "M10 40V25l14-13 14 13v15z M24 5v11m-4-7h8 M20 40V29h8v11",
    "wonder": "M5 39h38M9 33h30M12 27h24M15 21h18M18 15h12M24 7v8",
    "move": "M24 6v36M6 24h36 M19 11l5-5 5 5m-10 26 5 5 5-5M11 19l-5 5 5 5m26-10 5 5-5 5",
    "sword": "M9 39l8-8 M12 25l11 11 M17 30L32 11l8-3-3 8-18 16",
    "target": "M24 6v8m0 20v8M6 24h8m20 0h8 M38 24a14 14 0 1 1-28 0 14 14 0 1 1 28 0 M24 24v1",
    "loop": "M10 20a15 15 0 0 1 26-7l4 6 M40 10v9h-9 M38 28a15 15 0 0 1-26 7l-4-6 M8 38v-9h9",
    "stop": "M11 11h26v26H11z",
    "shield": "M24 6l15 6v12q-1 11-15 17-14-6-15-17V12z M24 14v17",
    "in": "M7 10h34v28H7 M5 24h24m-7-7 7 7-7 7",
    "out": "M22 10H7v28h15 M17 24h26m-7-7 7 7-7 7",
    "trash": "M10 13h28 M18 13V8h12v5 M13 13l2 27h18l2-27 M20 21v11m8-11v11",
    "bow": "M16 7q25 17 0 34z M8 24h34l-6-6m6 6-6 6",
    "horse": "M10 39l5-19 11-9 1-6 12 12-2 9-10-3-4 16z M30 17v1",
    "ship": "M6 29h36l-8 10H14z M24 7v22 M25 9l13 14H25 M21 12L10 23h11",
    "siege": "M9 33h30M14 33l9-18 9 18 M7 23l32-13m-4 2 3 9 M17 38h1m13 0h1",
    "relic": "M13 11h22l-4 13-7 5-7-5z M24 29v8m-9 2h18 M20 17h8",
    "pin": "M24 42L12 26a14 14 0 1 1 24 0z M28 20a4 4 0 1 1-8 0 4 4 0 1 1 8 0",
    "map": "M6 11l12 4 12-4 12 4v23l-12-4-12 4-12-4z M18 15v23m12-27v23",
    "link": "M21 27l6-6 M18 31l-4 4a6 6 0 0 1-9-9l10-10a6 6 0 0 1 9 0 M30 17l4-4a6 6 0 0 1 9 9L33 32a6 6 0 0 1-9 0",
    "network": "M19 7h10v10H19z M7 32h10v10H7z M31 32h10v10H31z M24 17v8m-12 7v-7h24v7",
    "layers": "M5 19l19-11 19 11-19 11z M5 27l19 11 19-11",
}

# Each entry is semantic_id:glyph or semantic_id:base+badge.
SECTIONS = {
    "common": """pause:pause resume:play settings:gear save:disk load:folder back:back confirm:check
        cancel:cross exit:door chat:chat objectives:flag tech_tree:tree statistics:chart match_menu:menu
        simulation_speed:speed control_editor:edit hide_ui:eye+slash show_ui:eye help:help
        notifications:bell alert_bell:bell+flag""",
    "selection": """select_unit:person select_multiple:person+person selection_box:box
        select_same_type:box+person selection_add:person+plus selection_remove:person+minus
        clear_selection:box+cross idle_villager:person+pause idle_military:sword+pause
        focus_selection:target+person next_notification:bell+pin select_army:shield+sword
        all_town_centers:castle+box all_barracks:tower+box all_stables:horse+box
        all_archery_ranges:bow+box all_castles:castle+shield""",
    "economy": """food:bread wood:wood gold:gold stone:stone population:person+chart villagers:person+house
        gather:basket hunt:bow+target fish:fish mine:tools+stone chop_wood:wood+tools farm:crop
        repair:hammer deposit:basket+in trade:arrows buy:gold+in sell:gold+out
        tribute:gold+arrows shelter:house+in back_to_work:house+out""",
    "construction": """economic_buildings:house+basket military_buildings:castle+sword house:house
        town_center:castle+flag mill:mill lumber_camp:shelter+wood mining_camp:shelter+stone
        build_farm:crop+hammer market:shop dock:dock barracks:tower+sword archery_range:tower+bow
        stable:house+horse siege_workshop:house+siege castle:castle tower:tower wall:wall gate:gate
        blacksmith:house+hammer university:book+house monastery:abbey wonder:wonder
        placement_valid:house+check placement_invalid:house+cross queue_building:house+plus""",
    "military": """move:move attack:sword attack_ground:target+sword patrol:loop stop:stop
        hold_position:pin+stop defend:shield follow:pin+arrows guard:shield+person retreat:back+shield
        rally:flag+pin disperse:arrows+cross garrison:in ungarrison:out delete_unit:trash""",
    "cavalry": "fast_move:horse+speed",
    "archers": "ranged_attack:bow choose_target:target",
    "naval": """naval_move:ship+move transport:ship embark:ship+in disembark:ship+out
        sea_trade:ship+arrows naval_attack:ship+sword""",
    "siege": "attack_building:castle+target deploy:siege+out pack:siege+in",
    "monks": "heal:plus+person convert:person+arrows pick_relic:relic+in deposit_relic:relic+out context_order:target+arrows",
    "formations": """formation_line:line formation_column:column formation_box:square formation_staggered:staggered
        formation_flank:flank formation_spread:spread formation_compact:compact formation_locked:square+check
        formation_disband:line+cross stance_aggressive:sword+plus stance_defensive:shield+check
        stance_hold:shield+pin stance_no_attack:sword+cross""",
    "diplomacy": "diplomacy:shield+arrows ally:shield+plus neutral:shield+minus enemy:shield+cross",
    "technologies": "research:book+gear advance_age:tree+plus",
    "groups": """group_1:1 group_2:2 group_3:3 group_4:4 group_5:5 group_6:6 group_7:7
        group_8:8 group_9:9 group_10:10 expand_groups:layers+plus assign_group:layers+check""",
    "map": "zoom_in:target+plus zoom_out:target+minus minimap:map minimap_expand:map+box marker:pin saved_position:pin+disk",
    "multiplayer": "multiplayer:network host:network+plus join:network+in room_code:link ready:flag+check disconnect:link+cross",
    "campaigns": "campaign:book+flag mission_previous:book+back mission_next:book+play",
    "scenario_editor": """scenario_editor:map+edit terrain:map+crop place_unit:person+pin
        triggers:flag+gear player_settings:person+gear test_scenario:map+play""",
}

DOTS = {
    "line": [(8, 24), (19, 24), (29, 24), (40, 24)],
    "column": [(24, 8), (24, 19), (24, 29), (24, 40)],
    "square": [(13, 13), (35, 13), (13, 35), (35, 35)],
    "staggered": [(8, 16), (19, 32), (29, 16), (40, 32)],
    "flank": [(7, 14), (14, 34), (34, 34), (41, 14)],
    "spread": [(8, 9), (40, 9), (24, 24), (8, 39), (40, 39)],
    "compact": [(18, 18), (30, 18), (18, 30), (30, 30)],
}

DIGITS = ("abcedf", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgecd", "abc", "abcdefg", "abfgcd")
SEGMENTS = dict(zip("abcdefg", ("M0 0h10", "M10 0v9", "M10 9v9", "M0 18h10", "M0 9v9", "M0 0v9", "M0 9h10")))

# Shared actions have one drawing. These names identify the same control in other contexts.
ALIASES = {
    "build_farm_context": "build_farm",
    "select_monastery": "monastery",
    "sea_fishing": "fish",
    "naval_patrol": "patrol",
    "naval_repair": "repair",
    "siege_repair": "repair",
    "cavalry_attack": "attack",
    "archer_retreat": "retreat",
    "latest_event": "next_notification",
}
