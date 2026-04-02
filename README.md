# WKU Login

> Campus network auto-login & proxy tunnel manager for macOS

A lightweight menubar app for Wenzhou-Kean University students and faculty. Automatically authenticates to the campus Wi-Fi portal and manages a SOCKS5 proxy tunnel for accessing restricted services from China.

---

## Features

| Feature | Description |
|---------|-------------|
| **Campus Auto-Login** | Detects WKU network, authenticates to the Ruijie portal automatically |
| **Proxy Tunnel** | SSH SOCKS5 tunnel via GCE for NotebookLM, Google services |
| **Browser Proxy** | One-click macOS system proxy toggle for all browsers |
| **Auto-Connect** | Background monitor reconnects when portal session expires |
| **Multi-Role** | Student (WKU), Faculty (WKU-FACULTY), VPN (WKU-VPN) |
| **Multi-Language** | English, Korean, Chinese |

## Quick Start

**Web UI** (browser-based):
```bash
cd wkulogin
uv sync
uv run python -m uvicorn wkulogin.server:app --port 5050
# Open http://localhost:5050
```

**Menubar App** (macOS tray):
```bash
uv run wkulogin
```

On first launch, you will be prompted to enter your WKU username and password. Credentials are stored locally at `~/.wkulogin/config.yaml`.

## Menubar

The app lives in the macOS menu bar with a colored status indicator:

- `GREEN` — Campus authenticated + tunnel active
- `YELLOW` — Partial (one active, one not)
- `GRAY` — Everything off / off campus

Click the icon to access controls:

```
WKU Campus Login (WKU-FACULTY)
  [status lamp] Authenticated
  Login | Logout
────────────────────
Proxy Tunnel
  [status lamp] Tunnel :1080
  Start/Stop Tunnel
  [status lamp] Browser proxy
  Enable/Disable Browser
────────────────────
Auto Connect [ON/OFF]
────────────────────
User Type > Student | Faculty | VPN
Language   > EN | KO | ZH
Preferences...
Quit
```

## Network Roles

| Role | Wi-Fi SSID | Portal |
|------|-----------|--------|
| Student | WKU | login.wku.edu.cn:444 |
| Faculty/Staff | WKU-FACULTY | login.wku.edu.cn:444 |
| VPN | WKU-VPN | login.wku.edu.cn:444 |

## Browser Proxy — What It Does

When you enable **Browser Proxy**, the app configures macOS system-level SOCKS5 proxy settings. This affects **all browsers** (Chrome, Safari, Arc, Firefox, etc.) simultaneously.

| Setting | OFF (default) | ON |
|---------|:---:|:---:|
| Browser traffic route | Direct (China IP) | Via GCE US server (US IP) |
| NotebookLM | Blocked (location unsupported) | **Accessible** |
| Google services | Blocked/slow | **Full speed** |
| ChatGPT web | Blocked | **Accessible** |
| Domestic sites | Normal | Slower (routed via US) |
| localhost / LAN | Normal | Normal (bypassed) |

**Important**: If the tunnel dies while browser proxy is ON, the app automatically disables browser proxy to prevent internet blackout. You will see a notification.

