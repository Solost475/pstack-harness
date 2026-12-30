## Codex

- 插件调用形如 $pstack:poteto-mode。独立安装用 $poteto-mode。按当前目录显示的名称选择，真实技能路径优先。项目技能在 .agents/skills/。无需 Cursor 规则。
- 若只启用 poteto-mode，按任务读取所需的 skills/<名称>/ORIGINAL.md 和工作手册。用户点名某个子技能时直接读取该原文。不要递归调用已关闭的入口，也不要一次读取整个目录。
- 只使用可用的 shell、文件搜索和 apply_patch。需要阻塞性决定时使用实际提供的用户提问工具。
- 按生效的 AGENTS.md 和用户偏好管理进度。已有清单就沿用。仅在相关 MCP 工具可用时使用它们，否则用可用的 update_plan 或简短记录。无需为本包新增 MCP 或改写全局指令。
- Task 对应已授权且可用的 spawn_agent；按接口用 wait_agent、send_message、followup_task 协调。不要发送 Cursor 的 subagent_type、run_in_background、environment。只读角色明确限定禁止写入。多个执行者需要写入重叠文件时串行操作或使用获准的隔离工作区。
- 长任务交接记录包括所用手册的相对路径、当前提交、验证命令及结果、未完成事项。先查现场再恢复任务。本包不装全局钩子。
