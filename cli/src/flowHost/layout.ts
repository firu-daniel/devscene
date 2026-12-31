/**
 * The shipped Python layout: the uv workspace this package carries under `dist/python/` — its root
 * files and its member packages — and where it lands in an adopting repository, under
 * `<scriptsDir>/python/`.
 *
 * **The rule this module exists to enforce: this is the one owner of every name the shipped Python
 * layout is reached by.** No other module spells the layout's directory, its package names, the
 * workspace root's file names, its environment directory or the shipped-file set; each reads the
 * export here, so the staging step, the writer that copies the tree into an adopting repository and
 * the step that syncs its environment cannot disagree about a path.
 *
 * MIRRORS. The shell mirror in `cli/templates/scripts/lib/harness-run-lib.sh` → `THE FLOW HOST'S
 * ENVIRONMENT` is `HR_FLOW_HOST_DIRNAME` ({@link FLOW_HOST_DIRNAME}), `HR_FLOW_HOST_PACKAGES`
 * ({@link FLOW_HOST_PACKAGES}, space-separated in order), `HR_FLOW_HOST_WORKSPACE_FILES`
 * ({@link FLOW_HOST_WORKSPACE_FILES}, space-separated in order), `HR_FLOW_HOST_ENV_DIRNAME`
 * ({@link FLOW_HOST_ENV_DIRNAME}) and `HR_FLOW_HOST_SOURCE_DIRNAME` ({@link FLOW_HOST_SOURCE_DIRNAME}),
 * because a shipped script cannot import this module; they are read by `hr_flow_host_provision` and
 * `flow-walker.sh`. A package or root file added here is an edit there, and
 * `cli/test/flow-host-provision.test.mjs` holds the two equal.
 */

import { join, posix } from 'node:path';

import type { HarnessConfig } from '../config/model.js';
import { packageRoot } from '../core/paths.js';
import { outerLoopScriptsDir } from '../generators/outerLoopScripts.js';

/** The directory, under `scriptsDir` in an adopting repository and under `dist/` here, holding the workspace. */
export const FLOW_HOST_DIRNAME = 'python';

/**
 * Every member of the shipped workspace, in order; the root `pyproject.toml`'s
 * `[tool.uv.workspace] members` lists the same names in the same order.
 */
export const FLOW_HOST_PACKAGES: readonly string[] = ['graphscene', 'devscene-flow-host', 'devscene-run-report'];

/**
 * The workspace root's files: staged from the workspace root's same-named files and shipped at the
 * root of `<scriptsDir>/python/`, beside the members.
 */
export const FLOW_HOST_WORKSPACE_FILES: readonly string[] = ['pyproject.toml', 'uv.lock'];

/** The environment directory, inside {@link FLOW_HOST_DIRNAME} beside the packages, not inside either. */
export const FLOW_HOST_ENV_DIRNAME = '.venv';

/** The directory, inside each shipped package, holding its importable sources. */
export const FLOW_HOST_SOURCE_DIRNAME = 'src';

/** The staged tree inside this package: `<packageRoot>/dist/python`. */
export function stagedPythonDir(): string {
  return join(packageRoot(), 'dist', FLOW_HOST_DIRNAME);
}

/** The repo-relative directory the workspace lands in: `<scriptsDir>/python`. */
export function flowHostDir(config: HarnessConfig): string {
  return posix.join(outerLoopScriptsDir(config), FLOW_HOST_DIRNAME);
}

/** The repo-relative environment directory: `<scriptsDir>/python/.venv`. */
export function flowHostEnvDir(config: HarnessConfig): string {
  return posix.join(flowHostDir(config), FLOW_HOST_ENV_DIRNAME);
}

/**
 * Whether a member file, given by its forward-slashed path relative to its package's root, is
 * shipped: `pyproject.toml`, and every file under {@link FLOW_HOST_SOURCE_DIRNAME} except a
 * `__pycache__` directory's contents and a `*.pyc`. A member keeps no lock of its own.
 */
export function isShippedPythonFile(relativePath: string): boolean {
  if (relativePath === 'pyproject.toml') return true;
  const segments = relativePath.split('/');
  if (segments[0] !== FLOW_HOST_SOURCE_DIRNAME || segments.length < 2) return false;
  if (segments.includes('__pycache__')) return false;
  return !relativePath.endsWith('.pyc');
}
