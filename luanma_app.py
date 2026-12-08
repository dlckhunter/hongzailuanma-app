import random
import string
import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

# 固定种子：确保映射表唯一且固定
MAPPING_SEED = 20260412

I18N = {
    "zh": {
        "title": "宏仔乱码转换器 v1.0",
        "dir_group": "转换方向",
        "auto": "自动判断",
        "encode": "原文 → 乱码",
        "decode": "乱码 → 原文",
        "include_en": "同时转换英文字母和数字 (A-Z / a-z / 0-9)",
        "lang_btn": "EN",
        "in_group": "输入",
        "placeholder": "在此输入中文、英文或乱码...",
        "out_group": "输出",
        "copy": "复制结果",
        "copied": "已复制 ✓",
        "desc_group": "说明",
        "desc": (
            "一字对一字，映射表固定，同一个汉字或英文字母永远变成同一个乱码。"
            "标点保持不变（英文字母、数字可开关）。乱码取自扩展A/B区，"
            "如显示为方框，请换带 SimSun-ExtB / 花园明朝 / 思源宋体的设备或字体。"
            "这是固定替换，不是加密。"
        ),
        "status_count": "已转换 {n} 字",
        "status_bug": "⚠️ 转换异常 (Failed)",
    },
    "en": {
        "title": "Hongzai Garble Converter v1.0",
        "dir_group": "Direction",
        "auto": "Auto",
        "encode": "Text → Garble",
        "decode": "Garble → Text",
        "include_en": "Convert English letters & numbers (A-Z / a-z / 0-9)",
        "lang_btn": "中文",
        "in_group": "Input",
        "placeholder": "Enter Chinese, English, or garbled text...",
        "out_group": "Output",
        "copy": "Copy Result",
        "copied": "Copied ✓",
        "desc_group": "Notes",
        "desc": (
            "Fixed 1-to-1 substitution: each Chinese character, English letter, or number "
            "always maps to the same CJK Ext A/B glyph. Punctuation stays unchanged. "
            "If boxes appear, use a font with SimSun-ExtB / HanaMin / Noto Serif CJK. "
            "This is fixed substitution, not encryption."
        ),
        "status_count": "Converted: {n}",
        "status_bug": "⚠️ Conversion Error",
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


RETRO_DARK_QSS = """
QMainWindow, QWidget {
    background-color: #242424;
    color: #e0e0e0;
    font-family: "Microsoft YaHei", "SimSun", "SimSun-ExtB", "PingFang SC", "Noto Serif CJK SC", sans-serif;
    font-size: 13px;
}

QGroupBox {
    border: 1px solid #4a4a4a;
    border-top-color: #3a3a3a;
    border-left-color: #3a3a3a;
    margin-top: 10px;
    padding: 10px 8px 8px 8px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    padding: 0 4px;
    color: #cccccc;
}

QPushButton {
    background-color: #2d2d2d;
    color: #e0e0e0;
    border-top: 2px solid #555555;
    border-left: 2px solid #555555;
    border-right: 2px solid #121212;
    border-bottom: 2px solid #121212;
    padding: 5px 14px;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #363636;
}

QPushButton:pressed, QPushButton:checked {
    background-color: #3d3d3d;
    border-top: 2px solid #121212;
    border-left: 2px solid #121212;
    border-right: 2px solid #555555;
    border-bottom: 2px solid #555555;
    color: #ffffff;
    font-weight: bold;
}

QCheckBox {
    spacing: 6px;
    color: #cccccc;
    padding-top: 4px;
}

QCheckBox::indicator {
    width: 14px;
    height: 14px;
    background-color: #0f0f0f;
    border-top: 2px solid #101010;
    border-left: 2px solid #101010;
    border-right: 2px solid #4a4a4a;
    border-bottom: 2px solid #4a4a4a;
}

QCheckBox::indicator:checked {
    background-color: #3b6ea5;
}

QPlainTextEdit {
    background-color: #0f0f0f;
    color: #f0f0f0;
    border-top: 2px solid #101010;
    border-left: 2px solid #101010;
    border-right: 2px solid #4a4a4a;
    border-bottom: 2px solid #4a4a4a;
    padding: 6px;
    font-size: 15px;
    font-family: "SimSun", "SimSun-ExtB", "Microsoft YaHei", "PingFang SC", "Noto Serif CJK SC", serif;
}

QLabel#StatusCell {
    background-color: #202020;
    color: #bdbdbd;
    border-top: 1px solid #121212;
    border-left: 1px solid #121212;
    border-right: 1px solid #4a4a4a;
    border-bottom: 1px solid #4a4a4a;
    padding: 3px 8px;
    font-size: 12px;
}

QLabel#DescLabel {
    color: #b8b8b8;
    font-size: 12px;
    line-height: 1.5;
}
"""


class GarbleConverterWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang = "zh"
        self.resize(580, 650)
        self.setMinimumSize(480, 540)

        # 彩蛋状态变量
        self.bug_triggered = False
        self.unlock_names = ["梁政宏", "黄旨酋", "罗成熙", "张永卓", "王焕"]
        self.egg_phrases = ["[自动翻译]我在", "[自动翻译]今天多少号", "[自动翻译]你违反了"]

        self.encode_zh_only, self.encode_zh_en, self.decode_all = build_mapping()
        self._init_ui()
        self.setStyleSheet(RETRO_DARK_QSS)
        self._apply_language()

    def _t(self, key: str) -> str:
        return I18N[self.lang][key]

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(10, 10, 10, 8)
        main_layout.setSpacing(8)

        # 1. 转换方向与选项
        self.dir_group = QGroupBox()
        dir_outer = QVBoxLayout(self.dir_group)
        dir_outer.setSpacing(6)

        dir_row = QHBoxLayout()
        dir_row.setSpacing(8)

        self.btn_auto = QPushButton()
        self.btn_encode = QPushButton()
        self.btn_decode = QPushButton()

        self.mode_group = QButtonGroup(self)
        self.mode_group.setExclusive(True)
        for btn in (self.btn_auto, self.btn_encode, self.btn_decode):
            btn.setCheckable(True)
            self.mode_group.addButton(btn)
            dir_row.addWidget(btn)

        self.btn_auto.setChecked(True)
        dir_row.addStretch()

        self.btn_lang = QPushButton()
        self.btn_lang.setFixedWidth(56)
        self.btn_lang.clicked.connect(self.toggle_language)
        dir_row.addWidget(self.btn_lang)

        self.cb_english = QCheckBox()
        self.cb_english.setChecked(True)
        self.cb_english.toggled.connect(self.convert)

        self.mode_group.buttonClicked.connect(self.convert)
        dir_outer.addLayout(dir_row)
        dir_outer.addWidget(self.cb_english)
        main_layout.addWidget(self.dir_group)

        # 2. 输入区
        self.in_group = QGroupBox()
        in_layout = QVBoxLayout(self.in_group)
        self.input_edit = QPlainTextEdit()
        self.input_edit.textChanged.connect(self.convert)
        in_layout.addWidget(self.input_edit)
        main_layout.addWidget(self.in_group, stretch=1)

        # 3. 输出区 + 复制按钮
        self.out_group = QGroupBox()
        out_layout = QVBoxLayout(self.out_group)
        self.output_edit = QPlainTextEdit()
        self.output_edit.setReadOnly(True)
        out_layout.addWidget(self.output_edit)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.btn_copy = QPushButton()
        self.btn_copy.clicked.connect(self.copy_output)
        btn_row.addWidget(self.btn_copy)
        out_layout.addLayout(btn_row)
        main_layout.addWidget(self.out_group, stretch=1)

        # 4. 说明区
        self.desc_group = QGroupBox()
        desc_layout = QVBoxLayout(self.desc_group)
        self.desc_label = QLabel()
        self.desc_label.setObjectName("DescLabel")
        self.desc_label.setWordWrap(True)
        desc_layout.addWidget(self.desc_label)
        main_layout.addWidget(self.desc_group)

        # 5. 底部双栏状态栏
        status_layout = QHBoxLayout()
        status_layout.setSpacing(4)
        self.status_dir = QLabel()
        self.status_dir.setObjectName("StatusCell")
        self.status_count = QLabel()
        self.status_count.setObjectName("StatusCell")
        self.status_count.setAlignment(Qt.AlignCenter)
        self.status_count.setMinimumWidth(130)

        status_layout.addWidget(self.status_dir, stretch=1)
        status_layout.addWidget(self.status_count)
        main_layout.addLayout(status_layout)

    def toggle_language(self):
        self.lang = "en" if self.lang == "zh" else "zh"
        self._apply_language()

    def _apply_language(self):
        self.setWindowTitle(self._t("title"))
        self.dir_group.setTitle(self._t("dir_group"))
        self.btn_auto.setText(self._t("auto"))
        self.btn_encode.setText(self._t("encode"))
        self.btn_decode.setText(self._t("decode"))
        self.btn_lang.setText(self._t("lang_btn"))
        self.cb_english.setText(self._t("include_en"))
        self.in_group.setTitle(self._t("in_group"))
        self.input_edit.setPlaceholderText(self._t("placeholder"))
        self.out_group.setTitle(self._t("out_group"))
        self.btn_copy.setText(self._t("copy"))
        self.desc_group.setTitle(self._t("desc_group"))
        self.desc_label.setText(self._t("desc"))
        self.convert()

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
            self.status_count.setText(self._t("status_count").format(n=0))
            return

        # 检查是否输入了五个大名之一（触发解锁）
        if any(name in text for name in self.unlock_names):
            self.bug_triggered = False

        encode_table = self._get_encode_table()
        direction = self._resolve_direction(text, encode_table)

        # 5% 概率触发彩蛋（仅在解码为中文时触发，且之前未处于锁死状态）
        if direction == "decode" and not self.bug_triggered:
            # 5% 几率 = 随机数在 0 到 0.05 之间
            if random.random() < 0.05:
                self.bug_triggered = True

        # 如果彩蛋处于激活状态，强制输出随机的三句话之一
        if self.bug_triggered:
            # 根据输入文本的哈希值或实时随机，确保同一输入显示稳定或随机一句话
            # 此处用基于文本的哈希随机，既有随机感，又避免打字时每秒闪烁跳变
            random_seed = sum(ord(c) for c in text)
            rng = random.Random(random_seed)
            egg_msg = rng.choice(self.egg_phrases)

            self.output_edit.setPlainText(egg_msg)
            self.status_dir.setText(self._t("status_bug"))
            self.status_count.setText("ERR: 0x2026")
            return

        # 正常翻译逻辑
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
        self.status_dir.setText(self._t("encode") if direction == "encode" else self._t("decode"))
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
    window = GarbleConverterWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
