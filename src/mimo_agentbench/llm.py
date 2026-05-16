from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import httpx

from .config import LLMConfig


@dataclass
class ChatResponse:
    content: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    model: str = "unknown"


class BaseLLM:
    model_name: str = "unknown"

    def chat(self, messages: List[Dict[str, str]], temperature: float | None = None, max_tokens: int | None = None) -> ChatResponse:
        raise NotImplementedError


class OpenAICompatibleLLM(BaseLLM):
    """OpenAI-compatible chat-completions client.

    Configure through:
    - MIMO_BASE_URL, for example https://example.com/v1
    - MIMO_API_KEY
    - MIMO_MODEL
    """

    def __init__(self, config: LLMConfig):
        self.config = config
        self.model_name = config.model

    def chat(self, messages: List[Dict[str, str]], temperature: float | None = None, max_tokens: int | None = None) -> ChatResponse:
        if not self.config.base_url:
            raise RuntimeError("Missing base_url. Set MIMO_BASE_URL or use --mock.")
        if not self.config.api_key:
            raise RuntimeError("Missing api_key. Set MIMO_API_KEY or use --mock.")

        url = self.config.base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature if temperature is None else temperature,
            "max_tokens": self.config.max_tokens if max_tokens is None else max_tokens,
        }
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=self.config.timeout_seconds) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        choice = data["choices"][0]
        content = choice.get("message", {}).get("content", "")
        usage = data.get("usage", {})
        return ChatResponse(
            content=content,
            prompt_tokens=int(usage.get("prompt_tokens", 0) or 0),
            completion_tokens=int(usage.get("completion_tokens", 0) or 0),
            model=data.get("model", self.config.model),
        )


class MockLLM(BaseLLM):
    """Deterministic local model for demos and tests."""

    model_name = "mock-mimo"

    def chat(self, messages: List[Dict[str, str]], temperature: float | None = None, max_tokens: int | None = None) -> ChatResponse:
        text = "\n".join(m.get("content", "") for m in messages)
        if "Critic Agent" in text:
            content = self._critic(text)
        elif "Repair Agent" in text:
            content = self._repair(text)
        else:
            content = self._plan(text)
        approx_prompt = max(1, len(text) // 4)
        approx_completion = max(1, len(content) // 4)
        return ChatResponse(content=content, prompt_tokens=approx_prompt, completion_tokens=approx_completion, model=self.model_name)

    def _plan(self, text: str) -> str:
        goal = self._extract_after(text, "任务目标:")
        if "牙医" in goal or "日历" in goal:
            return json.dumps({
                "thought": "需要创建日历事件并设置30分钟提醒。",
                "steps": [
                    {"tool": "calendar.create_event", "args": {"title": "牙医复诊", "start_time": "tomorrow 15:00", "duration_minutes": 60, "reminder_minutes": 30}}
                ]
            }, ensure_ascii=False)
        if "客厅" in goal and ("光线" in goal or "灯" in goal):
            return json.dumps({
                "thought": "需要创建智能家居自动化规则。",
                "steps": [
                    {"tool": "iot.create_rule", "args": {"room": "客厅", "condition": "22:00后 且 有人 且 光线低于20", "action": "打开客厅灯到40%亮度"}}
                ]
            }, ensure_ascii=False)
        if "MiMo" in goal or "公开信息" in goal or "查找" in goal:
            return json.dumps({
                "thought": "需要搜索信息并保存三条要点。",
                "steps": [
                    {"tool": "browser.search", "args": {"query": "小米 MiMo 模型 公开信息"}},
                    {"tool": "notes.save", "args": {"title": "小米 MiMo 公开信息要点", "content": "3条要点：1. MiMo 是小米公开的模型/智能平台相关项目。2. 适合评估推理、代码和 Agent 能力。3. 可用于中文长任务 Agent 基准实验。"}}
                ]
            }, ensure_ascii=False)
        if "专注模式" in goal:
            return json.dumps({
                "thought": "需要设置手机专注模式并允许家人来电。",
                "steps": [
                    {"tool": "android.set_focus_mode", "args": {"duration_minutes": 45, "allow_family_calls": True}}
                ]
            }, ensure_ascii=False)
        if "Python" in goal or "函数" in goal or "整数列表" in goal:
            code = "def unique_sorted(nums):\n    return sorted(set(nums))\n\nassert unique_sorted([3,1,2,3]) == [1,2,3]\nprint('test_passed')\n"
            return json.dumps({
                "thought": "需要生成函数并执行测试。",
                "steps": [
                    {"tool": "code.run_python", "args": {"code": code}}
                ]
            }, ensure_ascii=False)
        return json.dumps({
            "thought": "通用任务，先保存到笔记。",
            "steps": [{"tool": "notes.save", "args": {"title": "任务记录", "content": goal or "未识别目标"}}]
        }, ensure_ascii=False)

    def _critic(self, text: str) -> str:
        issues = []
        score = 1.0

        if '"title_contains":"牙医"' in text or '"title_contains": "牙医"' in text:
            if "牙医" not in text or "reminder_minutes" not in text:
                issues.append("日历事件缺少牙医标题或提醒。")
        if "iot_rule" in text:
            for key in ["客厅", "22:00", "40"]:
                if key not in text:
                    issues.append(f"智能家居规则缺少 {key}。")
        if "note" in text and "MiMo" in text:
            if "3条" not in text and "3 条" not in text:
                issues.append("笔记没有明确保存3条要点。")
        if "android_setting" in text:
            for key in ["focus_mode", "45", "allow_family_calls"]:
                if key not in text:
                    issues.append(f"专注模式设置缺少 {key}。")
        if "test_passed" in text:
            if "test_passed" not in text or "sorted(set" not in text:
                issues.append("代码没有通过测试或未使用去重排序。")

        passed = len(issues) == 0
        if not passed:
            score = 0.4
        return json.dumps({
            "passed": passed,
            "score": score,
            "issues": issues,
            "repair_hint": "请补齐缺失字段并重新调用正确工具。" if issues else ""
        }, ensure_ascii=False)

    def _repair(self, text: str) -> str:
        return self._plan(text)

    @staticmethod
    def _extract_after(text: str, marker: str) -> str:
        idx = text.find(marker)
        if idx < 0:
            return text
        return text[idx + len(marker):].splitlines()[0].strip()


def extract_json_object(text: str) -> Dict[str, Any]:
    """Parse a JSON object from model output, robust to Markdown fences."""
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?", "", stripped, flags=re.IGNORECASE).strip()
        stripped = re.sub(r"```$", "", stripped).strip()
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start >= 0 and end > start:
        candidate = stripped[start:end + 1]
        return json.loads(candidate)
    raise ValueError(f"Model did not return a JSON object: {text[:300]}")
