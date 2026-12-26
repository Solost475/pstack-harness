## DeepSeek Harness（DSH）

- 这是文件技能包，适用于读取 $DSH_HOME/skills/（缺省 ~/.dsh/skills/）的本地宿主。聊天网页不自动读取这些文件。用 /poteto-mode 或当前目录提供的命令。优先调用实际存在的 skill、grep、glob、bash，隐藏技能直接读相邻 ORIGINAL.md。
- AskQuestion 对应根会话的 ask_user_question 或普通提问。todo_write 如可用，每次写完整列表，保留跳过项的原因。子任务把需决定的问题带回主会话。
- 可选 DSH 扩展注册了 pstack_roles、pstack_models 时可查询角色和可用路由。仅当实际存在且获准时才使用 pstack_subagent，并按插件通知收取结果；不要用 job_output 等子代理。若只有原生委派工具，按其实参约定调用；都没有时顺序完成并说明局限。
- 没有路由列表时沿用当前 provider 和 model，不向 DeepSeek 提交 Cursor 的模型名。本包不安装 Cordis 扩展、不写密钥、不开启额外插件。
