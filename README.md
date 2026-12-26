# pstack · 四端同步

[![GitHub Actions](https://github.com/Solost475/pstack-harness/actions/workflows/sync.yml/badge.svg)](https://github.com/Solost475/pstack-harness/actions/workflows/sync.yml)　[最新版下载](https://github.com/Solost475/pstack-harness/releases/latest)　[上游版本和完整清单](sync.json)　[原版](upstream/pstack)

本仓库每天北京时间 **10:17** 在 GitHub 托管的 Ubuntu 运行器检查 [Lauren Tan 的 pstack](https://github.com/cursor/plugins/tree/main/pstack)。调度可能延迟。电脑关机也可构建和发布。同步到此仓库和 Releases 为止，工作流无法写入个人电脑。已经安装的旧版会保留，客户端需在下次安装或主动更新时取用新版。

## 选择安装包

| 用途 | Release 文件 | 使用方式 |
| --- | --- | --- |
| 原版备份 | `pstack-original.zip` | 保留完整 `pstack/`，含 Cursor 插件文件与 MIT 许可 |
| Claude Code | `pstack-claude-code.zip` | 作者提供的 [Claude Code 插件](plugins/claude-code)，用 `/pstack:poteto-mode` |
| Codex | `pstack-codex.zip` | [Codex 插件](plugins/codex)，用 `$pstack:poteto-mode` |
| Antigravity | `pstack-antigravity.zip` | [插件目录](plugins/antigravity)，插件命令 `/pstack:poteto-mode`，个人技能 `/poteto-mode` |
| DeepSeek Harness | `pstack-deepseek.zip` | [DSH 文件技能](plugins/deepseek)，用 `/poteto-mode`，不需要自建模型服务 |

已有个人版时，原来的 `$poteto-mode` 或 `/poteto-mode` 仍可用。不要向同一技能目录覆盖解压，或同时启用多个相同名称的版本。先在单独的配置环境测试。私有仓库需要 GitHub 访问权限。ZIP 内的 README 来自上游，平台安装以本页为准。

### 从 GitHub 安装插件

Codex CLI 已有 GitHub 私有仓库读取权限时，可用以下两条命令。若 Git 凭据受限，可先用 GitHub CLI 克隆本仓库，将第一条命令的仓库名替换成本地仓库绝对路径。

```sh
codex plugin marketplace add Solost475/pstack-harness
codex plugin add pstack@pstack-harness
```

Claude Code 中执行以下两条指令。仓库内的 [Claude Code 适配说明](plugins/claude-code/docs/harness/claude-code.md) 由上游维护。

```text
/plugin marketplace add Solost475/pstack-harness
/plugin install pstack@pstack-harness
```

### 手动取用发行包

在新的空目录里执行下列命令只下载本次发行，不安装计划任务。也可以直接在 Releases 选择对应 ZIP 和 SHA256SUMS。

```sh
gh release download --repo Solost475/pstack-harness
```

校验 ZIP 后单独解压。支持本地插件的 Antigravity 版本可加载包含 `plugin.json` 的 `pstack/` 目录；个人安装可以把 `pstack/skills/` 下的技能目录复制或链接到 `~/.gemini/config/skills/`。DeepSeek Harness 可将解压的 `pstack/skills/` 配为自定义技能目录，或将其下的各技能目录添加到 `$DSH_HOME/skills/`（默认 `~/.dsh/skills/`）。保留包根下的 agents、docs 和 LICENSE，完整安装才能访问所有角色说明。DSH 文件技能不自动注册 Cordis 工具，也不适用于普通网页聊天。

建议在新会话用对应入口加上“只读调查项目测试如何运行，指出依据，不修改文件”。确认入口加载本平台规则、选择调查手册并遵守只读范围。

## 设计依据

| 参考实现 | 本项目的取舍 |
| --- | --- |
| [Cursor 的 Claude Code 生成目录](https://github.com/cursor/plugins/tree/main/harness/pstack/claude-code) | 直接镜像完整目录和代理定义，使用 Git tree ID 比对，避免自己翻译一遍。 |
| [Codex 社区版](https://github.com/pstack-ports/codex-pstack/blob/main/PORTING.md) · [pstack4codex](https://github.com/wangzhankun/pstack4codex) | 插件市场和技能目录分开。将原文的显式触发标志映射到 openai.yaml。上下文恢复靠核对检查点和现场，不安装全局钩子。 |
| [Antigravity Next](https://github.com/pstack-ports/agy-pstack-next/blob/main/PORTING.md) | 校验技能、手册与附件覆盖率。区分原生 swarm、已有工作节点和单会话，避免在 boost 或 teamwork 里重复派发。 |
| [DSH 移植版](https://github.com/pstack-ports/dsh-pstack) · [l246804 的适配表](https://github.com/l246804/dsh-pstack/blob/main/src/dsh.zh.md) | 区分宿主工具与可选插件工具。只有功能已注册且获准时才调用模型路由、子代理和任务列表。 |
| [backnotprop/pstack](https://github.com/backnotprop/pstack) · [Superpowers](https://github.com/obra/superpowers) | 共用工程原文，分离平台入口与安装方式。社区项目仅作设计参考，没有将第三方脚本作为自动同步源。 |

Codex、Antigravity 和 DSH 的 `SKILL.md` 是独立入口，旁边的 `ORIGINAL.md` 保存原始字节。每端只有一份宿主约定，来自 [adapters](adapters)。原版归 Lauren Tan 所有，见 [MIT 许可](upstream/pstack/LICENSE)。本仓库是个人适配项目。

## 运行与故障处理

- [工作流](.github/workflows/sync.yml) 使用 GitHub 自动提供的仓库令牌。只读取 cursor/plugins 主分支的 Git 对象，不运行上游或社区脚本。使用 GitHub Actions 的托管运行额度。
- 每次运行校验原版和 Claude Code 的 Git 树、技能入口、资源、手册及 ZIP。删除关键文件的负向测试必须失败。上游仓库其他目录变更不会导致重复发版。相同内容复用同一标签。
- 失败时先看 [Actions 日志](https://github.com/Solost475/pstack-harness/actions/workflows/sync.yml)。上游删除已知入口或手册时会停止发布，需核对变更后维护 sync.json 和相应映射。网络故障可在工作流页选择 Run workflow，已发布版本可在 [历史发行](https://github.com/Solost475/pstack-harness/releases) 下载。
- 平台规则改在 adapters，构建逻辑改在 build.py。不要手工改 upstream 或 plugins 下的派生文件。主分支更新和 Release 是两个步骤，发布失败时以前一个完整 Release 为准。
