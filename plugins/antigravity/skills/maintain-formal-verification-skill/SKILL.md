---
name: "maintain-formal-verification-skill"
description: "Bring a project's formal verification back in line with the code after the code changes: find the commits that touched verified code, update the model, harness, or properties to describe the code as it is now, rerun, and say whether each failure is drift in the verification or a bug in the code. Use for /maintain-formal-verification-skill, \"is the model still true to the code\", or after merges and refactors that touched verified code without rechecking it."
disable-model-invocation: true
---

# pstack · antigravity · maintain-formal-verification-skill

先读取[宿主约定](../poteto-mode/references/HOST.md)，再读取[原文](ORIGINAL.md)。将原文中的 Cursor 专属调用按宿主约定映射，嵌套技能同样适用。路径均相对于本文件。原文与宿主权限不一致时以实际授权为准。
