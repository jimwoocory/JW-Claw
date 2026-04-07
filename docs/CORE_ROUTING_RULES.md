# Core Routing Rules

## Overview

Routing happens in `jw_claw/core_v2/router.py`.

The router decides whether a message should:

- enter a domain workflow
- be handled as a direct command
- fall back to chat
- be blocked before planning

## Routing Order

Routing is evaluated in this order:

1. blocked-pattern check
2. slash-command routing
3. keyword-intent routing
4. chat fallback

This order is important because command matches should override fuzzy intent matches, and explicit block rules should stop the request before everything else.

## Command Prefix Rules

Current command prefixes:

- `mtoc_` → `marketing` + `domain_workflow`
- `mt_` → `marketing` + `domain_workflow`
- `oc_` → `general` + `direct_command`
- `oc2_` → `general` + `direct_command`
- `help` → `general` + `chat`

Examples:

- `/mtoc_news 新能源汽车` → marketing workflow
- `/mt_copy 写一条推广文案` → marketing workflow
- `/oc2_status` → general direct command

## Intent Keyword Rules

When the input is not a recognized command, the router uses keyword rules ordered by priority.

Current built-in patterns:

- `营销|推广|广告|文案|品牌|campaign|marketing`
  - domain: `marketing`
  - description: 营销相关意图
- `竞品|分析|数据|报告|analytics|competitor`
  - domain: `marketing`
  - description: 数据分析意图
- `热点|话题|新闻|trend|hot.*topic`
  - domain: `marketing`
  - description: 热点追踪意图
- `创意|文案|copy|slogan|标题`
  - domain: `marketing`
  - description: 创意文案意图
- `活动|策划|event|方案|plan`
  - domain: `marketing`
  - description: 活动策划意图

## Block Rules

Blocked patterns are runtime-configurable through `router.add_block_pattern(...)`.

If a block pattern matches, the router returns:

- `action = block`
- `metadata["reason"] = 匹配屏蔽规则: <pattern>`

The engine then converts that into a blocked `Result`.

## Confidence Model

- command routing uses high confidence, typically `0.95`
- generic direct commands use `0.9`
- keyword intent routing is capped at `0.9`
- unmatched chat fallback uses `0.3`

## Current Operational Meaning

For the current enterprise project, most important traffic should land in:

- marketing workflows for campaign work
- `oc2_*` direct commands for operational views and diagnostics

This is why current route design strongly prefers explicit command prefixes for stable behavior.
