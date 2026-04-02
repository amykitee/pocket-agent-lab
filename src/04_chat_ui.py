from __future__ import annotations

import queue
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from agent_runtime import StudyCoachAgent, format_tool_events
from config import get_model_name


PRESET_PROMPTS = [
    "什么是 Responses API？请用一个新手能听懂的例子解释。",
    "帮我做一个 7 天的 function calling 学习计划，每天 90 分钟。",
    "我想做一个文档问答 Agent，先告诉我最小可行版本怎么做。",
]


class ChatAgentApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Agent 学习聊天实验室")
        self.root.geometry("1320x860")
        self.root.minsize(1080, 720)

        self.agent: StudyCoachAgent | None = None
        self.history: list[dict[str, str]] = []
        self.pending_user_message: str | None = None
        self.result_queue: queue.Queue[tuple[str, object]] = queue.Queue()
        self.busy = False

        self.status_var = tk.StringVar(
            value="先填好 .env 里的 OPENAI_API_KEY，然后就可以开始练习。",
        )
        self.model_var = tk.StringVar(value=f"Model: {get_model_name()}")

        self._configure_style()
        self._build_ui()
        self._seed_welcome_message()
        self.root.after(150, self._poll_worker_queue)

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("App.TFrame", background="#f2efe8")
        style.configure("Panel.TFrame", background="#fffaf1")
        style.configure("Sidebar.TFrame", background="#173247")
        style.configure(
            "Hero.TLabel",
            background="#fffaf1",
            foreground="#14202b",
            font=("Segoe UI Semibold", 16),
        )
        style.configure(
            "Subtle.TLabel",
            background="#fffaf1",
            foreground="#586474",
            font=("Segoe UI", 10),
        )
        style.configure(
            "SideTitle.TLabel",
            background="#173247",
            foreground="#f5f3eb",
            font=("Segoe UI Semibold", 14),
        )
        style.configure(
            "SideBody.TLabel",
            background="#173247",
            foreground="#dce4ea",
            font=("Segoe UI", 10),
        )
        style.configure("TButton", padding=(10, 8))

    def _build_ui(self) -> None:
        shell = ttk.Frame(self.root, style="App.TFrame", padding=12)
        shell.pack(fill="both", expand=True)
        shell.columnconfigure(0, weight=3)
        shell.columnconfigure(1, weight=2)
        shell.rowconfigure(0, weight=1)
        shell.rowconfigure(1, weight=0)

        main_panel = ttk.Frame(shell, style="Panel.TFrame", padding=18)
        main_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        main_panel.columnconfigure(0, weight=1)
        main_panel.rowconfigure(1, weight=1)

        sidebar = ttk.Frame(shell, style="Sidebar.TFrame", padding=18)
        sidebar.grid(row=0, column=1, sticky="nsew")
        sidebar.columnconfigure(0, weight=1)
        sidebar.rowconfigure(2, weight=1)

        self._build_main_panel(main_panel)
        self._build_sidebar(sidebar)
        self._build_input_area(shell)

    def _build_main_panel(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent, style="Panel.TFrame")
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="Agent 学习聊天实验室", style="Hero.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            header,
            text="一边聊天，一边观察工具调用和 Agent 行为。",
            style="Subtle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))
        ttk.Label(header, textvariable=self.model_var, style="Subtle.TLabel").grid(
            row=0, column=1, sticky="e"
        )

        button_bar = ttk.Frame(header, style="Panel.TFrame")
        button_bar.grid(row=2, column=0, columnspan=2, sticky="w", pady=(12, 0))
        ttk.Button(button_bar, text="清空对话", command=self.clear_chat).pack(side="left")
        ttk.Button(button_bar, text="插入示例问题", command=self.insert_next_preset).pack(
            side="left", padx=(8, 0)
        )

        self.chat_text = scrolledtext.ScrolledText(
            parent,
            wrap="word",
            bg="#fffdf8",
            fg="#1b2430",
            insertbackground="#1b2430",
            relief="flat",
            font=("Segoe UI", 11),
            padx=14,
            pady=14,
        )
        self.chat_text.grid(row=1, column=0, sticky="nsew", pady=(16, 0))
        self.chat_text.configure(state="disabled")
        self.chat_text.tag_configure("system", foreground="#6b7785", spacing3=10)
        self.chat_text.tag_configure("user", foreground="#0f4c5c", font=("Segoe UI Semibold", 11))
        self.chat_text.tag_configure(
            "assistant",
            foreground="#7a2e0b",
            font=("Segoe UI Semibold", 11),
        )
        self.chat_text.tag_configure("body", spacing1=4, spacing3=18)

    def _build_sidebar(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="学习提示", style="SideTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            parent,
            text=(
                "看右侧工具轨迹时，重点观察三件事：\n"
                "1. 模型决定调用了哪个工具\n"
                "2. 工具拿到了什么参数\n"
                "3. 工具输出怎样影响最终回答"
            ),
            style="SideBody.TLabel",
            justify="left",
            wraplength=360,
        ).grid(row=1, column=0, sticky="ew", pady=(10, 14))

        notebook = ttk.Notebook(parent)
        notebook.grid(row=2, column=0, sticky="nsew")

        trace_tab = ttk.Frame(notebook)
        guide_tab = ttk.Frame(notebook)
        notebook.add(trace_tab, text="工具轨迹")
        notebook.add(guide_tab, text="流程图")

        self.trace_text = scrolledtext.ScrolledText(
            trace_tab,
            wrap="word",
            bg="#122a3b",
            fg="#eef4f8",
            insertbackground="#eef4f8",
            relief="flat",
            font=("Consolas", 10),
            padx=12,
            pady=12,
        )
        self.trace_text.pack(fill="both", expand=True)
        self.trace_text.insert(
            "1.0",
            "本轮还没有工具调用。\n\n你可以问：\n- 帮我做一个 7 天学习计划\n- 解释 function calling\n- 给我一个 Agent 项目练习题",
        )
        self.trace_text.configure(state="disabled")

        guide_text = scrolledtext.ScrolledText(
            guide_tab,
            wrap="word",
            bg="#fff7eb",
            fg="#2b2f36",
            relief="flat",
            font=("Segoe UI", 10),
            padx=12,
            pady=12,
        )
        guide_text.pack(fill="both", expand=True)
        guide_text.insert(
            "1.0",
            (
                "Agent 最小工作流\n\n"
                "用户输入 -> 模型理解需求 -> 模型决定是否调用工具 ->\n"
                "Python 执行本地函数 -> 把结果传回模型 -> 模型生成最终回答\n\n"
                "建议你这样练：\n"
                "- 先问一个纯解释类问题，观察不调用工具的情况\n"
                "- 再问一个“做计划”类问题，观察工具调用\n"
                "- 最后去改 learning_tools.py，再回来测试变化\n"
            ),
        )
        guide_text.configure(state="disabled")

    def _build_input_area(self, parent: ttk.Frame) -> None:
        input_panel = ttk.Frame(parent, style="Panel.TFrame", padding=(18, 12))
        input_panel.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        input_panel.columnconfigure(0, weight=1)

        self.input_text = tk.Text(
            input_panel,
            height=5,
            wrap="word",
            bg="#fffdf8",
            fg="#1b2430",
            insertbackground="#1b2430",
            relief="flat",
            font=("Segoe UI", 11),
            padx=12,
            pady=10,
        )
        self.input_text.grid(row=0, column=0, sticky="ew")
        self.input_text.bind("<Control-Return>", self._send_from_shortcut)

        right = ttk.Frame(input_panel, style="Panel.TFrame")
        right.grid(row=0, column=1, sticky="ns", padx=(12, 0))

        self.send_button = ttk.Button(right, text="发送", command=self.send_message)
        self.send_button.pack(fill="x")
        ttk.Button(right, text="清空输入", command=self.clear_input).pack(fill="x", pady=(8, 0))

        status = ttk.Label(
            input_panel,
            textvariable=self.status_var,
            style="Subtle.TLabel",
            wraplength=980,
        )
        status.grid(row=1, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def _seed_welcome_message(self) -> None:
        self._append_message(
            "system",
            "欢迎来到 Agent 学习聊天实验室。\n"
            "这里最适合做三件事：问概念、做学习计划、观察工具调用。",
        )

    def _append_message(self, role: str, content: str) -> None:
        title_map = {
            "system": "系统",
            "user": "你",
            "assistant": "Agent",
        }
        self.chat_text.configure(state="normal")
        self.chat_text.insert("end", f"{title_map[role]}\n", role)
        self.chat_text.insert("end", f"{content}\n\n", "body")
        self.chat_text.configure(state="disabled")
        self.chat_text.see("end")

    def _set_trace_text(self, content: str) -> None:
        self.trace_text.configure(state="normal")
        self.trace_text.delete("1.0", "end")
        self.trace_text.insert("1.0", content)
        self.trace_text.configure(state="disabled")

    def insert_next_preset(self) -> None:
        current = self.input_text.get("1.0", "end").strip()
        prompt = PRESET_PROMPTS[len(self.history) % len(PRESET_PROMPTS)]
        if current:
            self.input_text.insert("end", "\n" + prompt)
        else:
            self.input_text.insert("1.0", prompt)
        self.input_text.focus_set()

    def clear_input(self) -> None:
        self.input_text.delete("1.0", "end")

    def clear_chat(self) -> None:
        if self.busy:
            messagebox.showinfo("请稍等", "当前还有请求在处理中，完成后再清空。")
            return
        self.history.clear()
        self.chat_text.configure(state="normal")
        self.chat_text.delete("1.0", "end")
        self.chat_text.configure(state="disabled")
        self._seed_welcome_message()
        self._set_trace_text("本轮还没有工具调用。")
        self.status_var.set("对话已清空，可以重新开始。")

    def _send_from_shortcut(self, _event: tk.Event[tk.Misc]) -> str:
        self.send_message()
        return "break"

    def send_message(self) -> None:
        if self.busy:
            return

        message = self.input_text.get("1.0", "end").strip()
        if not message:
            return

        self.pending_user_message = message
        self._append_message("user", message)
        self.clear_input()
        self._set_busy(True)
        self.status_var.set("Agent 正在思考，并在需要时调用本地工具。")
        self._set_trace_text("等待模型响应...")

        history_snapshot = list(self.history)
        threading.Thread(
            target=self._worker_run_turn,
            args=(message, history_snapshot),
            daemon=True,
        ).start()

    def _worker_run_turn(self, message: str, history: list[dict[str, str]]) -> None:
        try:
            if self.agent is None:
                self.agent = StudyCoachAgent()
            result = self.agent.run_turn(message, history)
            self.result_queue.put(("success", result))
        except Exception as exc:  # noqa: BLE001
            self.result_queue.put(("error", exc))

    def _poll_worker_queue(self) -> None:
        try:
            while True:
                state, payload = self.result_queue.get_nowait()
                if state == "success":
                    self._handle_success(payload)
                else:
                    self._handle_error(payload)
        except queue.Empty:
            pass
        finally:
            self.root.after(150, self._poll_worker_queue)

    def _handle_success(self, result: object) -> None:
        assert self.pending_user_message is not None
        self.history.append({"role": "user", "content": self.pending_user_message})
        self.history.append({"role": "assistant", "content": result.reply})
        self._append_message("assistant", result.reply)
        self._set_trace_text(format_tool_events(result.tool_events))
        self.status_var.set(
            f"完成。模型共跑了 {result.rounds} 轮，"
            f"工具调用 {len(result.tool_events)} 次。"
        )
        self.pending_user_message = None
        self._set_busy(False)

    def _handle_error(self, error: object) -> None:
        message = str(error)
        self._append_message(
            "system",
            "这次请求失败了。常见原因通常是 API Key 未配置、网络不可用，或工具代码还在修改中。\n"
            f"错误信息：{message}",
        )
        self._set_trace_text("本轮没有有效工具轨迹，因为请求在完成前失败了。")
        self.status_var.set("请求失败，请检查 .env、网络和依赖。")
        self.pending_user_message = None
        self._set_busy(False)

    def _set_busy(self, busy: bool) -> None:
        self.busy = busy
        if busy:
            self.send_button.state(["disabled"])
        else:
            self.send_button.state(["!disabled"])


def main() -> None:
    root = tk.Tk()
    app = ChatAgentApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
