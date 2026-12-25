---
name: icloud-calendar
description: 通过 CalDAV 直写 iCloud（苹果）日历，支持新增、查询、删除日程和列出日历。当用户要求把对话中的安排、提醒、提醒事项、日程、事件、考试/答辩/报名/会议/约会/待办等事项录入或同步到 iPhone/iPad/Mac 系统日历、Apple 日历、iCloud 日历，或要求从一段对话中提取时间与事项并创建日程、设置定时提醒时使用；也适用于查询 iCloud 日历已有事件、删除误建日程。关键词：iCloud、Apple Calendar、iPhone 日历、CalDAV、日程、提醒、事件。不处理钉钉/飞书/谷歌等其他日历。
---

# iCloud 日历直写

通过 CalDAV 协议直接在用户的 iCloud 日历中新增、查询、删除日程，写入后自动同步到登录同一 Apple ID 的 iPhone/iPad/Mac。

## 前置检查

1. 凭据走环境变量 `ICLOUD_USER`（Apple ID 邮箱）和 `ICLOUD_APP_PASSWORD`（App 专用密码）。首次使用前先确认二者已设置；缺失时引导用户按 `references/setup.md` 开启双重认证并生成专用密码，不要向用户索要登录密码。
2. 依赖：`python -m pip install caldav`。
3. 脚本位置：`scripts/icloud_calendar.py`。下文命令中 `python` 按实际解释器调整（Windows 可用 `python`，macOS/Linux 通常为 `python3`）。

## 操作流程

### 1. 列出日历（首次使用或用户未指定日历名时）

```bash
python scripts/icloud_calendar.py list-calendars
```

拿到账号下真实日历名后再写入，避免凭猜测命名。

### 2. 新增日程

定时事件：

```bash
python scripts/icloud_calendar.py add \
  --summary "自考报名截止" \
  --start "2026-03-01 09:00" \
  --end "2026-03-01 09:30" \
  --description "扬大兽医学院502 裴老师" \
  --calendar "个人" \
  --remind-minutes 30
```

全天事件（`--start` 只填日期，结束日期自动取次日，默认提前 1 天提醒）：

```bash
python scripts/icloud_calendar.py add \
  --summary "毕业论文答辩" \
  --start "2026-04-17" \
  --all-day \
  --calendar "个人"
```

参数说明：

- `--summary`：标题（必填）。
- `--start`：开始时间；定时为 `YYYY-MM-DD HH:MM`，全天为 `YYYY-MM-DD`。
- `--end`：结束时间，定时事件可省略（默认 1 小时后）。
- `--all-day`：标记全天事件。
- `--description`：地点、联系人、材料等备注。
- `--calendar`：目标日历名；省略写入第一个日历。
- `--remind-minutes`：定时事件提前 N 分钟提醒，默认 30，`0` 为不提醒。

### 3. 查询某日事件

```bash
python scripts/icloud_calendar.py list-events --date 2026-12-26 --calendar "个人"
```

### 4. 删除事件

按标题包含匹配，删除前先用 `list-events` 核对：

```bash
python scripts/icloud_calendar.py delete --summary "测试日程" --calendar "个人"
```

## 提取与解析要求

- 对话中的相对时间（明天、下周三、月底、X 号）必须先换算成具体 `YYYY-MM-DD`（定时再补 HH:MM），时区按 `Asia/Shanghai`（可用环境变量 `ICLOUD_TZ` 覆盖）。
- 事项不明确时，先和用户确认标题、时间、日历归属；全天/定时、提醒时长可按上下文合理默认。
- 一次对话包含多个事项时，逐条调用 `add` 写入，每条完成后回读核对标题与时间。

## 安全与边界

- App 专用密码等同 iCloud 日历访问权限：只从环境变量读取，不得写进脚本、命令回显或交付物；泄露后引导用户到 Apple ID 页面撤销。
- 本工具只操作 iCloud 日历；不替代钉钉、飞书、谷歌日历的同步。
- 写入后同步到手机通常几秒到几分钟；手机未显示时，按 `references/setup.md` 的排障条目核对账号、iCloud 日历开关与网络。
