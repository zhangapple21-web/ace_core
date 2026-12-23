"""
事件订阅模块 — 监听文件系统事件总线。

事件总线用文件系统实现（笨但稳），所以这里采用轮询方式监听新文件。
不依赖 watchdog 等第三方库，减少依赖。

事件映射：把文件系统的 OBS/TASK/RFC/CONST 事件，
只投影记录类型（bus:*）；记录不等于执行阶段或已验证事实。
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Callable, Dict, List, Optional, Set
from threading import Thread, Event
import time


class EventSubscriber:
    """文件系统事件订阅器"""

    def __init__(
        self,
        events_dir: Path,
        poll_interval: float = 2.0,
        callback: Optional[Callable[[str, Dict], None]] = None,
    ):
        self.events_dir = Path(events_dir)
        self.poll_interval = poll_interval
        self.callback = callback
        self._stop_event = Event()
        self._thread: Optional[Thread] = None
        self._seen_files: Set[str] = set()
        self._last_check_time = datetime.now()

    def start(self):
        """启动监听线程"""
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = Thread(target=self._poll_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """停止监听"""
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5)

    def _poll_loop(self):
        """轮询循环"""
        self._scan_existing()
        while not self._stop_event.is_set():
            try:
                self._check_new_events()
            except Exception as e:
                print(f"[Companion] 事件监听异常: {e}")
            self._stop_event.wait(self.poll_interval)

    def _scan_existing(self):
        """扫描已有文件，避免启动时全部重放"""
        if not self.events_dir.exists():
            return
        for f in self.events_dir.glob("*.json"):
            self._seen_files.add(f.name)

    def _check_new_events(self):
        """检查新事件"""
        if not self.events_dir.exists():
            return

        now = datetime.now()
        new_files = []

        for f in sorted(self.events_dir.glob("*.json")):
            if f.name not in self._seen_files:
                new_files.append(f)
                self._seen_files.add(f.name)

        if len(self._seen_files) > 1000:
            self._seen_files = set(list(self._seen_files)[-500:])

        for f in new_files:
            try:
                event = self._read_event(f)
                if event:
                    self._dispatch_event(event)
            except Exception as e:
                print(f"[Companion] 解析事件失败 {f.name}: {e}")

        self._last_check_time = now

    def _read_event(self, filepath: Path) -> Optional[Dict]:
        """读取事件文件"""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def _dispatch_event(self, event: Dict):
        """
        把原始事件翻译成 Companion 语义事件，然后调用回调。
        
        原始事件类型: OBS / TASK / RFC / CONST
        按记录类型投影，不推断验证结果
        """
        if not isinstance(event, dict):
            return
        event_type = event.get("type", "")
        title = event.get("title", "")
        content = event.get("content", "")
        metadata = event.get("metadata", {})
        source = event.get("source", "")

        semantic_event = self._infer_semantic_event(event_type, title, content, metadata, source)

        if semantic_event and self.callback:
            self.callback(semantic_event, {
                "title": title,
                "content": content,
                "metadata": metadata,
                "source": source,
                "raw_type": event_type,
                "event_id": event.get("id"),
                "continuity": event.get("continuity"),
                "evidence_status": "record_observed_only",
            })

    def _infer_semantic_event(
        self,
        event_type: str,
        title: str,
        content: str,
        metadata: Dict,
        source: str,
    ) -> Optional[str]:
        """Project a persisted category, never infer an executed stage from prose.

        Even a CONST record or a claimed continuity mark is not itself a
        validator receipt; negation, quoted text and planned work cannot
        prove an outcome. The raw reference remains local and non-authoritative.
        """
        return {
            "OBS": "bus:observation",
            "RFC": "bus:proposal",
            "TASK": "bus:task",
            "CONST": "bus:constraint",
        }.get(event_type) if isinstance(event_type, str) else None

    def emit_manual(self, event_name: str, metadata: Optional[Dict] = None):
        """手动发射一个事件（用于测试/模拟）"""
        if self.callback:
            self.callback(event_name, metadata or {})
