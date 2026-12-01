# Deployment and refresh

## GitHub repository

Initialize a repository in the extracted directory or copy its contents into an empty repository. Review staged files before your first commit.

```bash
git init -b main
git add .
git status --short
git commit -m "Build retail analytics portfolio demo"
```

The package includes the generated snapshot so reviewers can reproduce comparisons or run the demo offline. For a new project, add a license you are comfortable granting before making the repository public.

## Static hosting

Use a static host that accepts a folder upload or repository root. Expose only these paths, preserving their relative structure.

- `site/` contains the website. Its entry point is `/site/index.html`.
- `docs/` should include `case-study.md` and `services.md` for the public links.
- `outputs/` needs only `dashboard.js`, `forecast.csv`, `alerts.csv` and `executive_report.md`.

The root `index.html` redirects to `site/`. Include it to use the site at your domain root. Upload the public tree as a new release after a successful refresh. Check local navigation, CSV downloads, filters and sliders over HTTP. Keep the previous release available for rollback.

## Automated run on a Linux host

Install the dependencies in a virtual environment and use an OS scheduler or your existing orchestration system. The following crontab example runs every Monday at 07:00 in the host time zone. Replace the sample paths.

```cron
0 7 * * 1 /usr/bin/flock -n /srv/retail/run.lock /srv/retail/.venv/bin/python /srv/retail/retail.py >> /srv/retail/run.log 2>&1
```

The current command regenerates the same seeded demo. Production would require a live intake adapter, batch identifiers, workload monitoring and separate staging and serving locations. The ETL replaces the database atomically once validated. Output files are replaced individually after analysis succeeds. For concurrent runs or live site refreshes, serialize writers and publish a complete version as a unit. The current dashboard does not require a database connection at runtime.
