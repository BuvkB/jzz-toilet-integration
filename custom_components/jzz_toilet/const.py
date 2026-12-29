from __future__ import annotations

DOMAIN = "jzz_toilet"

CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_SCAN_INTERVAL = 5

PLATFORMS = ["switch", "button", "select", "sensor", "binary_sensor"]

# (code, name_in_gateway, dp_id, label, entity_category, icon)
SWITCHES = [
    ("flip_lid", "开合上盖", 3, "开合上盖", None, "mdi:toilet"),
    ("flip_ring", "开合座圈", 4, "开合座圈", None, "mdi:arrow-expand-vertical"),
    ("foam", "泡沫盾", 104, "泡沫盾", None, "mdi:water"),
    ("light", "光感夜灯", 8, "光感夜灯", None, "mdi:lightbulb-night"),
    ("sound", "提示音", 107, "提示音", None, "mdi:volume-high"),
    ("sterilize", "陶瓷内杀菌", 126, "陶瓷内杀菌", "config", "mdi:uv-light"),
    ("ceramics_autoclean", "陶瓷内自洁", 137, "陶瓷内自洁", "config", "mdi:sparkles"),
    ("economize", "节电", 10, "节电", "config", "mdi:leaf"),
    ("deodorization", "自动除臭", 6, "自动除臭", "config", "mdi:air-purifier"),
    ("auto_foam", "自动发泡", 105, "自动发泡", "config", "mdi:soap"),
    ("dry_flush", "烘干前冲水", 106, "烘干前冲水", "config", "mdi:water-flush"),
    ("pre_flush", "自动润圈", 108, "自动润圈", "config", "mdi:circle-outline"),
    ("auto_temp", "四季温感", 110, "四季温感", "config", "mdi:thermometer-auto"),
    ("knob_light", "旋钮灯光", 109, "旋钮灯光", "config", "mdi:circle-edit-outline"),
    ("smart_flush", "智慧冲", 139, "智慧冲", "config", "mdi:water-sync"),
]

# (code, name_in_gateway, dp_id, label, icon)
BUTTONS = [
    ("full_flush", "大冲", 112, "大冲", "mdi:water-flush"),
    ("half_flush", "小冲", 113, "小冲", "mdi:water"),
    ("stop", "停止", 135, "停止", "mdi:stop-circle"),
    ("hip_wash", "臀洗", 117, "臀洗", "mdi:shower-head"),
    ("femal_wash", "妇洗", 118, "妇洗", "mdi:shower-head-outline"),
    ("child_wash", "童洗", 119, "童洗", "mdi:baby"),
    ("pulse_wash", "脉冲洗", 120, "脉冲洗", "mdi:pulse"),
    ("oscillate_wash", "移动清洗", 121, "移动清洗", "mdi:arrow-left-right"),
    ("massage_wash", "冷热按摩", 116, "冷热按摩", "mdi:spa"),
    ("dry", "暖风烘干", 123, "暖风烘干", "mdi:fan"),
    ("hip_dry", "清洗后烘干", 122, "清洗后烘干", "mdi:air-conditioner"),
    ("oscillate_dry", "移动烘干", 130, "移动烘干", "mdi:fan-chevron-up"),
    ("nozzle_clean", "喷嘴清洗", 9, "喷嘴清洗", "mdi:spray-bottle"),
    ("auto_cleaning", "自清洁", 140, "自清洁", "mdi:broom"),
]