**Bypass list** (not routed through proxy): `*.local`, `127.0.0.1`, `localhost`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`

**Recommendation**: Enable browser proxy only when you need to access blocked services, then disable it when done for best performance on domestic sites.

## Requirements

- macOS 13+
- Python 3.11+
- `autossh` (for proxy tunnel): `brew install autossh`
- SSH access to GCE `nlm-proxy` (for proxy tunnel only)

---

# WKU Login (한국어)

> 캠퍼스 네트워크 자동 로그인 & 프록시 터널 관리 (macOS)

원저우킨대학교 학생 및 교직원을 위한 경량 메뉴바 앱입니다. 캠퍼스 Wi-Fi 포털에 자동 인증하고, 중국에서 차단된 서비스(NotebookLM 등) 접속을 위한 SOCKS5 프록시 터널을 관리합니다.

### 주요 기능

| 기능 | 설명 |
|------|------|
| **캠퍼스 자동 로그인** | WKU 네트워크 감지 후 Ruijie 포털 자동 인증 |
| **프록시 터널** | GCE 경유 SSH SOCKS5 터널 (NotebookLM, Google 서비스) |
| **브라우저 프록시** | 원클릭 macOS 시스템 프록시 토글 |
| **자동 연결** | 포털 세션 만료 시 백그라운드 자동 재연결 |
| **다중 역할** | 학생(WKU), 교수(WKU-FACULTY), VPN(WKU-VPN) |
| **다국어** | 영어, 한국어, 중국어 |

### 빠른 시작

**웹 UI** (브라우저):
```bash
cd wkulogin && uv sync
uv run python -m uvicorn wkulogin.server:app --port 5050
# http://localhost:5050 접속
```

**메뉴바 앱** (macOS 트레이):
```bash
uv run wkulogin
```

첫 실행 시 WKU 아이디와 비밀번호를 입력하라는 창이 뜹니다. 인증 정보는 `~/.wkulogin/config.yaml`에 로컬 저장됩니다.

### 네트워크 역할

| 역할 | Wi-Fi SSID | 포털 |
|------|-----------|------|
| 학생 | WKU | login.wku.edu.cn:444 |
| 교수/교직원 | WKU-FACULTY | login.wku.edu.cn:444 |
| VPN | WKU-VPN | login.wku.edu.cn:444 |

### 브라우저 프록시 — 활성화 시 변경 사항

| 항목 | OFF (기본) | ON |
|------|:---:|:---:|
| 브라우저 트래픽 경로 | 직접 연결 (중국 IP) | GCE 미국 서버 경유 (미국 IP) |
| NotebookLM | 차단 (지역 미지원) | **접속 가능** |
| Google 서비스 | 차단/느림 | **정상 속도** |
| ChatGPT 웹 | 차단 | **접속 가능** |
| 국내 사이트 | 정상 | 느림 (미국 경유) |

**주의**: 터널이 죽으면 앱이 자동으로 브라우저 프록시를 해제하여 인터넷 차단을 방지합니다.

---

# WKU Login (中文)

> 校园网络自动登录 & 代理隧道管理器 (macOS)

为温州肯恩大学师生打造的轻量级菜单栏应用。自动认证校园Wi-Fi门户，管理SOCKS5代理隧道以访问受限服务（NotebookLM等）。

### 主要功能

| 功能 | 说明 |
|------|------|
| **校园自动登录** | 检测WKU网络，自动认证锐捷门户 |
| **代理隧道** | 通过GCE的SSH SOCKS5隧道（NotebookLM、Google服务） |
| **浏览器代理** | 一键切换macOS系统代理 |
| **自动连接** | 门户会话过期时后台自动重连 |
| **多角色** | 学生(WKU)、教师(WKU-FACULTY)、VPN(WKU-VPN) |
| **多语言** | 英语、韩语、中文 |

### 快速开始

**网页界面** (浏览器):
```bash
cd wkulogin && uv sync
uv run python -m uvicorn wkulogin.server:app --port 5050
# 访问 http://localhost:5050
```

**菜单栏应用** (macOS托盘):
```bash
uv run wkulogin
```

首次运行时会弹出窗口要求输入WKU用户名和密码。凭据保存在 `~/.wkulogin/config.yaml`。

### 网络角色

| 角色 | Wi-Fi SSID | 门户 |
|------|-----------|------|
| 学生 | WKU | login.wku.edu.cn:444 |
| 教师/职员 | WKU-FACULTY | login.wku.edu.cn:444 |
| VPN | WKU-VPN | login.wku.edu.cn:444 |

### 浏览器代理 — 启用后的变化

| 项目 | 关闭 (默认) | 开启 |
|------|:---:|:---:|
| 浏览器流量路由 | 直连 (中国IP) | 经GCE美国服务器 (美国IP) |
| NotebookLM | 被封锁 (不支持地区) | **可访问** |
| Google服务 | 被封锁/慢 | **正常速度** |
| ChatGPT网页版 | 被封锁 | **可访问** |
| 国内网站 | 正常 | 较慢 (经美国) |

**注意**：隧道断开时，应用会自动关闭浏览器代理以防止网络中断。

---

## License

MIT

## Author

Chungil (Chad) Chae — Wenzhou-Kean University
