---
name: slack-messaging
description: Use when asked to search, send, or read Slack messages, inspect Slack channels, summarize Slack threads, test Slack messaging integrations, or interact with a Slack workspace through the Slack Web API.
---

# Slack Messaging

Use this skill to operate Slack through the standard Slack Web API. Prefer bot tokens for automation and user tokens only when the user explicitly needs user-scoped access.

## Authentication

Supported environment variables:

- `SLACK_BOT_TOKEN`: preferred for channel reads, posting bot messages, and reactions
- `SLACK_USER_TOKEN`: optional fallback for user-scoped search or workspace access
- `SLACK_DEFAULT_CHANNEL`: optional default channel ID or channel name

Never print Slack tokens. If no token is configured, ask the user to provide a Slack token with the scopes required for the requested operation.

Common scopes:

- Read channels: `channels:read`, `groups:read`, `im:read`, `mpim:read`
- Read messages: `channels:history`, `groups:history`, `im:history`, `mpim:history`
- Send messages: `chat:write`
- Search messages with a user token: `search:read`
- Reactions: `reactions:write`

## Command Script

Use `scripts/slack-messaging.sh` for common operations. It wraps Slack Web API calls, avoids echoing tokens, and uses `jq` when available for readable output.

```bash
./scripts/slack-messaging.sh auth
./scripts/slack-messaging.sh channels --limit 100
./scripts/slack-messaging.sh read --channel <channel-id-or-name> --limit 25
./scripts/slack-messaging.sh send --channel <channel-id-or-name> --message "Deployment complete"
./scripts/slack-messaging.sh search --query "deployment complete" --limit 20
./scripts/slack-messaging.sh react --channel <channel-id-or-name> --timestamp <ts> --emoji eyes
./scripts/slack-messaging.sh thread --channel <channel-id-or-name> --timestamp <ts>
```

## Workflow

1. Run `auth` to confirm the token is valid.
2. Resolve channel names to channel IDs before reading, posting, or reacting.
3. For send/reaction operations, confirm target channel and message content if the user’s intent is ambiguous.
4. For summaries, fetch the relevant channel history or thread replies, then summarize with timestamps and speaker names when available.

## Common Operations

### Check Token

```bash
./scripts/slack-messaging.sh auth
```

### List Channels

```bash
./scripts/slack-messaging.sh channels --limit 100
```

### Read Channel Messages

```bash
./scripts/slack-messaging.sh read --channel engineering --limit 50
```

### Send Message

```bash
./scripts/slack-messaging.sh send --channel engineering --message "The deploy finished successfully."
```

### Search Messages

```bash
./scripts/slack-messaging.sh search --query "release checklist" --limit 20
```

### Add Reaction

```bash
./scripts/slack-messaging.sh react --channel engineering --timestamp 1775328963.076389 --emoji eyes
```

### Read Thread Replies

```bash
./scripts/slack-messaging.sh thread --channel engineering --timestamp 1775328963.076389
```

## Operational Rules

1. Never print tokens or credential-bearing request headers.
2. Use channel IDs for API calls whenever possible; resolve names first when needed.
3. Do not send, edit, delete, or react to messages unless the user explicitly requested that action or confirmed a draft.
4. Keep posted messages concise and attributable to the configured Slack app or token identity.
5. If Slack returns `missing_scope`, report the exact missing scope and the operation that required it.
