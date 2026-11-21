import { execSync } from 'node:child_process';
import path from 'node:path';

const repoRoot = path.resolve(__dirname, '..', '..', '..');
const home = process.env.HOME ?? '';
// `uv` and `pnpm` live outside the default PATH; the E2E run must not
// depend on the caller's shell exporting them (missing `uv` made the
// seed fail inside globalSetup).
const env = {
  ...process.env,
  PATH: `${home}/.local/bin:${home}/.local/share/pnpm/bin:${process.env.PATH ?? ''}`,
};

/** Seed the dev DB, then render fresh E2E fixture PDFs from live seed data. */
export default async function globalSetup() {
  // In CI the Postgres service container is already up and DATABASE_URL
  // points at it — starting the local cluster would fail (no .pgdata
  // on the runner) and must be skipped. Locally these steps are
  // required: the VM can restart (wiping /var/lib/postgresql); the
  // project cluster lives in .pgdata/ and this ensure step rebuilds
  // missing DBs.
  if (process.env.CI_E2E !== '1') {
    execSync('bash scripts/db-start.sh', { cwd: repoRoot, stdio: 'inherit', env });
    // Before seeding anything: prove port 5432 is THIS project's cluster
    // and the app role can connect to the dev DB. After a VM replacement
    // the system cluster can own the port instead, and without this the
    // seed fails with a misleading auth error. Fails loudly with the cause.
    // (Local only: the CI service DB has no ap_invoice_dev database or
    // app role — the e2e-smoke job migrates ap_invoice_test directly —
    // so this check must not run there.)
    execSync('python3 scripts/check_test_env.py --db ap_invoice_dev', {
      cwd: repoRoot,
      stdio: 'inherit',
      env,
    });
  }
  execSync('make seed', { cwd: repoRoot, stdio: 'inherit', env });
  execSync(
    'PYTHONPATH=src uv run python ../../apps/web/e2e/fixtures/make-fixtures.py',
    { cwd: path.join(repoRoot, 'apps', 'api'), stdio: 'inherit', env },
  );
}
