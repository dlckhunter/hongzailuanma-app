import random
import string
import sys
from PySide6.QtCore import QPoint, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QSizeGrip,
    QVBoxLayout,
    QWidget,
)

# 固定种子：确保与旧版映射表完全互通
MAPPING_SEED = 20260412

I18N = {
    "zh": {
        "win_title": "宏仔乱码转换器 v1.0",
        "banner_title": "★ 宏仔乱码转换器 ★",
        "banner_sub": "HONGZAI GARBLE CONVERTER v1.0",
        "dir_header": "【 转换方向 / Direction 】",
        "auto": "自动判断",
        "encode": "原文 → 乱码",
        "decode": "乱码 → 原文",
        "include_en": "同时转换英文字母与数字 (A-Z / a-z / 0-9)",
        "lang_btn": "EN / 中文",
        "in_header": "【 输入 / Input 】",
        "placeholder": "在此输入中文、英文、数字或乱码...",
        "out_header": "【 输出 / Output 】",
        "copy": "复制结果",
        "copied": "已复制 ✓",
        "desc_header": "【 说明 / Notes 】",
        "desc": (
            "一字对一字，映射表固定，同一个汉字、英文字母或数字永远变成同一个乱码。"
            "标点保持不变（英文字母与数字可自由开关）。乱码取自扩展A/B区，"
            "如显示为方框，请换带 SimSun-ExtB / 花园明朝 / 思源宋体的设备或字体。"
            "这是固定替换，不是加密。"
        ),
        "mode_encode": "模式: 原文 → 乱码",
        "mode_decode": "模式: 乱码 → 原文",
        "mode_bug": "模式: 系统转码异常",
        "status_count": "已转换 {n} 字",
        "core_ver": "极速转码核心 v1.0",
    },
    "en": {
        "win_title": "Hongzai Garble Converter v1.0",
        "banner_title": "★ HONGZAI CONVERTER ★",
        "banner_sub": "MILLENNIUM GARBLE ENGINE v1.0",
        "dir_header": "【 Direction / 转换方向 】",
        "auto": "Auto",
        "encode": "Text → Garble",
        "decode": "Garble → Text",
        "include_en": "Convert English letters & digits (A-Z / a-z / 0-9)",
        "lang_btn": "中文 / EN",
        "in_header": "【 Input / 输入 】",
        "placeholder": "Enter Chinese, English, numbers, or garbled text...",
        "out_header": "【 Output / 输出 】",
        "copy": "Copy Result",
        "copied": "Copied ✓",
        "desc_header": "【 Notes / 说明 】",
        "desc": (
            "Fixed 1-to-1 substitution: each Chinese character, English letter, or digit "
            "always maps to the same CJK Ext A/B glyph. Punctuation stays unchanged. "
            "If boxes appear, use a font with SimSun-ExtB / HanaMin / Noto Serif CJK. "
            "This is fixed substitution, not encryption."
        ),
        "mode_encode": "Mode: Text → Garble",
        "mode_decode": "Mode: Garble → Text",
        "mode_bug": "Mode: Decode Failure",
        "status_count": "Converted: {n}",
        "core_ver": "Turbo Core v1.0",
    },
}


def build_mapping(seed: int = MAPPING_SEED):
    basic_cjk = [chr(cp) for cp in range(0x4E00, 0x9FFF + 1)]
    en_chars = list(string.ascii_letters + string.digits)
    ext_pool = [chr(cp) for cp in range(0x3400, 0x4DB5 + 1)] + [
        chr(cp) for cp in range(0x20000, 0x2A6D6 + 1)
    ]

    rng = random.Random(seed)
    sampled = rng.sample(ext_pool, len(basic_cjk) + len(en_chars))

    cjk_mapped = sampled[: len(basic_cjk)]
    en_mapped = sampled[len(basic_cjk) :]

    encode_zh_only = dict(zip(basic_cjk, cjk_mapped))
    encode_en_only = dict(zip(en_chars, en_mapped))
    encode_zh_en = {**encode_zh_only, **encode_en_only}

    decode_all = {
        **dict(zip(cjk_mapped, basic_cjk)),
        **dict(zip(en_mapped, en_chars)),
    }
    return encode_zh_only, encode_zh_en, decode_all


