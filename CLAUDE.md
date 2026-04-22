# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Pomodoro Clock - A desktop番茄钟 application built with Electron. The main implementation is in `pomodoro/` directory.

## Project Structure

```
D:/
├── pomodoro/              # Main Electron app
│   ├── src/
│   │   ├── main.js        # Electron main process (window, tray, IPC)
│   │   └── index.html     # Renderer (UI, timer logic, SVG progress ring)
│   ├── package.json
│   └── pomodoro.py        # Python alternative (not used)
├── SPEC.md                # Detailed specification document
└── .claude/               # Claude Code workspace config
```

## Common Commands

```bash
cd pomodoro
npx electron src/main.js   # Run the app
```

## UI Theme

- 使用浅色主题（背景 #f5f5f5），不要使用深色背景

## Architecture

- **Electron main process** (`main.js`): Window creation, tray icon management, app lifecycle
- **Renderer** (`index.html`): Single-file app with vanilla JS, SVG progress ring, timer logic
- **Tray**: Red circle tomato icon, minimizes to tray on close, context menu for show/quit
- **Timer modes**: Work (25min), Short Break (5min), Long Break (15min)
- **Auto-switch**: After 4 pomodoros, triggers long break; otherwise short break
