# ClaudePetLeiMi — Claude Code 状态桌宠

支持蕾米埃尔、艾尔妲、德蕾琪娜、林德薇恩、梦游布五套皮肤的桌面宠物，
实时演出你的 Claude Code 工作状态，顺便帮你盯着用量。

## 功能

### 状态桌宠

Claude Code 在干什么，桌宠就演什么（透明置顶小窗，任意拖动）。
原“表情”列为默认蕾米埃尔，右侧补充其他皮肤在同一状态下的对应动画：

| 表情 | 状态 | 什么时候出现 | 艾尔妲 | 德蕾琪娜 | 林德薇恩 | 梦游布 |
|:---:|---|---|:---:|:---:|:---:|:---:|
| <img src="skins/Remielle/02.gif" width="88"> | 干活中 | Claude 正在执行工具（读写文件、跑命令）| <img src="skins/Alda/02.gif" width="88" alt="艾尔妲"> | <img src="skins/Drechina/03.gif" width="88" alt="德蕾琪娜"> | <img src="skins/Lindwurm/03.gif" width="88" alt="林德薇恩"> | <img src="skins/Sunbringer/01.gif" width="88" alt="梦游布"> |
| <img src="skins/Remielle/01.gif" width="88"> | 思考中 | 正在生成回复、或两次工具调用之间 | <img src="skins/Alda/02.gif" width="88" alt="艾尔妲"> | <img src="skins/Drechina/03.gif" width="88" alt="德蕾琪娜"> | <img src="skins/Lindwurm/03.gif" width="88" alt="林德薇恩"> | <img src="skins/Sunbringer/01.gif" width="88" alt="梦游布"> |
| <img src="skins/Remielle/03.gif" width="88"> | 完成 | 回合结束（展示 10 秒）；空闲超 3 分钟也用这张待机 | <img src="skins/Alda/04.gif" width="88" alt="艾尔妲"> | <img src="skins/Drechina/04.gif" width="88" alt="德蕾琪娜"> | <img src="skins/Lindwurm/04.gif" width="88" alt="林德薇恩"> | <img src="skins/Sunbringer/01.gif" width="88" alt="梦游布"> |
| <img src="skins/Remielle/04.gif" width="88"> | 等你回复 | Claude 提问或请求授权，在等你 | <img src="skins/Alda/01.gif" width="88" alt="艾尔妲"> | <img src="skins/Drechina/02.gif" width="88" alt="德蕾琪娜"> | <img src="skins/Lindwurm/02.gif" width="88" alt="林德薇恩"> | <img src="skins/Sunbringer/01.gif" width="88" alt="梦游布"> |
| <img src="skins/Remielle/05.gif" width="88"> | 出错了 | 工具执行失败，或 API 报错（连接中断 / 重试失败，从 transcript 补判）| <img src="skins/Alda/01.gif" width="88" alt="艾尔妲"> | <img src="skins/Drechina/02.gif" width="88" alt="德蕾琪娜"> | <img src="skins/Lindwurm/02.gif" width="88" alt="林德薇恩"> | <img src="skins/Sunbringer/01.gif" width="88" alt="梦游布"> |
| <img src="skins/Remielle/06.gif" width="88"> | 待机 | 没有活跃会话 | <img src="skins/Alda/03.gif" width="88" alt="艾尔妲"> | <img src="skins/Drechina/01.gif" width="88" alt="德蕾琪娜"> | <img src="skins/Lindwurm/01.gif" width="88" alt="林德薇恩"> | <img src="skins/Sunbringer/01.gif" width="88" alt="梦游布"> |

新开 Claude Code 会话时桌宠自动启动，多会话并发时跟随最近有动静的那个。

### 用量详情面板

复刻 Claude Desktop 的 Usage 页：5 小时窗 / 周限额（含各模型单独限额）/ 额外用量，
每项带进度条、重置时间和百分比，用量烧到 80% 进度条变红并弹系统通知。
数据直连官方用量接口（180 秒刷新），底部 ⟳ 可手动刷新。
底部 Projection 行按最近一小时的消耗速率外推：预计某限额会在重置前烧完时
红字标出撞线时刻（如 `Fable runs out ~6:30 PM`），能撑到重置则提示 On pace，
帮你把每个刷新窗口用满（挂机没消耗或采样不足 10 分钟时不显示）。

### 会话状态面板

列出所有活跃的 Claude Code 会话：状态动词（Doodling… / Pondering… / Waiting…）、
会话标题、context window 用量进度条、最后活动时间。

### 托盘与菜单

- **托盘左键**：新建一个 Claude Desktop 对话
- **托盘右键 / 桌宠右键**：仿亚克力菜单 —— Show App（打开 Claude Desktop）/
  用量详情 / 会话状态 / 高级 / 检查更新 / 退出
