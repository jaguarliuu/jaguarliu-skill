# ![Jaguarliu Skills](docs/header.svg)

<p align="center">
  面向 Codex 和 Claude Code 的中文技能库
</p>

<p align="center">
  <a href="#技能目录">技能目录</a>　·　
  <a href="#安装指南">安装指南</a>　·　
  <a href="#检查与更新">检查与更新</a>
</p>

## 技能目录

先安装 [Node.js](https://nodejs.org/) 和 [Git](https://git-scm.com/)。在项目根目录运行技能下方的命令，按提示选择 Agent 和安装范围。

<!-- catalog:start -->

| 分类 | 快速跳转 |
| --- | --- |
| 游戏开发 | [Cinematic Forge](#skill-cinematic-forge) |
| 音频制作 | [豆包语音与播客](#skill-doubao-voice) |

<a name="skill-cinematic-forge"></a>

### [Cinematic Forge](skills/cinematic-forge/)　`游戏开发` `v2.0.0`

用 Unreal Engine 5 搭建可玩关卡、制作过场镜头，排查材质、灯光与卡顿问题。可以先用截图做画面评审，也可以接入编辑器，对比同一机位修改前后的画面。

[使用指南](skills/cinematic-forge/README.md)　·　[技能说明](skills/cinematic-forge/SKILL.md)　·　[临海车站案例](skills/cinematic-forge/references/14-station-slice.md)　·　[返回目录](#技能目录)

```bash
npx skills add jaguarliuu/jaguarliu-skill --skill cinematic-forge
```

<details>
<summary>一键安装到 Codex 或 Claude Code</summary>

以下命令跳过安装确认，只安装到当前项目。请先阅读技能说明。

**Codex**

```bash
npx -y skills add jaguarliuu/jaguarliu-skill --skill cinematic-forge -a codex -y
```

**Claude Code**

```bash
npx -y skills add jaguarliuu/jaguarliu-skill --skill cinematic-forge -a claude-code -y
```

</details>

> **试一试**　用 `$cinematic-forge` 看看这张 UE5 车站截图。为什么金属车门看起来像塑料？保留原配色和构图，设计一组只改粗糙度的对比测试。

<a name="skill-doubao-voice"></a>

### [豆包语音与播客](skills/doubao-voice/)　`音频制作`

用豆包语音制作单人旁白和双人播客。可以先把新闻整理成对谈稿和分镜，再按角色分段配音，拼接 WAV 并对齐字幕和时间轴。离线试跑无需密钥，实际配音需自备火山引擎 API Key，可能产生费用。

[使用指南](skills/doubao-voice/README.md)　·　[技能说明](skills/doubao-voice/SKILL.md)　·　[播客流程](skills/doubao-voice/references/podcast.md)　·　[返回目录](#技能目录)

```bash
npx skills add jaguarliuu/jaguarliu-skill --skill doubao-voice
```

<details>
<summary>一键安装到 Codex 或 Claude Code</summary>

以下命令跳过安装确认，只安装到当前项目。请先阅读技能说明。

**Codex**

```bash
npx -y skills add jaguarliuu/jaguarliu-skill --skill doubao-voice -a codex -y
```

**Claude Code**

```bash
npx -y skills add jaguarliuu/jaguarliu-skill --skill doubao-voice -a claude-code -y
```

</details>

> **试一试**　用 `$doubao-voice` 把这篇新闻改成两分钟的双人对谈，给两位主持人标注重音和停顿，再配一份分镜表。先出稿，不调用语音服务。

<!-- catalog:end -->

## 安装指南

**从完整目录中选择技能**

```bash
npx skills add jaguarliuu/jaguarliu-skill
```

**仅查看技能名称和简介**

```bash
npx skills add jaguarliuu/jaguarliu-skill --list
```

| 安装选项 | 追加参数 |
| --- | --- |
| 指定 Codex | `-a codex` |
| 指定 Claude Code | `-a claude-code` |
| 全局安装 | `-g` |

<details>
<summary>GitHub 连接超时怎么办？</summary>

如果已配置 GitHub SSH，可改用 SSH 地址，技能选择方式相同。

```bash
npx skills add git@github.com:jaguarliuu/jaguarliu-skill.git
```

</details>

## 检查与更新

| 操作 | 命令 |
| --- | --- |
| 查看项目技能 | `npx skills list` |
| 查看全局技能 | `npx skills list -g` |
| 检查可用更新 | `npx skills check` |
| 更新已安装的技能 | `npx skills update` |

---

[返回目录](#技能目录) · [源码](skills/) · [CLI 文档](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) · [反馈问题](https://github.com/jaguarliuu/jaguarliu-skill/issues)

<!--
维护目录时运行 uv run scripts/update_readme.py，或在已安装 PyYAML 的环境中运行 python3 scripts/update_readme.py。
脚本读取 skills/*/SKILL.md 和可选的 agents/openai.yaml。自定义分类、简介、链接与示例见 docs/catalog.yml。
可追加 --check 检查目录是否最新。手写内容保留在 catalog 标记之外。
-->
