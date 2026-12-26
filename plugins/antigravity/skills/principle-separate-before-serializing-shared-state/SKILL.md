---
name: "principle-separate-before-serializing-shared-state"
description: "Apply when concurrent actors might write to the same file, branch, key, or state object. Eliminate the sharing first; serialize structurally only when one shared writer is a real invariant."
disable-model-invocation: true
---

# pstack · antigravity · principle-separate-before-serializing-shared-state

先读取[宿主约定](../poteto-mode/references/HOST.md)，再读取[原文](ORIGINAL.md)。将原文中的 Cursor 专属调用按宿主约定映射，嵌套技能同样适用。路径均相对于本文件。原文与宿主权限不一致时以实际授权为准。