- **高级菜单**：开启通知 / 切换主题 / 切换皮肤 / 卸载
- **双击桌宠**：打开用量详情
- **切换皮肤**：右键桌宠或托盘 → 高级 → 切换皮肤（在切换主题下方），即时生效并记住选择
- 面板点击空白处自动关闭

### 桌宠皮肤

内置蕾米埃尔（默认）、艾尔妲、德蕾琪娜、林德薇恩、梦游布五套皮肤，
Windows 和 macOS 共用资源。所有皮肤统一放在 `skins/` 下，默认蕾米埃尔的目录为 `skins/Remielle/`。
切换皮肤保留当前工作状态，不需要重启。

各皮肤与状态的对应动画见上方状态表。艾尔妲干活中、思考中用 `02.gif`，
完成用 `04.gif`，等你回复、出错了用 `01.gif`，待机（含空闲超过 3 分钟）用 `03.gif`。
德蕾琪娜、林德薇恩干活中、思考中用 `03.gif`，完成用 `04.gif`，
等你回复、出错了用 `02.gif`，待机（含空闲超过 3 分钟）用 `01.gif`；梦游布所有状态共用一张动画。

右键桌宠或托盘 → **高级 → 切换皮肤**，选择角色即可生效。
“切换皮肤”位于“切换主题”下方，当前皮肤前显示勾选标记，重启后恢复上次选择。
所有皮肤使用固定画布，并按蕾米埃尔待机形象统一可见高度、水平中心和底部基线。
切换皮肤保留窗口坐标，保持角色比例及动画中的相对位移。
“高级 → 切换主题”仍用于用量 / 会话面板的套件外观。

添加自定义皮肤：在项目或安装目录的 `skins/` 下新建文件夹（文件夹名即菜单名称），
放入 `01.gif`～`06.gif`，再次打开菜单即可选择。自定义皮肤默认使用上方蕾米埃尔一列的编号。
四张动画的皮肤缺少 `05.gif` 时复用 `04.gif`，缺少 `06.gif` 时复用 `01.gif`；
其他缺失编号复用该皮肤编号最小的 GIF。只有一张动画也可使用（命名为 `01.gif`）。
加载失败时保留原皮肤；启动时若已选皮肤被移除或损坏，自动回到默认皮肤。

### 自动更新

每 24 小时自动检查新版本，静默更新后自动重启；菜单里也可手动"检查更新"。

## 安装

### Windows

前提：Windows 10/11 + [Python 3.10+](https://www.python.org/downloads/)（勾选 Add to PATH）+ Claude Code。

```powershell
irm https://raw.githubusercontent.com/zzixxxx/ClaudePetLeiMi/main/install.ps1 | iex
```

装完桌宠自动出现在右下角；正在运行的 Claude Code 会话需重启后才会驱动桌宠。
重复运行同一命令即为升级。

### macOS（实验性，未经真机测试）

> ⚠️ macOS 版目前**没有在真实 Mac 上测试过**：核心逻辑与面板渲染已在
> 开发机验证，但窗口/菜单栏/通知等原生交互属于盲写，遇到跑不起来
> 属正常，请带着 `--diag` 输出提 issue 或反馈。

前提：macOS 12+ + python3 + Claude Code。

```bash
curl -fsSL https://raw.githubusercontent.com/zzixxxx/ClaudePetLeiMi/main/install.sh | bash
```

自动装依赖（pyobjc/pillow）、合并 hooks、配置 LaunchAgent 开机自启。
与 Windows 版共享 petcore 核心逻辑，平台差异：右键菜单是原生 NSMenu、
托盘换成菜单栏徽章、通知走 osascript、凭证支持从 Keychain 读取
（Claude Code 在 mac 上默认存 Keychain，首次访问系统可能弹授权）。

## 卸载

右键菜单点「卸载」（有二次确认），或运行：

```powershell
irm https://raw.githubusercontent.com/zzixxxx/ClaudePetLeiMi/main/uninstall.ps1 | iex
```

自动停止桌宠、清理 `~/.claude/settings.json` 里的相关配置（其余配置不动）、
删除快捷方式和安装目录。

## 使用小抄

| 操作 | 效果 |
|---|---|
| 左键拖动桌宠 | 移动位置（会记住）|
| 双击桌宠 | 用量详情 |
| 右键桌宠 / 托盘 | 菜单 |
| 托盘左键 | 新建 Claude Desktop 对话 |
| 右键 → 高级 → 切换皮肤 | 即时换皮肤，并记住选择 |

## 遇到问题

用量拿不到数据时，跑一下诊断并按提示处理：

```powershell
# Windows
python "$env:LOCALAPPDATA\ClaudePetLeiMi\claude_pet.pyw" --diag
```

```bash
# macOS
python3 "$HOME/Library/Application Support/ClaudePetLeiMi/claude_pet_mac.py" --diag
```

它会逐项检查：Claude Code 登录凭证 → 用量接口连通性 → statusline 兜底数据 → hooks 是否生效。
