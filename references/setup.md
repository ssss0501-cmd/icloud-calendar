# 前置准备与故障排查

## 1. 账号前提

- Apple ID 已开启**双重认证**（两步验证）。未开启：iPhone「设置 → 点头像 → 密码与安全性 → 双重认证」。
- 第三方客户端（含本工具）**不能**使用 Apple ID 登录密码，必须使用 **App 专用密码**。

## 2. 生成 App 专用密码

1. 浏览器登录 [appleid.apple.com](https://appleid.apple.com)。
2. 进入「安全」→「App 专用密码」→ 生成一个密码。
3. 格式形如 `xxxx-xxxx-xxxx-xxxx`，保存好；这串密码等同于访问 iCloud 日历的权限，不要外传。

## 3. 配置环境变量

凭据只走环境变量，不写进脚本：

- Windows PowerShell（当前会话临时生效）：
  ```powershell
  $env:ICLOUD_USER="你的AppleID邮箱"
  $env:ICLOUD_APP_PASSWORD="xxxx-xxxx-xxxx-xxxx"
  ```
- macOS / Linux：
  ```bash
  export ICLOUD_USER="你的AppleID邮箱"
  export ICLOUD_APP_PASSWORD="xxxx-xxxx-xxxx-xxxx"
  ```
- 可选环境变量：`ICLOUD_TZ`（时区，默认 `Asia/Shanghai`）、`ICLOUD_CALDAV_URL`（默认 `https://caldav.icloud.com`）。

## 4. 安装依赖

```bash
python -m pip install caldav
```

## 5. CalDAV 连接参数（供排障核对）

| 项 | 值 |
|---|---|
| 服务器 | `https://caldav.icloud.com`，端口 443，HTTPS |
| 用户名 | Apple ID 邮箱 |
| 密码 | App 专用密码 |

## 6. 常见问题

- **认证失败 / 401**：确认用的是专用密码而非登录密码；确认双重认证已开启；专用密码被撤销后需重新生成。
- **连接超时**：检查网络能否访问 `caldav.icloud.com`；部分网络环境需要代理，可通过 `ICLOUD_CALDAV_URL` 或系统代理调整。
- **手机上看不到新事件**：iPhone 与写入账号为同一 Apple ID；确认「设置 → 头像 → iCloud → 日历」开关已开；在日历列表下拉刷新，同步通常几秒到几分钟。
- **全天事件时间错位**：全天事件按日期写入，不要带时分；结束日期为次日（脚本自动处理）。
- **删除是包含匹配**：`delete --summary` 按标题包含关系匹配，先 `list-events` 核对再删除。
- **专用密码泄露**：到 Apple ID 页面「App 专用密码」撤销对应条目即可。
