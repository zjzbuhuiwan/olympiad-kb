# skills/ — Agent Skill 入口

`skills/olympiad-kb/SKILL.md` 是 Olympiad-KB v2.0 的**轻量调用入口**：

- 不内嵌任何数据（数据库、PDF、JSON 都在上一级仓库中）。
- 只说明：如何确认 `manifest.json` 版本 → `python3 kb.py <group>` 该用哪组命令 → 如何按需展开 → 证据边界。
- 当知识库从 v2.0 升到 v2.1 / v2.2（接口与数据格式不变）时，已安装的 Skill 无需更改。

```
skills/olympiad-kb/
  SKILL.md           技能正文（Agent 读取）
  agents/openai.yaml 界面元数据（可选）
  assets/icon.svg    图标
```

适用宿主：任何能读取本地文件 / 运行 Python 的 Agent（ChatGPT、Codex、DeepSeek、Gemini 等，取决于其工具能力）。
