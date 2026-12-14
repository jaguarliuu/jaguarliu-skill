# Jaguarliu Skills

我的个人 AI Skill 合集。每个 skill 在 `skills/` 下独立维护，可以按需安装和更新。

## 目录

| Skill | 领域 | 用途 | 版本 |
| --- | --- | --- | --- |
| [Cinematic Forge](skills/cinematic-forge/) | Unreal Engine 5 | 可玩关卡搭建、材质与灯光、环境美术、电影镜头、性能分析和打包排错 | [2.0.0](skills/cinematic-forge/SKILL.md) |

## 使用单个 skill

打开上表中的目录，查看对应说明与运行条件。安装时将所选 skill 的整个文件夹复制到宿主的技能目录，保留 `SKILL.md`、脚本、资料和模板的相对路径。

例如，使用 Codex 时可以将 [Cinematic Forge](skills/cinematic-forge/README.md) 放到 `~/.codex/skills/cinematic-forge/`。重新加载后，试着输入下面的请求。

> 用 $cinematic-forge 评审这个 UE5 车站场景。先检查玩家动线，再分析玻璃反射和列车进站时的卡顿。只读分析，列出还需要哪些证据。

## 仓库布局

```text
skills/
└── cinematic-forge/
    ├── SKILL.md
    ├── README.md
    ├── agents/
    ├── assets/
    ├── references/
    └── scripts/
```

新增 skill 时，在 `skills/` 下建立与 skill 名称一致的同级文件夹，并在上表添加一行。每个 skill 自己记录版本、依赖和使用说明。
