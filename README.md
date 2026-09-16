# Houdini Plugin

这是从 BMW 3D 工程的统一场景 Skill 中抽离出的独立 Codex Agent 产品。它把 Houdini 专属能力封装为 `houdini` 插件，同时让场景资产、项目路径、确切节点名和项目批量约定留在各自工程中。

## 三层结构

| 层 | 位置 | 责任 |
| --- | --- | --- |
| 权威源码 | 本仓库 | 插件、Skill、Houdini 参考资料、模板、脚本、验证和版本历史 |
| 项目接入 | 消费工程 | 项目 `AGENTS.md`、场景地图、确切 HIP/节点/参数/输出约定 |
| 派生安装态 | Codex 插件缓存 | 由本仓库 marketplace 安装，不直接编辑 |

## 能力

- 连接并核对用户可见的 Houdini 会话；
- 同步维护节点/VEX、`CTRL` 参数和下游消费者；
- 保全用户现有 CTRL/TOP 值、表达式、Ramp、Seed、关键帧与恢复状态；
- 维护料堆宏观形状、边界约束、分阶段挖掘/松弛和表面细节；
- 审计 TOP/Wedge/PDG 基数、语义导出、索引继承和大批量预检；
- 默认导出 Z-up USD，并仅在源坐标证据要求时通过共享 LOP 做 X 轴 90°转换；
- 修改完成后默认停止，把烹饪、属性回读、截图和视觉验收交给用户；根据用户实测反馈继续修复。

## 本地安装

在 PowerShell 7 中执行：

```powershell
codex plugin marketplace add 'F:\Resources\Projects\CodexPlugins\houdini'
codex plugin add 'houdini@houdini-agent-local'
```

安装后新建 Codex 任务，用 Houdini、HIP、VEX、CTRL、TOP 或 PDG 请求触发 `manage-houdini-scene`。旧任务不能作为新安装发现的充分证明。

## 更新

1. 只修改本仓库源码。
2. 仅运行防止安装损坏所需的 Skill/插件清单结构检查，不跑功能测试。
3. 使用系统 `plugin-creator` 更新插件 cachebuster。
4. 重新安装 `houdini@houdini-agent-local`；安装器成功返回插件 ID、版本和路径后停止，Skill 发现与实际行为交给用户。

## Codex plugin source and installation

`AGENTS.md` governs this repository's maintenance. Runtime behavior is loaded from
`plugins/houdini/skills/`, not from the source-root AGENTS.md in other projects.
Each consumer project stays independent.

```powershell
codex plugin marketplace add 'F:\Resources\Projects\CodexPlugins\houdini'
codex plugin add 'houdini@houdini-agent-local'
```

After installation, start a new Codex task to pick up the installed Skill metadata.
Read only the Skill and references relevant to the task. Native applications and
MCP dependencies must be available separately; installing Skills does not prove a
live connection or grant additional permissions.