class GlobeIconWidget(QWidget):
    """矢量绘制千禧年风格线框地球仪图标（免外部图片）"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(34, 34)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = QRectF(3, 3, 28, 28)
        # 外发光轮廓
        painter.setPen(QPen(QColor(135, 225, 255, 190), 1.4))
        painter.setBrush(QColor(22, 68, 98, 120))
        painter.drawEllipse(rect)

        # 经线
        painter.setPen(QPen(QColor(175, 238, 255, 150), 1.0))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(QRectF(10, 3, 14, 28))
        painter.drawLine(17, 3, 17, 31)

        # 纬线
        painter.drawLine(3, 17, 31, 17)
        painter.drawArc(QRectF(5, 7, 24, 10), 200 * 16, 140 * 16)
        painter.drawArc(QRectF(5, 17, 24, 10), 20 * 16, 140 * 16)

        # 千禧高光轨道斜线
        painter.setPen(QPen(QColor(220, 248, 255, 200), 1.2))
        painter.drawArc(QRectF(1, 10, 32, 14), 195 * 16, 150 * 16)


MILLENNIUM_QSS = """
QWidget {
    color: #e8f4fc;
    font-family: "Microsoft YaHei", "SimSun", "SimSun-ExtB", "PingFang SC", sans-serif;
    font-size: 13px;
}

/* 外层金属蓝银外壳 */
QFrame#OuterShell {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #6f8ea6,
        stop:0.06 #3a556a,
        stop:0.5 #283f52,
        stop:0.95 #3a5469,
        stop:1 #1e3140
    );
    border: 2px solid #8eb1c9;
    border-bottom-color: #162532;
    border-right-color: #203445;
    border-radius: 12px;
}

/* 顶部金属玻璃标题栏 */
QFrame#TitleBar {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #93b3ca,
        stop:0.45 #49677e,
        stop:0.5 #2f4a5e,
        stop:1 #223848
    );
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    border-bottom: 1px solid #13212d;
}

QLabel#AppBadge {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #4fd4ff,
        stop:0.5 #1582b0,
        stop:1 #0b5173
    );
    color: #ffffff;
    font-weight: bold;
    font-size: 13px;
    border: 1px solid #a8ebff;
    border-radius: 4px;
    padding: 1px 5px;
}

QLabel#WindowTitle {
    color: #f3faff;
    font-weight: bold;
    font-size: 13px;
}

/* 标题栏右侧金属控制键 */
QPushButton#WinBtn, QPushButton#WinCloseBtn {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #d9e9f5,
        stop:0.48 #8da8bd,
        stop:0.52 #6c89a0,
        stop:1 #9bb7cc
    );
    color: #162634;
    font-weight: bold;
    font-size: 12px;
    border: 1px solid #2b4254;
    border-radius: 3px;
    min-width: 24px;
    max-width: 24px;
    min-height: 19px;
    max-height: 19px;
    padding: 0px;
}

QPushButton#WinBtn:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #eef9ff,
        stop:0.5 #93d6f5,
        stop:1 #5eb8e0
    );
}

QPushButton#WinCloseBtn:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffb3b3,
        stop:0.5 #e04a4a,
        stop:1 #a82020
    );
    color: #ffffff;
}

/* 内部主工作台底板 */
QFrame#InnerBody {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0 #355269,
        stop:0.35 #29455a,
        stop:0.7 #395c75,
        stop:1 #243b4d
    );
    border: 1px solid #6b91ac;
    border-radius: 8px;
}

/* 顶部星标玻璃胶囊横幅 */
QFrame#BannerPanel {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #557994,
        stop:0.48 #2b465c,
        stop:0.52 #1b3143,
        stop:1 #28455c
    );
    border: 1px solid #8db8d4;
    border-bottom-color: #132330;
    border-radius: 8px;
}

QLabel#BannerTitle {
    color: #ffffff;
    font-size: 18px;
    font-weight: bold;
    letter-spacing: 1px;
}

QLabel#BannerSub {
    color: #9ed9f7;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1px;
}

/* 拟物分区面板 */
QFrame#SectionPanel {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #43627a,
        stop:0.12 #304b60,
        stop:1 #243b4c
    );
    border: 1px solid #759cb8;
    border-bottom-color: #162633;
    border-right-color: #1c3040;
    border-radius: 8px;
}

QLabel#SectionTitle {
    color: #dff3ff;
    font-weight: bold;
    font-size: 13px;
}

