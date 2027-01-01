# -*- coding: utf-8 -*-
"""异环全能助手：Windows 安全悬浮面板原型。
不注入游戏、不读取/修改游戏进程内存、不修改游戏文件。
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json, os, ctypes, webbrowser
import ctypes.wintypes

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(APP_DIR, "user_data.json")
WM_HOTKEY, MOD_NOREPEAT, VK_F8 = 0x0312, 0x4000, 0x77

DEFAULT_DATA = {
    "notes": [
        {
            "title": "每日必做（05:00刷新）",
            "body": "优先做：登录游戏、赠送任意角色礼物、消费一次方斯、击败5个敌人、提升一次弧盘等级。玩家共建清单标注每项20活跃点，合计100点。具体以游戏内探索指津为准。\n\n顺手做：收取一咖舍收益；按培养计划消耗本性像素；处理城市事件和同城派送。"
        },
        {
            "title": "1.6版本提醒",
            "body": "当前资料基准：1.6版本「绯愿的终幕曲」。近期新角色包括妮夏、绘莉，伊洛伊、残虹复刻。卡池时间和活动奖励会变化，抽取前请以游戏内棋盘与官方公告为准。\n官方公告：https://yh.wanmei.com/m/"
        },
        {
            "title": "新手开荒建议",
            "body": "1. 优先推进正篇主线，逐步解锁城市和养成系统。\n2. 每天先完成每日活跃点，领取每日奖励。\n3. 集中培养一支常用队伍，不要平均升级全部角色。\n4. 本性像素优先投入主力急需的突破、技能或装备材料。\n5. 探索按区域清理谕石、赠礼、观景点和异象委托，减少重复跑图。\n6. 角色强度与配队会随版本变化，别照搬旧榜单。"
        },
        {
            "title": "配队基础",
            "body": "先确定主要输出，再围绕其环合反应、属性和技能机制补充副输出、增益/辅助与生存位。不要只看稀有度，也要考虑技能循环和已有弧盘、卡带。\n完整配队工具见「角色配队」页的在线配队攻略。"
        },
        {
            "title": "探索收集说明",
            "body": "玩家共建互动地图当前列出约858个点位，包含环境宝箱、谕石、「21的赠礼」、观景点、异象委托等。覆盖桥间地、未闻浦、绘空町、米格尔区、新赫兰德区、泊暮区、向阳岛、噗卡乐园、M10区。精确位置请以在线地图为准。"
        }
    ],
    "characters": [
        {
            "name": "曳尔沐",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "黑羽",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "明音凛",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "哈尼娅",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "残虹",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "阿德勒",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "法帝娅",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "娜娜莉",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "早雾",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "卡厄斯",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "小吱",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "安魂曲",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "翳",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "真红",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "伊洛伊",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "零",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "海月",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "哈索尔",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "浔",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "达芙蒂尔",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "埃德嘉",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "薄荷",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "九原",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "白藏",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        },
        {
            "name": "灵可",
            "role": "当前角色图鉴收录",
            "build": "详细属性、技能、觉醒、共鸣与推荐装备请点击上方「打开完整角色图鉴」查看。"
        }
    ],
    "routes": [
        {
            "name": "桥间地收集",
            "area": "桥间地 · 142个点位",
            "steps": "打开上方互动地图，选择本区域，再按谕石、宝箱、赠礼、观景点、异象委托等分类逐项标记。精确点位以在线地图为准。"
        },
        {
            "name": "未闻浦收集",
            "area": "未闻浦 · 67个点位",
            "steps": "打开上方互动地图，选择本区域，再按谕石、宝箱、赠礼、观景点、异象委托等分类逐项标记。精确点位以在线地图为准。"
        },
        {
            "name": "绘空町收集",
            "area": "绘空町 · 152个点位",
            "steps": "打开上方互动地图，选择本区域，再按谕石、宝箱、赠礼、观景点、异象委托等分类逐项标记。精确点位以在线地图为准。"
        },
        {
            "name": "米格尔区收集",
            "area": "米格尔区 · 131个点位",
            "steps": "打开上方互动地图，选择本区域，再按谕石、宝箱、赠礼、观景点、异象委托等分类逐项标记。精确点位以在线地图为准。"
        },
        {
            "name": "新赫兰德区收集",
            "area": "新赫兰德区 · 154个点位",
            "steps": "打开上方互动地图，选择本区域，再按谕石、宝箱、赠礼、观景点、异象委托等分类逐项标记。精确点位以在线地图为准。"
        },
        {
            "name": "泊暮区收集",
            "area": "泊暮区 · 107个点位",
            "steps": "打开上方互动地图，选择本区域，再按谕石、宝箱、赠礼、观景点、异象委托等分类逐项标记。精确点位以在线地图为准。"
        },
        {
            "name": "向阳岛收集",
            "area": "向阳岛 · 33个点位",
            "steps": "打开上方互动地图，选择本区域，再按谕石、宝箱、赠礼、观景点、异象委托等分类逐项标记。精确点位以在线地图为准。"
        },
        {
            "name": "噗卡乐园收集",
            "area": "噗卡乐园 · 43个点位",
            "steps": "打开上方互动地图，选择本区域，再按谕石、宝箱、赠礼、观景点、异象委托等分类逐项标记。精确点位以在线地图为准。"
        },
        {
            "name": "M10区收集",
            "area": "M10区 · 1个点位",
            "steps": "打开上方互动地图，选择本区域，再按谕石、宝箱、赠礼、观景点、异象委托等分类逐项标记。精确点位以在线地图为准。"
        }
    ],
    "materials": [
        {
            "name": "主力角色等级培养",
            "owned": 0,
            "needed": 1
        },
        {
            "name": "主力角色技能培养",
            "owned": 0,
            "needed": 1
        },
        {
            "name": "主力弧盘强化",
            "owned": 0,
            "needed": 1
        },
        {
            "name": "每日活跃点",
            "owned": 0,
            "needed": 100
        }
    ]
}

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            for key, value in DEFAULT_DATA.items():
                data.setdefault(key, value)
            # Upgrade the original empty-template data while preserving user-written notes.
            if data.get("characters") and data["characters"][0].get("name") == "角色资料待补充":
                data["characters"] = DEFAULT_DATA["characters"]
            if data.get("routes") and data["routes"][0].get("name") == "探索路线模板":
                data["routes"] = DEFAULT_DATA["routes"]
            if data.get("materials") and data["materials"][0].get("name") == "材料名称待填写":
                data["materials"] = DEFAULT_DATA["materials"]
            if data.get("notes") and {n.get("title") for n in data["notes"]} <= {"开荒提醒", "资料说明"}:
                data["notes"] = DEFAULT_DATA["notes"]
            return data
        except Exception:
            pass
    return json.loads(json.dumps(DEFAULT_DATA, ensure_ascii=False))

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

class Assistant:
    def __init__(self, root):
        self.root, self.data = root, load_data()
        self.root.title("异环全能助手 · PC 安全悬浮版")
        self.root.geometry("760x570+80+80")
        self.root.minsize(620, 440)
        self.root.configure(bg="#111827")
        self.root.attributes("-topmost", True)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.bind("<Escape>", lambda e: self.hide())
        self.root.bind("<F8>", lambda e: self.toggle())
        self.register_hotkey()
        self.poll_hotkey()
        self.build()
        self.refresh_all()

    def register_hotkey(self):
        self.hotkey_ok = False
        if os.name == "nt":
            try:
                self.hotkey_ok = bool(ctypes.windll.user32.RegisterHotKey(None, 1, MOD_NOREPEAT, VK_F8))
            except Exception:
                pass

    def poll_hotkey(self):
        if os.name == "nt" and self.hotkey_ok:
            msg = ctypes.wintypes.MSG()
            while ctypes.windll.user32.PeekMessageW(ctypes.byref(msg), None, WM_HOTKEY, WM_HOTKEY, 1):
                if msg.message == WM_HOTKEY:
                    self.toggle()
        self.root.after(120, self.poll_hotkey)

    def build(self):
        top = tk.Frame(self.root, bg="#172235")
        top.pack(fill="x")
        tk.Label(top, text="◈  异环全能助手", fg="#f8fafc", bg="#172235",
                 font=("Microsoft YaHei UI", 14, "bold")).pack(side="left", padx=16, pady=10)
        tk.Label(top, text="安全悬浮版 · F8 显示/隐藏", fg="#9fb3c8", bg="#172235",
                 font=("Microsoft YaHei UI", 9)).pack(side="left", padx=8)
        tk.Button(top, text="隐藏  —", command=self.hide, bg="#26364d", fg="white",
                  relief="flat", padx=12).pack(side="right", padx=12, pady=8)
        notice = tk.Frame(self.root, bg="#302b1d")
        notice.pack(fill="x", padx=12, pady=(10, 6))
        tk.Label(notice, text="安全模式：不注入游戏、不读写进程、不修改游戏文件。此窗口是置顶伴侣面板，并非游戏客户端内部插件。",
                 bg="#302b1d", fg="#f6d58a", wraplength=710, justify="left",
                 font=("Microsoft YaHei UI", 9)).pack(anchor="w", padx=10, pady=8)
        style = ttk.Style()
        try: style.theme_use("clam")
        except Exception: pass
        style.configure("TNotebook", background="#111827", borderwidth=0)
        style.configure("TNotebook.Tab", background="#26364d", foreground="#e5edf7",
                        padding=(16, 8), font=("Microsoft YaHei UI", 9))
        style.map("TNotebook.Tab", background=[("selected", "#2563eb")],
                  foreground=[("selected", "#ffffff")])
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=6)
        self.guide_tab = tk.Frame(self.tabs, bg="#111827")
        self.char_tab = tk.Frame(self.tabs, bg="#111827")
        self.map_tab = tk.Frame(self.tabs, bg="#111827")
        self.material_tab = tk.Frame(self.tabs, bg="#111827")
        self.screenshot_tab = tk.Frame(self.tabs, bg="#111827")
        for tab, name in [(self.guide_tab,"攻略笔记"),(self.char_tab,"角色配队"),
                          (self.map_tab,"地图路线"),(self.material_tab,"养成规划"),
                          (self.screenshot_tab,"截图记录")]:
            self.tabs.add(tab, text=name)
        self.build_notes(); self.build_characters(); self.build_routes()
        self.build_materials(); self.build_screenshot()
        footer = tk.Frame(self.root, bg="#111827")
        footer.pack(fill="x", padx=14, pady=(0, 8))
        tk.Label(footer, text="本地数据保存在程序同目录 user_data.json · 内容可自行编辑",
                 bg="#111827", fg="#7f91a8", font=("Microsoft YaHei UI", 8)).pack(side="left")
        tk.Button(footer, text="保存", command=self.save_all, bg="#2563eb", fg="white",
                  relief="flat", padx=16).pack(side="right")

    def section_label(self, parent, text):
        tk.Label(parent, text=text, bg="#111827", fg="#e7eef8",
                 font=("Microsoft YaHei UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 6))

    def make_text(self, parent, height=8):
        return tk.Text(parent, height=height, bg="#1b293b", fg="#e5edf7",
                       insertbackground="white", relief="flat", wrap="word",
                       font=("Microsoft YaHei UI", 10), padx=10, pady=8)

    def build_notes(self):
        self.section_label(self.guide_tab, "实用攻略库与个人笔记")
        bar = tk.Frame(self.guide_tab, bg="#111827"); bar.pack(fill="x", padx=14)
        self.note_title = tk.Entry(bar, bg="#1b293b", fg="white", insertbackground="white",
                                   relief="flat", font=("Microsoft YaHei UI", 10))
        self.note_title.pack(side="left", fill="x", expand=True, ipady=7, padx=(0,8))
        self.note_title.insert(0, "新笔记标题")
        tk.Button(bar, text="添加笔记", command=self.add_note, bg="#2563eb", fg="white",
                  relief="flat", padx=12).pack(side="right")
        self.note_list = tk.Listbox(self.guide_tab, height=5, bg="#1b293b", fg="#e5edf7",
                                    selectbackground="#2563eb", relief="flat")
        self.note_list.pack(fill="x", padx=14, pady=8)
        self.note_list.bind("<<ListboxSelect>>", self.open_note)
        self.note_body = self.make_text(self.guide_tab, 8)
        self.note_body.pack(fill="both", expand=True, padx=14, pady=(0,12))

    def build_characters(self):
        self.section_label(self.char_tab, "角色 / 武器 / 配队资料库（25名角色）")
        tk.Label(self.char_tab, text="已预置25名角色名单；详细技能、数值与配装请打开在线图鉴核对。",
                 bg="#111827", fg="#9fb3c8").pack(anchor="w", padx=14)
        tk.Button(self.char_tab, text="打开完整角色图鉴", command=lambda: webbrowser.open("https://mygamewiki.com/gallery/characters.html"), bg="#2563eb", fg="white", relief="flat", padx=12).pack(anchor="w", padx=14, pady=6)
        tk.Button(self.char_tab, text="打开在线配队攻略", command=lambda: webbrowser.open("https://mygamewiki.com/gallery/teams.html"), bg="#26364d", fg="white", relief="flat", padx=12).pack(anchor="w", padx=14, pady=2)
        self.char_list = tk.Listbox(self.char_tab, height=8, bg="#1b293b", fg="#e5edf7",
                                    selectbackground="#2563eb", relief="flat")
        self.char_list.pack(fill="x", padx=14, pady=8)
        self.char_list.bind("<<ListboxSelect>>", self.open_character)
        self.char_detail = self.make_text(self.char_tab, 10)
        self.char_detail.pack(fill="both", expand=True, padx=14, pady=(0,8))
        tk.Button(self.char_tab, text="保存当前资料", command=self.save_character,
                  bg="#2563eb", fg="white", relief="flat", padx=12).pack(anchor="e", padx=14, pady=(0,10))

    def build_routes(self):
        self.section_label(self.map_tab, "探索路线与收集清单")
        tk.Label(self.map_tab, text="已预置9个区域的收集清单。精确点位请打开在线互动地图查看。",
                 bg="#111827", fg="#9fb3c8").pack(anchor="w", padx=14)
        tk.Button(self.map_tab, text="打开858个点位互动地图", command=lambda: webbrowser.open("https://mygamewiki.com/guides/index.html"), bg="#2563eb", fg="white", relief="flat", padx=12).pack(anchor="w", padx=14, pady=6)
        self.route_list = tk.Listbox(self.map_tab, height=7, bg="#1b293b", fg="#e5edf7",
                                     selectbackground="#2563eb", relief="flat")
        self.route_list.pack(fill="x", padx=14, pady=8)
        self.route_list.bind("<<ListboxSelect>>", self.open_route)
        self.route_detail = self.make_text(self.map_tab, 12)
        self.route_detail.pack(fill="both", expand=True, padx=14, pady=(0,12))

    def build_materials(self):
        self.section_label(self.material_tab, "养成规划（可自行修改目标数量）")
        tk.Label(self.material_tab, text="先跟踪主力角色、技能、弧盘和每日活跃点；具体材料名称按角色图鉴及游戏内掉落填写。", bg="#111827", fg="#9fb3c8", wraplength=680, justify="left").pack(anchor="w", padx=14)
        self.mat_list = tk.Listbox(self.material_tab, height=10, bg="#1b293b", fg="#e5edf7",
                                   selectbackground="#2563eb", relief="flat")
        self.mat_list.pack(fill="x", padx=14, pady=8)
        self.mat_list.bind("<<ListboxSelect>>", self.open_material)
        form = tk.Frame(self.material_tab, bg="#111827"); form.pack(fill="x", padx=14, pady=8)
        self.mat_name = tk.Entry(form, bg="#1b293b", fg="white", insertbackground="white", relief="flat")
        self.mat_owned = tk.Entry(form, width=10, bg="#1b293b", fg="white", insertbackground="white", relief="flat")
        self.mat_needed = tk.Entry(form, width=10, bg="#1b293b", fg="white", insertbackground="white", relief="flat")
        for widget, label in [(self.mat_name,"材料名称"),(self.mat_owned,"已有数量"),(self.mat_needed,"目标数量")]:
            tk.Label(form, text=label, bg="#111827", fg="#9fb3c8").pack(side="left", padx=(0,4))
            widget.pack(side="left", padx=(0,10), ipady=6)
        tk.Button(self.material_tab, text="添加材料 / 更新", command=self.add_material,
                  bg="#2563eb", fg="white", relief="flat", padx=12).pack(anchor="e", padx=14)
        self.mat_result = tk.Label(self.material_tab, text="选择材料查看还差多少。",
                                   bg="#111827", fg="#d6e4f5", font=("Microsoft YaHei UI", 11))
        self.mat_result.pack(anchor="w", padx=14, pady=14)

    def build_screenshot(self):
        self.section_label(self.screenshot_tab, "截图记录与问题描述")
        tk.Label(self.screenshot_tab, text="选择游戏截图后，记录文件路径并填写问题。此版本不上传图片，也不自动识别画面。",
                 bg="#111827", fg="#9fb3c8", wraplength=690, justify="left").pack(anchor="w", padx=14)
        self.screenshot_path = tk.StringVar(value="尚未选择截图")
        tk.Label(self.screenshot_tab, textvariable=self.screenshot_path, bg="#1b293b",
                 fg="#d6e4f5", wraplength=680, justify="left", padx=10, pady=12).pack(fill="x", padx=14, pady=12)
        tk.Button(self.screenshot_tab, text="选择截图文件", command=self.choose_screenshot,
                  bg="#2563eb", fg="white", relief="flat", padx=14).pack(anchor="w", padx=14)
        self.question = self.make_text(self.screenshot_tab, 9)
        self.question.pack(fill="both", expand=True, padx=14, pady=12)
        self.question.insert("1.0", "描述当前任务、谜题或卡住的位置……")

    def refresh_all(self):
        for widget, values in [
            (self.note_list, [n["title"] for n in self.data["notes"]]),
            (self.char_list, [c["name"] for c in self.data["characters"]]),
            (self.route_list, [r["name"] + "  ·  " + r["area"] for r in self.data["routes"]]),
            (self.mat_list, [f'{m["name"]}  |  {m["owned"]}/{m["needed"]}' for m in self.data["materials"]])
        ]:
            widget.delete(0, "end")
            for value in values: widget.insert("end", value)
        # Show useful content immediately instead of leaving every detail pane blank.
        if self.note_list.size():
            self.note_list.selection_set(0); self.open_note()
        if self.char_list.size():
            self.char_list.selection_set(0); self.open_character()
        if self.route_list.size():
            self.route_list.selection_set(0); self.open_route()
        if self.mat_list.size():
            self.mat_list.selection_set(0); self.open_material()

    def add_note(self):
        title = self.note_title.get().strip()
        if not title: messagebox.showinfo("提示", "先填写笔记标题。"); return
        self.data["notes"].append({"title": title, "body": ""})
        self.refresh_all(); self.note_list.selection_set("end")
        self.note_body.delete("1.0", "end"); self.save_all()

    def open_note(self, _=None):
        sel = self.note_list.curselection()
        if sel:
            self.note_body.delete("1.0", "end")
            self.note_body.insert("1.0", self.data["notes"][sel[0]]["body"])

    def add_material(self):
        name = self.mat_name.get().strip()
        if not name: messagebox.showinfo("提示", "请填写材料名称。"); return
        try: owned, needed = int(self.mat_owned.get() or 0), int(self.mat_needed.get() or 0)
        except ValueError: messagebox.showerror("输入错误", "数量必须是整数。"); return
        found = next((m for m in self.data["materials"] if m["name"] == name), None)
        if found: found.update({"owned":owned, "needed":needed})
        else: self.data["materials"].append({"name":name, "owned":owned, "needed":needed})
        self.refresh_all()
        self.mat_result.config(text=f"{name}：还需要 {max(0,needed-owned)}")
        self.save_all()

    def open_material(self, _=None):
        sel = self.mat_list.curselection()
        if not sel: return
        m = self.data["materials"][sel[0]]
        for widget, value in [(self.mat_name,m["name"]),(self.mat_owned,str(m["owned"])),(self.mat_needed,str(m["needed"]))]:
            widget.delete(0,"end"); widget.insert(0,value)
        self.mat_result.config(text=f'{m["name"]}：还需要 {max(0,m["needed"]-m["owned"])}')

    def open_character(self, _=None):
        sel = self.char_list.curselection()
        if sel:
            c = self.data["characters"][sel[0]]
            self.char_detail.delete("1.0","end")
            self.char_detail.insert("1.0", f'角色：{c["name"]}\n定位：{c["role"]}\n培养与配队：{c["build"]}')

    def save_character(self):
        sel = self.char_list.curselection()
        if not sel: messagebox.showinfo("提示","请先选择一个角色条目。"); return
        c = self.data["characters"][sel[0]]
        c["build"] = self.char_detail.get("1.0","end").strip()
        self.save_all()

    def open_route(self, _=None):
        sel = self.route_list.curselection()
        if sel:
            r = self.data["routes"][sel[0]]
            self.route_detail.delete("1.0","end")
            self.route_detail.insert("1.0", f'路线：{r["name"]}\n区域：{r["area"]}\n\n{r["steps"]}')

    def choose_screenshot(self):
        path = filedialog.askopenfilename(title="选择游戏截图",
            filetypes=[("图片文件","*.png *.jpg *.jpeg *.bmp *.webp"),("所有文件","*.*")])
        if path: self.screenshot_path.set(path)

    def save_all(self):
        sel = self.note_list.curselection()
        if sel: self.data["notes"][sel[0]]["body"] = self.note_body.get("1.0","end").strip()
        save_data(self.data); self.refresh_all()
        messagebox.showinfo("已保存","你的攻略笔记和规划已保存到本软件目录。")

    def toggle(self):
        if self.root.state() == "withdrawn":
            self.root.deiconify(); self.root.attributes("-topmost", True); self.root.lift()
        else: self.hide()

    def hide(self): self.root.withdraw()

    def save_silent(self):
        try:
            sel = self.note_list.curselection()
            if sel: self.data["notes"][sel[0]]["body"] = self.note_body.get("1.0","end").strip()
            save_data(self.data)
        except Exception: pass

    def close(self):
        self.save_silent()
        if os.name == "nt" and self.hotkey_ok:
            try: ctypes.windll.user32.UnregisterHotKey(None, 1)
            except Exception: pass
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = Assistant(root)
    root.mainloop()
