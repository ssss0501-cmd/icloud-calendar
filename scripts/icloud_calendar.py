# -*- coding: utf-8 -*-
"""
iCloud 日历直写工具（CalDAV）。

凭据通过环境变量读取，不要把 App 专用密码写进脚本或提交到版本库：
  ICLOUD_USER          Apple ID 邮箱
  ICLOUD_APP_PASSWORD  Apple ID 专用密码（非登录密码）
  ICLOUD_TZ            可选，时区，默认 Asia/Shanghai
  ICLOUD_CALDAV_URL   可选，覆盖默认服务器 https://caldav.icloud.com

依赖：python -m pip install caldav

子命令：
  list-calendars                                    列出账号下所有日历
  list-events  --date 2026-12-26 [--calendar 个人] 列出指定日期事件
  add          --summary "标题" --start "2026-03-01 09:00" [选项]  新增事件
  delete       --summary "标题" [--calendar 个人]   删除标题匹配的事件

add 选项：
  --end "2026-03-01 09:30"   结束时间（定时事件可省略，默认 1 小时后）
  --all-day                   全天事件（--start 只填日期 YYYY-MM-DD）
  --description "备注"        地点/联系人/材料等说明
  --calendar "个人"           目标日历名（省略写入第一个日历）
  --remind-minutes 30         定时事件提前 N 分钟提醒；0=不提醒；全天事件固定提前 1 天
"""
import argparse
import os
import sys
import uuid
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

import caldav

DEFAULT_URL = "https://caldav.icloud.com"


def get_tz():
    return ZoneInfo(os.getenv("ICLOUD_TZ", "Asia/Shanghai"))


def esc(text):
    return (str(text)
            .replace("\\", "\\\\")
            .replace(";", "\\;")
            .replace(",", "\\,")
            .replace("\n", "\\n"))


def connect():
    user = os.getenv("ICLOUD_USER")
    pwd = os.getenv("ICLOUD_APP_PASSWORD")
    if not user or not pwd:
        sys.exit("缺少环境变量 ICLOUD_USER / ICLOUD_APP_PASSWORD，见 references/setup.md")
    url = os.getenv("ICLOUD_CALDAV_URL", DEFAULT_URL)
    client = caldav.DAVClient(url=url, username=user, password=pwd)
    return client.principal().calendars()


def pick_calendar(calendars, name):
    if not name:
        return calendars[0]
    cal = next((c for c in calendars if c.name == name), None)
    if cal is None:
        sys.exit(f"未找到日历：{name}；可用：{[c.name for c in calendars]}")
    return cal


def parse_times(args, tz):
    if args.all_day:
        d = date.fromisoformat(args.start)
        return d, d + timedelta(days=1), True
    start = datetime.strptime(args.start, "%Y-%m-%d %H:%M").replace(tzinfo=tz)
    end = (datetime.strptime(args.end, "%Y-%m-%d %H:%M").replace(tzinfo=tz)
           if args.end else start + timedelta(hours=1))
    return start, end, False


def build_ical(summary, description, start, end, all_day, remind_minutes, tz_name):
    uid = f"{uuid.uuid4()}@icloud-calendar-skill"
    now = datetime.now(ZoneInfo(tz_name)).strftime("%Y%m%dT%H%M%S")
    if all_day:
        dt_start = f"DTSTART;VALUE=DATE:{start.strftime('%Y%m%d')}"
        dt_end = f"DTEND;VALUE=DATE:{end.strftime('%Y%m%d')}"
        trigger = "-P1D"
    else:
        dt_start = f"DTSTART;TZID={tz_name}:{start.strftime('%Y%m%dT%H%M%S')}"
        dt_end = f"DTEND;TZID={tz_name}:{end.strftime('%Y%m%dT%H%M%S')}"
        trigger = f"-PT{int(remind_minutes)}M"

    alarm = ""
    if remind_minutes != 0:
        alarm = (
            "BEGIN:VALARM\r\n"
            f"TRIGGER:{trigger}\r\n"
            "ACTION:DISPLAY\r\n"
            f"DESCRIPTION:{esc(summary)}\r\n"
            "END:VALARM\r\n"
        )

    return (
        "BEGIN:VCALENDAR\r\n"
        "VERSION:2.0\r\n"
        "PRODID:-//doubao//icloud-calendar-skill//zh_CN\r\n"
        "BEGIN:VEVENT\r\n"
        f"UID:{uid}\r\n"
        f"DTSTAMP:{now}\r\n"
        f"{dt_start}\r\n"
        f"{dt_end}\r\n"
        f"SUMMARY:{esc(summary)}\r\n"
        f"DESCRIPTION:{esc(description)}\r\n"
        f"{alarm}"
        "END:VEVENT\r\n"
        "END:VCALENDAR\r\n"
    )


def cmd_list_calendars(args, calendars):
    for c in calendars:
        print(c.name, "|", c.url)


def cmd_list_events(args, calendars):
    cal = pick_calendar(calendars, args.calendar)
    day = date.fromisoformat(args.date)
    evs = cal.search(start=day, end=day + timedelta(days=1), event=True)
    if not evs:
        print("当日无事件")
    for e in evs:
        print("-----")
        print(e.data)


def cmd_add(args, calendars):
    tz = get_tz()
    cal = pick_calendar(calendars, args.calendar)
    start, end, all_day = parse_times(args, tz)
    ical = build_ical(args.summary, args.description, start, end, all_day,
                      args.remind_minutes, tz.key)
    cal.add_event(ical=ical)
    print(f"已写入日历【{cal.name}】：{args.summary} @ {args.start}")


def cmd_delete(args, calendars):
    cal = pick_calendar(calendars, args.calendar)
    evs = cal.search(event=True)
    removed = 0
    for e in evs:
        if args.summary in e.data:
            e.delete()
            removed += 1
    print(f"已删除 {removed} 条匹配事件")


def main():
    ap = argparse.ArgumentParser(description="iCloud 日历直写工具（CalDAV）")
    sub = ap.add_subparsers(dest="command", required=True)

    p_lc = sub.add_parser("list-calendars", help="列出所有日历")
    p_lc.set_defaults(func=cmd_list_calendars)

    p_le = sub.add_parser("list-events", help="列出指定日期事件")
    p_le.add_argument("--date", required=True, help="YYYY-MM-DD")
    p_le.add_argument("--calendar", help="日历名")
    p_le.set_defaults(func=cmd_list_events)

    p_add = sub.add_parser("add", help="新增事件")
    p_add.add_argument("--summary", required=True, help="日程标题")
    p_add.add_argument("--start", required=True,
                       help="定时 'YYYY-MM-DD HH:MM'；全天 'YYYY-MM-DD'")
    p_add.add_argument("--end", help="结束时间，定时事件可省略")
    p_add.add_argument("--all-day", action="store_true", help="全天事件")
    p_add.add_argument("--description", default="", help="备注/描述")
    p_add.add_argument("--calendar", help="目标日历名")
    p_add.add_argument("--remind-minutes", type=int, default=30,
                       help="提前 N 分钟提醒，0=不提醒")
    p_add.set_defaults(func=cmd_add)

    p_del = sub.add_parser("delete", help="删除标题匹配的事件")
    p_del.add_argument("--summary", required=True, help="标题（包含匹配）")
    p_del.add_argument("--calendar", help="日历名")
    p_del.set_defaults(func=cmd_delete)

    args = ap.parse_args()
    calendars = connect()
    args.func(args, calendars)


if __name__ == "__main__":
    main()
