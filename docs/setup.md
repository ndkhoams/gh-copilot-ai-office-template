# Setup

## 1. Create an office repository

Use this repository as a GitHub Template, or copy it into a new repository.

## 2. Initialize local state

Run:

```sh
./scripts/bootstrap.sh
```

The script creates only empty, user-owned local directories. It does not create credentials or connect services.

## 3. Add local configuration

Copy `config/user.example.yml` to `config/user.local.yml`, then fill only the values you are authorized to store locally.

Never copy tokens or API keys into `config/office.template.yml` or commit `config/user.local.yml`.

## 4. Configure infrastructure

Set Oracle and Tailscale values only in user-local configuration:

- Oracle host
- Oracle region, if applicable
- Tailscale network
- Tailscale device name, if applicable

Do not use private infrastructure values in shared template files.

## 5. Configure employee profiles

Copy `employees/employee-profile.template.md` into `employees/active/EMPLOYEE-01.md`. Replace the placeholder text as needed. Keep active profiles out of Git through the repository ignore rules.

## 6. Validate

Run:

```sh
./scripts/validate-template.sh
```