# code: (gateway_name, dp_id, label, ranges, labels, icon, entity_category)
SELECTS = {
    "seat_temp": ("座圈温度", 102, "座圈温度", ["close","30","32","34","36","38"], ["关闭","30℃","32℃","34℃","36℃","38℃"], "mdi:thermometer", None),
    "wash_tem": ("清洗水温", 101, "清洗水温", ["close","level1","level2","level3","level4","level5"], ["关","1档","2档","3档","4档","5档"], "mdi:thermometer-water", None),
    "clean_level": ("清洗强度", 18, "清洗强度", ["level_1","level_2","level_3"], ["1档","2档","3档"], "mdi:speedometer", None),
    "clean_pos": ("清洗位置", 19, "清洗位置", ["pos_1","pos_2","pos_3","pos_4","pos_5"], ["1档","2档","3档","4档","5档"], "mdi:target", None),
    "air_temp": ("烘干风温", 103, "烘干风温", ["close","level1","level2","level3","level4","level5"], ["关","1档","2档","3档","4档","5档"], "mdi:thermometer-lines", None),
    "dry_level": ("烘干强度", 128, "烘干强度", ["level1","level2","level3"], ["1档","2档","3档"], "mdi:fan", "config"),
    "dry_pos": ("烘干位置", 129, "烘干位置", ["pos1","pos2","pos3"], ["1档","2档","3档"], "mdi:target", "config"),
    "atmosphere_level": ("氛围灯颜色", 127, "氛围灯颜色", ["blue_green","autumn_orange","winter_white","ice_blue","close"], ["青绿","秋橙","银白","冰蓝","关闭"], "mdi:palette", None),
    "offseart_lid_flush": ("离座关盖冲水", 111, "离座关盖冲水", ["L1","L2","G1","G2"], ["不关盖不冲水","只冲水不关盖","关盖冲水","关盖冲水后开盖"], "mdi:toilet-portable", "config"),
    "microwave_level": ("微波感应距离", 124, "微波感应距离", ["close","level1","level2","level3"], ["关闭","1档","2档","3档"], "mdi:radar", "config"),
    "deodorization_level": ("自动除臭强度", 125, "自动除臭强度", ["close","level1","level2"], ["关闭","1档","2档"], "mdi:air-filter", "config"),
}

# code used by /dp (DpTable.byName matches name or code). Map code->gateway Chinese name:
CODE_TO_NAME = {
    "flip_lid":"开合上盖","flip_ring":"开合座圈","full_flush":"大冲","half_flush":"小冲",
    "hip_wash":"臀洗","femal_wash":"妇洗","child_wash":"童洗","stop":"停止",
    "oscillate_wash":"移动清洗","massage_wash":"冷热按摩","pulse_wash":"脉冲洗",
    "hip_dry":"清洗后烘干","oscillate_dry":"移动烘干","dry":"暖风烘干","foam":"泡沫盾",
    "seat_temp":"座圈温度","wash_tem":"清洗水温","clean_level":"清洗强度","clean_pos":"清洗位置",
    "air_temp":"烘干风温","dry_level":"烘干强度","dry_pos":"烘干位置",
    "atmosphere_level":"氛围灯颜色","light":"光感夜灯","economize":"节电","deodorization":"自动除臭",
    "sound":"提示音","dry_flush":"烘干前冲水","auto_foam":"自动发泡","pre_flush":"自动润圈",
    "auto_temp":"四季温感","knob_light":"旋钮灯光","sterilize":"陶瓷内杀菌",
    "ceramics_autoclean":"陶瓷内自洁","nozzle_clean":"喷嘴清洗","auto_cleaning":"自清洁",
    "smart_flush":"智慧冲","offseart_lid_flush":"离座关盖冲水","microwave_level":"微波感应距离",
    "deodorization_level":"自动除臭强度","seat":"是否落座","foam_test":"泡沫盾状态",
    "filter_remind":"滤芯提醒","filter_zero":"滤芯清零",
}

NAME_TO_CODE = {v: k for k, v in CODE_TO_NAME.items()}

# (code, gateway_name, dp_id, label, device_class, icon)
BINARY_SENSORS = [
    ("seat", "是否落座", 114, "落座感应", "occupancy", None),
    ("foam_test", "泡沫盾状态", 133, "泡沫盾液位/状态", None, "mdi:cup-water"),
]

WORK_MODES = [
    ("hip_wash", "臀洗中"),
    ("femal_wash", "妇洗中"),
    ("child_wash", "童洗中"),
    ("pulse_wash", "脉冲洗中"),
    ("oscillate_wash", "移动清洗中"),
    ("massage_wash", "冷热按摩中"),
    ("dry", "暖风烘干中"),
    ("hip_dry", "清洗后烘干中"),
    ("oscillate_dry", "移动烘干中"),
    ("nozzle_clean", "喷嘴清洗中"),
    ("full_flush", "大冲中"),
    ("half_flush", "小冲中"),
]