/* Web 2.0 玻璃质感按钮 */
QPushButton#GlassBtn {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #799ab2,
        stop:0.48 #45657d,
        stop:0.52 #2d495e,
        stop:1 #3d5f78
    );
    color: #ebf7ff;
    font-weight: bold;
    border: 1px solid #96bdd6;
    border-bottom-color: #162736;
    border-radius: 6px;
    padding: 5px 14px;
    min-height: 22px;
}

QPushButton#GlassBtn:hover {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #8cb8d6,
        stop:0.48 #4d7b9c,
        stop:0.52 #355e7c,
        stop:1 #4a7da3
    );
    border-color: #bde6ff;
}

QPushButton#GlassBtn:pressed, QPushButton#GlassBtn:checked {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #8ef0ff,
        stop:0.48 #1fb0e0,
        stop:0.52 #0c7ea8,
        stop:1 #26b8e6
    );
    color: #ffffff;
    border: 1px solid #ccf7ff;
}

/* 复选框 */
QCheckBox {
    spacing: 7px;
    color: #d4ecfa;
    font-size: 12px;
}

QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #8eb8d4;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #142636, stop:1 #243e54);
}

QCheckBox::indicator:checked {
    border: 1px solid #b8f1ff;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #6ae6ff, stop:0.5 #1597c7, stop:1 #0d698f);
}

/* 深海玻璃内凹文本框 */
QPlainTextEdit {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #0c1721,
        stop:0.15 #11202e,
        stop:1 #16293b
    );
    color: #eef8ff;
    selection-background-color: #1f9ed1;
    border: 2px solid #11202c;
    border-right-color: #5c839e;
    border-bottom-color: #6b94b0;
    border-radius: 6px;
    padding: 7px;
    font-size: 15px;
    font-family: "SimSun", "SimSun-ExtB", "Microsoft YaHei", "PingFang SC", "Noto Serif CJK SC", serif;
}

QLabel#DescLabel {
    color: #cbe3f2;
    font-size: 12px;
    line-height: 1.5;
}

/* 底部拟物三段式状态栏 */
QFrame#StatusBarFrame {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #6c8da6,
        stop:0.5 #3b586e,
        stop:1 #253b4d
    );
    border: 1px solid #8fb4cc;
    border-bottom-color: #152533;
    border-radius: 7px;
}

QFrame#StatusCell {
    background: qlineargradient(
        x1:0, y1:0, x2:0, y2:1,
        stop:0 #1a2d3d,
        stop:1 #253e52
    );
    border: 1px solid #13222e;
    border-bottom-color: #658ba6;
    border-radius: 4px;
}

QLabel#StatusText {
    color: #d6eefc;
    font-size: 12px;
}

/* 发光 LED 状态指示灯 */
QLabel#LedDot {
    min-width: 10px;
    max-width: 10px;
    min-height: 10px;
    max-height: 10px;
    border-radius: 5px;
    border: 1px solid #0d2b1a;
    background: qradialgradient(
        cx:0.35, cy:0.35, radius:0.65,
        stop:0 #d8ffdf,
        stop:0.45 #34e065,
        stop:1 #117a30
    );
}

