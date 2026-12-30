# pstack-harness

[![Sync pstack](https://github.com/Solost475/pstack-harness/actions/workflows/sync.yml/badge.svg)](https://github.com/Solost475/pstack-harness/actions/workflows/sync.yml)
[![Upstream license](https://img.shields.io/badge/upstream-MIT-blue)](upstream/pstack/LICENSE)

把 [土豆姐（Lauren Tan）的 pstack](https://github.com/cursor/plugins/tree/main/pstack) 带到 **Claude Code、Codex、Antigravity 和 DeepSeek Harness**。

**1:1 保留原版，只做平台适配。** [60 个 Skills](upstream/pstack/skills) 和 [22 份工作手册](upstream/pstack/skills/poteto-mode/playbooks) 的原文与上游逐字节一致。工具调用、模型选择和子代理调度由各平台的适配层处理。

**持续对齐上游，校验通过即发布。** GitHub Actions 每天北京时间 10:17 检查 [pstack 的最新提交](https://github.com/cursor/plugins/commits/main/pstack/)。发现更新后，自动构建、校验并发布四个平台的安装包。

[下载最新版](https://github.com/Solost475/pstack-harness/releases/latest) · [实时查看同步状态](https://github.com/Solost475/pstack-harness/actions/workflows/sync.yml) · [查看全部 Skills](upstream/pstack/skills) · [核对上游版本](sync.json)

## 安装

选择一个平台安装，然后新开会话。已有同名技能时，请先确认要保留哪个版本，避免重复加载。

| 平台 | 调用入口 |
| --- | --- |
| [Claude Code](#claude-code) | `/pstack:poteto-mode` |
| [Codex](#codex) | `$pstack:poteto-mode` |
| [Antigravity](#antigravity) | `/poteto-mode` |
| [DeepSeek Harness](#deepseek-harness) | `/poteto-mode` |

### Claude Code

在 Claude Code 对话框中依次运行两条命令，安装作者维护的[官方适配版](plugins/claude-code)。

```text
/plugin marketplace add Solost475/pstack-harness
/plugin install pstack@pstack-harness
```

### Codex

在终端用 Codex CLI 添加插件市场并安装 pstack。

```sh
codex plugin marketplace add Solost475/pstack-harness
codex plugin add pstack@pstack-harness
```

#### 按需只保留土豆姐模式入口

如果平时只用 `$pstack:poteto-mode`，可以关闭其他独立入口。技能原文和工作手册仍在本地，主入口可以按需读取。例如，用 `$pstack:poteto-mode 请按 tdd 的步骤修复这个问题`。关闭后不能再单独点名 `$pstack:tdd`。常用快捷方式可以用 `--keep tdd` 保留。

在本仓库根目录运行下面的命令。把路径换成 **实际安装目录** 下包含 `poteto-mode` 的 `skills` 目录。插件安装位置可从 `codex plugin add` 输出的安装根目录找到。用独立适配器时，传入包含这些入口的目录。

```sh
python codex_profile.py "/path/to/installed/pstack/skills"
# 也可额外保留两个快捷方式
python codex_profile.py "/path/to/installed/pstack/skills" --keep tdd --keep arena
```

脚本只向终端输出 TOML。独立安装可以只开放部分入口，脚本会跳过未安装的快捷方式。原文和手册仍须完整，遇到同名的其他技能时会停止。

请只选一份输出，核对路径后将标记块放到 Codex 的 `config.toml` 末尾，再新开会话。已有同路径的 `[[skills.config]]` 时先合并，避免重复。配置含本机路径，请勿公开。

撤销时移除新增的标记块，恢复先前的同路径设置。安装版本或路径变化后请重新生成并替换旧块。这个选项无需额外 MCP 或全局 `AGENTS.md`，也不会改动其他平台。

### Antigravity

用 Git 和支持 `gh skill install` 的 [GitHub CLI](https://cli.github.com/) 安装到个人技能目录。这条命令安装全部技能和工作手册，跳过 Cursor 专用的代理配置。已克隆仓库时跳过第一行。

```sh
git clone --depth 1 https://github.com/Solost475/pstack-harness.git
gh skill install ./pstack-harness/plugins/antigravity --from-local --all --dir "$HOME/.gemini/config/skills"
```

### DeepSeek Harness

适用于本地 [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness)（DSH）。使用支持 `gh skill install` 的 [GitHub CLI](https://cli.github.com/) 和 Git。已克隆仓库时跳过第一行。如果设置了 `DSH_HOME`，把目标目录换成该目录下的 `skills`。

```sh
git clone --depth 1 https://github.com/Solost475/pstack-harness.git
gh skill install ./pstack-harness/plugins/deepseek --from-local --all --dir "$HOME/.dsh/skills"
```

## 从 poteto-mode 开始

把任务和验收标准写在入口命令后面。`poteto-mode` 会选择[工作手册](upstream/pstack/skills/poteto-mode/playbooks)，按需读取其他技能。下面用 Codex 演示一次边界错误排查。

```text
$pstack:poteto-mode 订单满 80 元减 12 元，但恰好 80 元时没有优惠。
先复现问题，再做最小修复。分别验证 79.99、80.00、80.01 元的订单。
给出修复前后的实测结果，不要提交或推送。
```

也可以直接选用某个技能。下表以 Claude Code 为例。

| 你想做什么 | 命令 |
| --- | --- |
| 根据任务选技能 | [`/pstack:poteto-help`](upstream/pstack/skills/poteto-help/SKILL.md) |
| 用同一组验收标准比较多个方案 | [`/pstack:arena`](upstream/pstack/skills/arena/SKILL.md) |
| 用反例检验设计假设 | [`/pstack:interrogate`](upstream/pstack/skills/interrogate/SKILL.md) |
| 拆分能独立验证的并行任务 | [`/pstack:swarm`](upstream/pstack/skills/swarm/SKILL.md) |

并行执行和跨模型评审取决于平台提供的工具、模型和权限。

## 如何核对原版与更新

| 要核对的内容 | 仓库位置 |
| --- | --- |
| 原版目录与对应的上游提交 | [完整镜像](upstream/pstack) · [版本、提交与技能清单](sync.json) |
| Claude Code | [上游提供的适配版](https://github.com/cursor/plugins/tree/main/harness/pstack/claude-code) · [本仓库镜像](plugins/claude-code) |
| 其他三端的原文与入口 | 以 Codex 为例，对照 [原始 SKILL.md](upstream/pstack/skills/poteto-mode/SKILL.md)、[保留的 ORIGINAL.md](plugins/codex/skills/poteto-mode/ORIGINAL.md) 和 [平台入口](plugins/codex/skills/poteto-mode/SKILL.md) |
| 最近一次同步是否通过 | [Actions 运行记录](https://github.com/Solost475/pstack-harness/actions/workflows/sync.yml) · [发行包及 SHA256SUMS](https://github.com/Solost475/pstack-harness/releases/latest) |

[同步工作流](.github/workflows/sync.yml) 比对原版与 Claude Code 目录的 Git 树，逐个检查技能原文、手册和附件。内容未变就不重复发布。GitHub 的定时任务可能延迟。自动同步覆盖本仓库和发行包，本地安装的版本需要单独更新。

<details>
<summary>维护与参考实现</summary>

平台规则放在 [adapters](adapters)，[build.py](build.py) 负责生成入口。请在适配层修改平台行为，保留上游原文。上游删除技能或手册时，构建会暂停发布，等待维护者核对变更。

适配思路参考了 [codex-pstack](https://github.com/pstack-ports/codex-pstack)、[pstack4codex](https://github.com/wangzhankun/pstack4codex)、[agy-pstack-next](https://github.com/pstack-ports/agy-pstack-next)、[dsh-pstack](https://github.com/l246804/dsh-pstack) 和 [Superpowers](https://github.com/obra/superpowers)。自动同步只读取 [cursor/plugins](https://github.com/cursor/plugins)。

</details>

## 致谢与许可

[pstack](https://github.com/cursor/plugins/tree/main/pstack) 由 [Lauren Tan（@poteto）](https://github.com/poteto) 创建，采用 [MIT 许可](upstream/pstack/LICENSE)。本仓库是独立维护的跨平台适配项目。
