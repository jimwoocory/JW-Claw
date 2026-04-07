# Notification Contract

## Purpose

`notifications.py` defines the lightweight receipt/notification contract for platform execution events.

## Core Types

- `Notification`
- `NotificationCenter`

## Current Notification Kinds

- `async_submitted`
- `async_completed`
- `async_failed`
- `async_cancelled`
- `async_requeued`

## Current Real Entry Points

- `HarnessAstrBotBridge.get_notification_summary_text(...)`
- `openclaw_core_v2` plugin command:
  - `/oc2_notifications`
