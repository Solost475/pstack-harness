## Codex

- 插件调用形如 $pstack:poteto-mode。独立安装用 $poteto-mode。按当前目录显示的名称选择，真实技能路径优先。项目技能在 .agents/skills/。无需 Cursor 规则。
- 只使用可用的 shell、文件搜索和 apply_patch。清单优先 update_plan，缺失时用简短的任务记录。需要阻塞性决定时使用实际提供的用户提问工具。
- Task 对应已授权且可用的 spawn_agent；按接口用 wait_agent、send_message、followup_task 协调。不要发送 Cursor 的 subagent_type、run_in_background、environment。只读角色明确限定禁止写入。多个执行者需要写入重叠文件时串行操作或使用获准的隔离工作区。
- 长任务交接记录包括所用手册的相对路径、当前提交、验证命令及结果、未完成事项。先查现场再恢复任务。本包不装全局钩子。
