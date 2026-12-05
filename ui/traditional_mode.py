# -*- coding: utf-8 -*-
"""
传统模式默认界面
================
布局：
  - 顶部导航栏与 AI 模式完全一致（由主窗口统一提供）。
  - 主区域：文本编辑器（顶部带选区操作条）+ 底部终端（主窗口 dock）。
  - 右侧 AI 助手栏（400px 可折叠）：对话历史 + 输入区。

信号：
  ask_ai(question: str, context: str)   用户向 AI 提问
  edit_api()                            模型接口编辑
  model_changed(model: str)             模型选择切换
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QComboBox,
                             QFrame, QSizePolicy)
from PyQt6.QtCore import pyqtSignal

from .widgets.code_editor import CodeEditor
from .widgets.light_panel import LightPanel
from .widgets.ai_chat_panel import AIChatPanel


class TraditionalModePage(QWidget):
    """传统模式页面：编辑器（带选区操作条）+ 右侧 AI 聊天栏。"""

    ask_ai = pyqtSignal(str, str)         # question, context
    edit_api = pyqtSignal()
    model_changed = pyqtSignal(str)
    insert_to_editor = pyqtSignal(str)     # AI 回答"引用到代码"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("pageRoot")
        root = QHBoxLayout(self)
        root.setContentsMargins(8, 4, 8, 8)
        root.setSpacing(8)

        # ---------------- 左侧：编辑器（顶部选区操作条） ----------------
        editor_frame = LightPanel()
        ef = QVBoxLayout(editor_frame)
        ef.setContentsMargins(8, 8, 8, 8)
        ef.setSpacing(6)

        title = QLabel("源代码编辑器（可编辑）")
        title.setStyleSheet("font-weight: bold; color: #1abc9c;")
        ef.addWidget(title)

        # 选区操作条（默认隐藏，选中代码时浮出）
        self.selection_bar = QFrame()
        self.selection_bar.setStyleSheet(
            "QFrame {"
            "  background: rgba(116,185,255,0.12);"
            "  border-radius: 6px;"
            "}"
        )
        sb = QHBoxLayout(self.selection_bar)
        sb.setContentsMargins(8, 4, 8, 4)
        sb.setSpacing(6)
        sel_label = QLabel("选区操作")
        sel_label.setStyleSheet("color: #74b9ff; font-size: 11px; font-weight: bold;")
        sb.addWidget(sel_label)
        for label, action in [("解释", "explain"), ("重构", "refactor"),
                               ("找 Bug", "bug"), ("加注释", "comment")]:
            btn = QPushButton(label)
            btn.setFlat(True)
            btn.setStyleSheet(
                "QPushButton { color: #e8e8e8; font-size: 11px; padding: 2px 8px; }"
                "QPushButton:hover { background: rgba(255,255,255,0.1); border-radius: 4px; }"
            )
            btn.clicked.connect(lambda _, a=action: self._on_selection_action(a))
            sb.addWidget(btn)
        sb.addStretch(1)
        self.selection_bar.setVisible(False)
        ef.addWidget(self.selection_bar)

        self.code_edit = CodeEditor("python")
        self.code_edit.selectionChanged.connect(self._on_selection_changed)
        ef.addWidget(self.code_edit, 1)
        root.addWidget(editor_frame, 1)

        # ---------------- 右侧：AI 聊天栏（400px 可折叠） ----------------
        self._ai_panel = LightPanel()
        self._ai_panel.setFixedWidth(400)
        panel = self._ai_panel
        pl = QVBoxLayout(panel)
        pl.setContentsMargins(4, 4, 4, 4)
        pl.setSpacing(6)

        self.chat_panel = AIChatPanel()
        self.chat_panel.ask_ai.connect(self.ask_ai.emit)
        self.chat_panel.insert_requested.connect(self.insert_to_editor.emit)
        # 上下文回调：返回 (selection, full_code)
        self.chat_panel.set_context_provider(self._get_context)
        # 收起/展开时同步调整面板宽度
        self.chat_panel.collapsed_changed.connect(self._on_ai_collapsed)
        pl.addWidget(self.chat_panel, 1)

        # 模型选择（瘦高，仅一行）—— 放到底部
        model_row = QHBoxLayout()
        model_row.addWidget(QLabel("模型"))
        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        self.model_combo.setSizePolicy(QSizePolicy.Policy.Expanding,
                                       QSizePolicy.Policy.Fixed)
        model_row.addWidget(self.model_combo, 1)
        btn_api = QPushButton("接口…")
        btn_api.setFlat(True)
        btn_api.clicked.connect(self.edit_api.emit)
        model_row.addWidget(btn_api)
        pl.addLayout(model_row)

        root.addWidget(panel)
        self._editor_panel = editor_frame

        # 信号
        self.model_combo.currentTextChanged.connect(self.model_changed.emit)

    # ---------------------------------------------------------------- 收起/展开
    def _on_ai_collapsed(self, collapsed: bool):
        """AI 栏收起时把面板宽度从 400px 缩到 ~50px（只剩标题栏窄条）。"""
        if collapsed:
            self._ai_panel.setFixedWidth(50)
        else:
            self._ai_panel.setFixedWidth(400)

    # ---------------------------------------------------------------- 选区操作
    def _on_selection_changed(self):
        has = bool(self.code_edit.textCursor().hasSelection())
        self.selection_bar.setVisible(has)

    def _get_context(self):
        sel = self.code_edit.textCursor().selectedText().replace(" ", "\n")
        full = self.code_edit.toPlainText()
        return sel, full

    def _on_selection_action(self, action: str):
        sel, _ = self._get_context()
        if not sel.strip():
            return
        prompts = {
            "explain": f"请解释下面这段代码的功能：\n\n```\n{sel}\n```",
            "refactor": f"请重构下面这段代码，使其更简洁易读：\n\n```\n{sel}\n```",
            "bug": f"请找出下面这段代码可能存在的 bug 并给出修复：\n\n```\n{sel}\n```",
            "comment": f"请为下面这段代码添加中文注释：\n\n```\n{sel}\n```",
        }
        question = prompts.get(action, sel)
        self.ask_ai.emit(question, sel)

    # ---------------------------------------------------------------- 数据接口
    def add_ai_message(self, text: str):
        self.chat_panel.add_ai_message(text)

    def set_models(self, models: list[str], current: str):
        self.model_combo.blockSignals(True)
        self.model_combo.clear()
        self.model_combo.addItems(models)
        self.model_combo.setCurrentText(current)
        self.model_combo.blockSignals(False)

    def set_code(self, code: str):
        self.code_edit.setPlainText(code)

    def code(self) -> str:
        return self.code_edit.toPlainText()

    def insert_code(self, snippet: str):
        """把 AI 回答插入到编辑器光标处。"""
        cur = self.code_edit.textCursor()
        cur.insertText("\n" + snippet + "\n")
        self.code_edit.setTextCursor(cur)
        self.code_edit.setFocus()

    def set_language(self, language: str):
        self.code_edit.set_language(language)

    def set_glow(self, enabled: bool, level: str = "balanced"):
        self._editor_panel.set_glow(enabled, level)
        self._ai_panel.set_glow(enabled, level)

    def highlight_line(self, line: int):
        self.code_edit.highlight_exec_line(line)
