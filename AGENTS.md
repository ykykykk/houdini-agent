# Houdini Agent 源码规则

## 源码边界

- 本仓库是 `houdini-agent` 的唯一权威可编辑源码；Codex 安装缓存和工程内接入文件均为派生状态。
- 工程场景、HIP、缓存、渲染、预览和项目事实不属于本仓库；由消费工程独立维护。
- 修改顺序固定为：修改源码、验证、更新 cachebuster、重装、比对安装副本、在新任务验证发现与触发。
- 不直接编辑 `C:\Users\22287\.codex\plugins\cache\` 下的安装缓存。

## 执行与恢复

- Windows 命令使用 PowerShell 7+ (`pwsh.exe`)，不得使用 `powershell.exe`。
- 新增可执行 `.ps1` 必须要求 PowerShell 7，并设置 UTF-8 控制台输入输出。
- 所有文件删除只能调用 `C:\Users\22287\.codex\hooks\send_to_recycle_bin.ps1`；测试临时目录也不例外。

## 能力边界

- Skill 提供可复用的 Houdini MCP、节点/VEX/CTRL、程序化生成器、料堆、分阶段松弛与 TOP/PDG 工作流。
- 工程路径、节点名、参数现值、输出目录、批量规模和已验证 UI 行为必须来自消费工程，不能从本仓库示例推断。
- 二进制 `.hip` 只通过用户可见 Houdini 会话或明确回退宿主修改；不得按文本改写或原位覆盖源场景。
- 任何完成声明都必须区分静态验证、MCP 回读、烹饪结果、视觉证据和保存结果。

## 验证

- 运行 `python -X utf8 scripts/validate_agent.py`。
- 运行 `python -B -m unittest discover -s tests -v`。
- 运行插件清单验证和 Skill 官方快速验证。
- 安装后比较源码与缓存中的插件文件，并在新任务验证 Skill 发现与触发。
- Git 交付必须具备可解析 `HEAD`、`main` 分支、干净状态和有效 Worktree 列表。

