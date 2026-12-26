# Muse Network ping adapter

Use the office task API as the provider-neutral source of truth for pings:
create a task addressed to the intended agent, or associate it with the
existing job. A ping is a notification, not approval to expand task scope.

If a Muse Network integration is configured, place it behind an adapter:

- Read its base URL and credential from the runtime's secret store/environment;
  never put either in this template, task detail, logs or generated reports.
- Send only the minimum notification fields: destination agent ID, task/job
  ID, short event type and a link/path that the recipient is authorized to read.
- Treat timeouts and non-success responses as delivery failures. Keep the
  task open and visible on the office board; do not report a successful ping
  unless the adapter confirms delivery.
- Use bounded retries with backoff and an idempotency key derived from the
  task/event, so retries do not create duplicate notifications.
- Provide a no-network mode for setup and tests. Do not invent a provider URL
  or assume a particular Muse Network API contract.

This template does not enable an external network connection by default.
