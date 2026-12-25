# icloud-calendar

一个 Doubao / Agent 技能（Skill）：通过 CalDAV 直写 iCloud（苹果）日历，支持新增、查询、删除日程和列出日历。写入后自动同步到登录同一 Apple ID 的 iPhone / iPad / Mac。

## 功能

- 列出账号下所有日历
- 新增定时事件或全天事件，支持提醒（定时默认提前 30 分钟，全天默认提前 1 天）
- 按日期查询已有事件
- 按标题删除事件

## 前置条件

1. Python 3.9 及以上版本。
2. Apple ID 已开启**双重认证**。
3. 在 [appleid.apple.com](https://appleid.apple.com) 生成一个 **App 专用密码**（格式 `xxxx-xxxx-xxxx-xxxx`），第三方客户端不能使用登录密码。
4. 安装依赖（也可用 `python -m pip install -r requirements.txt`）：

```bash
python -m pip install caldav
```

## 配置凭据（环境变量，勿写进代码）

- Windows PowerShell：

```powershell
$env:ICLOUD_USER="你的AppleID邮箱"
$env:ICLOUD_APP_PASSWORD="xxxx-xxxx-xxxx-xxxx"
```

- macOS / Linux：

```bash
export ICLOUD_USER="你的AppleID邮箱"
export ICLOUD_APP_PASSWORD="xxxx-xxxx-xxxx-xxxx"
```

可选环境变量：`ICLOUD_TZ`（时区，默认 `Asia/Shanghai`）、`ICLOUD_CALDAV_URL`（默认 `https://caldav.icloud.com`）。

## 安装到 Agent

将整个 `icloud-calendar` 文件夹放入 Agent 的 `.user_skills/` 目录即可。

## 用法

```bash
# 列出日历
python scripts/icloud_calendar.py list-calendars

# 新增定时事件
python scripts/icloud_calendar.py add \
  --summary "自考报名截止" \
  --start "2027-03-01 09:00" \
  --end "2027-03-01 09:30" \
  --description "备注" \
  --calendar "个人" \
  --remind-minutes 30

# 新增全天事件
python scripts/icloud_calendar.py add \
  --summary "毕业论文答辩" \
  --start "2027-04-17" \
  --all-day \
  --calendar "个人"

# 查询某日事件
python scripts/icloud_calendar.py list-events --date 2027-04-17 --calendar "个人"

# 删除标题匹配的事件（先查询核对）
python scripts/icloud_calendar.py delete --summary "测试日程" --calendar "个人"
```

## 目录结构

```
icloud-calendar/
├── SKILL.md                  # 技能定义与触发规则
├── requirements.txt           # Python 依赖
├── scripts/
│   └── icloud_calendar.py     # 日历增 / 查 / 删脚本
└── references/
    └── setup.md              # 账号准备、参数与排障
```

## 安全说明

- 凭据只通过环境变量读取，仓库内不含任何真实账号或专用密码。
- App 专用密码等同于 iCloud 日历访问权限；如泄露，到 Apple ID 页面撤销对应条目即可。
- 本技能仅操作 iCloud 日历，不涉及钉钉、飞书、Google 日历。

## 许可证

[MIT License](LICENSE)。可自由使用、修改与再分发，保留版权声明即可。