QLabel#LedDot[error="true"] {
    border: 1px solid #400a0a;
    background: qradialgradient(
        cx:0.35, cy:0.35, radius:0.65,
        stop:0 #ffd6d6,
        stop:0.45 #ff3b3b,
        stop:1 #990f0f
    );
}
"""


class HongzaiConverterWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang = "zh"
        self._drag_pos: QPoint | None = None

        # 彩蛋状态配置
        self.bug_triggered = False
        self.unlock_names = ("梁政宏", "黄旨酋", "罗成熙", "张永卓", "王焕")
        self.egg_phrases = (
            "[自动翻译]我在",
            "[自动翻译]今天多少号",
            "[自动翻译]你违反了",
        )

        # 无边框 + 透明背景，以呈现圆角金属外壳
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(620, 720)
        self.setMinimumSize(500, 580)

        self.encode_zh_only, self.encode_zh_en, self.decode_all = build_mapping()
        self._init_ui()
        self.setStyleSheet(MILLENNIUM_QSS)
        self._apply_language()

    def _t(self, key: str) -> str:
        return I18N[self.lang][key]

    def _init_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(6, 6, 6, 6)

        # 外壳容器
        self.outer_shell = QFrame()
        self.outer_shell.setObjectName("OuterShell")
        shell_layout = QVBoxLayout(self.outer_shell)
        shell_layout.setContentsMargins(0, 0, 0, 8)
        shell_layout.setSpacing(8)
        root_layout.addWidget(self.outer_shell)

        # 1. 自定义千禧金属标题栏
        self.title_bar = QFrame()
        self.title_bar.setObjectName("TitleBar")
        self.title_bar.setFixedHeight(36)
        tb_layout = QHBoxLayout(self.title_bar)
        tb_layout.setContentsMargins(10, 4, 8, 4)
        tb_layout.setSpacing(8)

        badge = QLabel("乱")
        badge.setObjectName("AppBadge")
        self.title_label = QLabel()
        self.title_label.setObjectName("WindowTitle")

        self.btn_min = QPushButton("—")
        self.btn_min.setObjectName("WinBtn")
        self.btn_min.clicked.connect(self.showMinimized)

        self.btn_max = QPushButton("□")
        self.btn_max.setObjectName("WinBtn")
        self.btn_max.clicked.connect(self.toggle_maximize)

        self.btn_close = QPushButton("×")
        self.btn_close.setObjectName("WinCloseBtn")
        self.btn_close.clicked.connect(self.close)

        tb_layout.addWidget(badge)
        tb_layout.addWidget(self.title_label)
        tb_layout.addStretch()
        tb_layout.addWidget(self.btn_min)
        tb_layout.addWidget(self.btn_max)
        tb_layout.addWidget(self.btn_close)
        shell_layout.addWidget(self.title_bar)

        # 主内容容器（带左右边距）
        content_wrap = QVBoxLayout()
        content_wrap.setContentsMargins(10, 0, 10, 0)
        content_wrap.setSpacing(8)
        shell_layout.addLayout(content_wrap, stretch=1)

        # 内板
        inner_body = QFrame()
        inner_body.setObjectName("InnerBody")
        body_layout = QVBoxLayout(inner_body)
        body_layout.setContentsMargins(10, 10, 10, 10)
        body_layout.setSpacing(9)
        content_wrap.addWidget(inner_body, stretch=1)

        # 2. 顶部星标玻璃胶囊横幅
        banner = QFrame()
        banner.setObjectName("BannerPanel")
        banner_layout = QHBoxLayout(banner)
        banner_layout.setContentsMargins(14, 8, 14, 8)
        banner_layout.setSpacing(10)

        banner_text_col = QVBoxLayout()
        banner_text_col.setSpacing(1)
        self.banner_title = QLabel()
        self.banner_title.setObjectName("BannerTitle")
        self.banner_sub = QLabel()
        self.banner_sub.setObjectName("BannerSub")
        banner_text_col.addWidget(self.banner_title)
        banner_text_col.addWidget(self.banner_sub)

        banner_layout.addLayout(banner_text_col)
        banner_layout.addStretch()
        banner_layout.addWidget(GlobeIconWidget())
        body_layout.addWidget(banner)

        # 3. 转换方向区
        dir_panel = QFrame()
        dir_panel.setObjectName("SectionPanel")
        dir_layout = QVBoxLayout(dir_panel)
        dir_layout.setContentsMargins(12, 9, 12, 9)
        dir_layout.setSpacing(8)

        self.dir_header = QLabel()
        self.dir_header.setObjectName("SectionTitle")
        dir_layout.addWidget(self.dir_header)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self.btn_auto = QPushButton()
        self.btn_encode = QPushButton()
        self.btn_decode = QPushButton()
        self.mode_group = QButtonGroup(self)
        self.mode_group.setExclusive(True)

        for btn in (self.btn_auto, self.btn_encode, self.btn_decode):
            btn.setObjectName("GlassBtn")
            btn.setCheckable(True)
            self.mode_group.addButton(btn)
            btn_row.addWidget(btn)

        self.btn_auto.setChecked(True)
        btn_row.addStretch()

        self.btn_lang = QPushButton()
        self.btn_lang.setObjectName("GlassBtn")
        self.btn_lang.clicked.connect(self.toggle_language)
        btn_row.addWidget(self.btn_lang)

        self.mode_group.buttonClicked.connect(self.convert)
        dir_layout.addLayout(btn_row)

        self.cb_english = QCheckBox()
        self.cb_english.setChecked(True)
        self.cb_english.toggled.connect(self.convert)
        dir_layout.addWidget(self.cb_english)
        body_layout.addWidget(dir_panel)

        # 4. 输入区
        in_panel = QFrame()
        in_panel.setObjectName("SectionPanel")
        in_layout = QVBoxLayout(in_panel)
        in_layout.setContentsMargins(12, 9, 12, 10)
        in_layout.setSpacing(6)

        self.in_header = QLabel()
        self.in_header.setObjectName("SectionTitle")
        self.input_edit = QPlainTextEdit()
        self.input_edit.textChanged.connect(self.convert)
        in_layout.addWidget(self.in_header)
        in_layout.addWidget(self.input_edit)
        body_layout.addWidget(in_panel, stretch=1)

        # 5. 输出区 + 复制按钮
        out_panel = QFrame()
        out_panel.setObjectName("SectionPanel")
        out_layout = QVBoxLayout(out_panel)
        out_layout.setContentsMargins(12, 9, 12, 10)
        out_layout.setSpacing(6)

        self.out_header = QLabel()
        self.out_header.setObjectName("SectionTitle")
        self.output_edit = QPlainTextEdit()
        self.output_edit.setReadOnly(True)
        out_layout.addWidget(self.out_header)
        out_layout.addWidget(self.output_edit)

        copy_row = QHBoxLayout()
        copy_row.addStretch()
        self.btn_copy = QPushButton()
        self.btn_copy.setObjectName("GlassBtn")
        self.btn_copy.clicked.connect(self.copy_output)
        copy_row.addWidget(self.btn_copy)
        out_layout.addLayout(copy_row)
        body_layout.addWidget(out_panel, stretch=1)

        # 6. 说明区
        desc_panel = QFrame()
        desc_panel.setObjectName("SectionPanel")
        desc_layout = QVBoxLayout(desc_panel)
        desc_layout.setContentsMargins(12, 8, 12, 9)
        desc_layout.setSpacing(4)

        self.desc_header = QLabel()
        self.desc_header.setObjectName("SectionTitle")
        self.desc_label = QLabel()
        self.desc_label.setObjectName("DescLabel")
        self.desc_label.setWordWrap(True)
        desc_layout.addWidget(self.desc_header)
        desc_layout.addWidget(self.desc_label)
        body_layout.addWidget(desc_panel)

        # 7. 底部三段式千禧状态栏
        status_bar = QFrame()
        status_bar.setObjectName("StatusBarFrame")
        sb_layout = QHBoxLayout(status_bar)
        sb_layout.setContentsMargins(6, 5, 6, 5)
        sb_layout.setSpacing(6)

        # 左格：LED + 模式
        cell_mode = QFrame()
        cell_mode.setObjectName("StatusCell")
        cm_layout = QHBoxLayout(cell_mode)
        cm_layout.setContentsMargins(8, 3, 8, 3)
        cm_layout.setSpacing(6)
        self.led_dot = QLabel()
        self.led_dot.setObjectName("LedDot")
        self.led_dot.setProperty("error", False)
        self.status_dir = QLabel()
        self.status_dir.setObjectName("StatusText")
        cm_layout.addWidget(self.led_dot)
        cm_layout.addWidget(self.status_dir)
        cm_layout.addStretch()

        # 中格：转换字数
        cell_count = QFrame()
        cell_count.setObjectName("StatusCell")
        cc_layout = QHBoxLayout(cell_count)
        cc_layout.setContentsMargins(10, 3, 10, 3)
        self.status_count = QLabel()
        self.status_count.setObjectName("StatusText")
        self.status_count.setAlignment(Qt.AlignCenter)
        cc_layout.addWidget(self.status_count)

        # 右格：版本核心 + 缩放手柄
        cell_ver = QFrame()
        cell_ver.setObjectName("StatusCell")
        cv_layout = QHBoxLayout(cell_ver)
        cv_layout.setContentsMargins(10, 3, 6, 3)
        self.status_ver = QLabel()
        self.status_ver.setObjectName("StatusText")
        cv_layout.addWidget(self.status_ver)
        cv_layout.addWidget(QSizeGrip(self))

        sb_layout.addWidget(cell_mode, stretch=2)
        sb_layout.addWidget(cell_count, stretch=1)
        sb_layout.addWidget(cell_ver, stretch=1)
        content_wrap.addWidget(status_bar)

    # --- 无边框窗口拖拽与最大化 ---
    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
            self.btn_max.setText("□")
        else:
            self.showMaximized()
            self.btn_max.setText("❐")

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.title_bar.geometry().contains(
            event.position().toPoint()
        ):
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.LeftButton:
            if self.isMaximized():
                self.toggle_maximize()
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    def mouseDoubleClickEvent(self, event):
        if self.title_bar.geometry().contains(event.position().toPoint()):
            self.toggle_maximize()

    # --- 界面状态与语言 ---
    def _set_led_error(self, is_error: bool):
        if self.led_dot.property("error") != is_error:
            self.led_dot.setProperty("error", is_error)
            self.led_dot.style().unpolish(self.led_dot)
            self.led_dot.style().polish(self.led_dot)

    def toggle_language(self):
        self.lang = "en" if self.lang == "zh" else "zh"
        self._apply_language()

    def _apply_language(self):
        self.setWindowTitle(self._t("win_title"))
        self.title_label.setText(self._t("win_title"))
        self.banner_title.setText(self._t("banner_title"))
        self.banner_sub.setText(self._t("banner_sub"))
        self.dir_header.setText(self._t("dir_header"))
        self.btn_auto.setText(self._t("auto"))
        self.btn_encode.setText(self._t("encode"))
        self.btn_decode.setText(self._t("decode"))
        self.btn_lang.setText(self._t("lang_btn"))
        self.cb_english.setText(self._t("include_en"))
        self.in_header.setText(self._t("in_header"))
        self.input_edit.setPlaceholderText(self._t("placeholder"))
        self.out_header.setText(self._t("out_header"))
        self.btn_copy.setText(self._t("copy"))
        self.desc_header.setText(self._t("desc_header"))
        self.desc_label.setText(self._t("desc"))
        self.status_ver.setText(self._t("core_ver"))
        self.convert()

    # --- 转码与彩蛋逻辑 ---
    def _get_encode_table(self) -> dict[str, str]:
        return self.encode_zh_en if self.cb_english.isChecked() else self.encode_zh_only

    def _resolve_direction(self, text: str, encode_table: dict[str, str]) -> str:
        if self.btn_encode.isChecked():
            return "encode"
        if self.btn_decode.isChecked():
            return "decode"

        src_hits = sum(1 for ch in text if ch in encode_table)
        garble_hits = sum(1 for ch in text if ch in self.decode_all)
        return "decode" if garble_hits > src_hits else "encode"

    def convert(self, *_):
        text = self.input_edit.toPlainText()
        if not text:
            self.output_edit.setPlainText("")
            self._set_led_error(self.bug_triggered)
            self.status_dir.setText(
                self._t("mode_bug") if self.bug_triggered else self._t("mode_encode")
            )
            self.status_count.setText(
                "ERR: 0x2026" if self.bug_triggered else self._t("status_count").format(n=0)
            )
            return

        # 1. 检测是否输入五位大名之一 -> 立即解除锁死彩蛋
        just_unlocked = any(name in text for name in self.unlock_names)
        if just_unlocked:
            self.bug_triggered = False

        encode_table = self._get_encode_table()
        direction = self._resolve_direction(text, encode_table)

        # 2. 乱码翻译成原文时，有 5% 概率触发彩蛋锁死
        if direction == "decode" and not self.bug_triggered and not just_unlocked:
            if random.random() < 0.05:
                self.bug_triggered = True

        # 3. 锁死状态下，所有内容均随机输出三句话之一，LED 指示灯变红
        if self.bug_triggered:
            rng = random.Random(sum(ord(c) for c in text))
            self.output_edit.setPlainText(rng.choice(self.egg_phrases))
            self._set_led_error(True)
            self.status_dir.setText(self._t("mode_bug"))
            self.status_count.setText("ERR: 0x2026")
            return

        # 4. 正常转码
        self._set_led_error(False)
        table = encode_table if direction == "encode" else self.decode_all
        converted_count = 0
        result_chars = []
        for ch in text:
            mapped = table.get(ch)
            if mapped is not None:
                result_chars.append(mapped)
                converted_count += 1
            else:
                result_chars.append(ch)

        self.output_edit.setPlainText("".join(result_chars))
        self.status_dir.setText(
            self._t("mode_encode") if direction == "encode" else self._t("mode_decode")
        )
        self.status_count.setText(self._t("status_count").format(n=converted_count))

    def copy_output(self):
        result = self.output_edit.toPlainText()
        if not result:
            return
        QGuiApplication.clipboard().setText(result)
        self.btn_copy.setText(self._t("copied"))
        QTimer.singleShot(1200, lambda: self.btn_copy.setText(self._t("copy")))


def main():
    app = QApplication(sys.argv)
    window = HongzaiConverterWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
