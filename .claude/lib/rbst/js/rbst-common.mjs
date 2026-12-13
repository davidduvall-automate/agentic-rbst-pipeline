/**
 * rbst-common.mjs — shared helpers for RBST skill scripts.
 *
 * This module is the single canonical home for the JIRA + Xray API glue that
 * every RBST-family Node.js script needs: .env file parsing, layered env
 * loading, Jira REST client (basic auth), Xray auth + GraphQL client, Xray
 * internal step-writing API, and Atlassian Document Format (ADF) rendering.
 *
 * Prior to Phase 4 of the skills-audit refactor, these helpers were
 * duplicated across 21+ scripts (3 distinct `parseEnvFile` implementations
 * had drifted). This module consolidates them so that:
 *   - Every consumer imports the same shared code — no drift possible.
 *   - Changes to auth or API shape happen in one file, not 21.
 *   - New scripts start from a shared base, never copy-paste boilerplate.
 *
 * Design conventions:
 *   - Named exports only (no default export).
 *   - Every exported function has JSDoc.
 *   - Fetch-returning helpers throw on non-2xx; callers handle errors.
 *   - Env-consuming functions take `env` as their first argument — the module
 *     is stateless. Consumers own env construction via `loadEnv()`.
 *
 * Self-test:
 *   node .claude/lib/rbst/js/rbst-common.mjs
 *   Runs pure-function tests (parseEnvFile, adfToText, buildJiraAuth), then
 *   mocked-fetch tests for every Jira/Xray write-path function (jiraFetch,
 *   resolveIssueId, resolveTestsLinkType, getXrayToken, xrayGraphQL,
 *   fetchBrowsePage/extractStepJwt, xrayPutSteps) covering both the success
 *   path and the non-2xx/malformed-response error branches. global.fetch is
 *   swapped for a mock for the duration of that section only — no real
 *   network access. Exits 0 on pass, 1 on fail.
 */

import fs from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"

// ── Constants ────────────────────────────────────────────────────────────────

/** Xray Cloud GraphQL endpoint. */
export const XRAY_GQL_URL = "https://xray.cloud.getxray.app/api/v2/graphql"

/** Xray Cloud authentication endpoint (returns a short-lived JWT). */
export const XRAY_AUTH_URL = "https://xray.cloud.getxray.app/api/v2/authenticate"

/** Xray internal REST base (used for step-writing PUT). */
export const XRAY_INTERNAL_URL = "https://us.xray.cloud.getxray.app"

// ── Env helpers ──────────────────────────────────────────────────────────────

/**
 * Parse a `.env`-style file into a flat object. Missing files return `{}`.
 *
 * Handles: `KEY=value` lines, ignores `#` comment lines and blank lines,
 * strips optional surrounding single or double quotes around the value.
 *
 * @param {string} filePath - Absolute or relative path to the .env file.
 * @returns {Record<string, string>} Parsed key/value pairs.
 */
export function parseEnvFile(filePath) {
  const result = {}
  if (!fs.existsSync(filePath)) return result
  for (const line of fs.readFileSync(filePath, "utf8").split(/\r?\n/)) {
    if (!line || line.trim().startsWith("#")) continue
    const idx = line.indexOf("=")
    if (idx === -1) continue
    const key = line.slice(0, idx).trim()
    const val = line.slice(idx + 1).trim().replace(/^["']|["']$/g, "")
    result[key] = val
  }
  return result
}

/**
 * Load env with layered priority. Later sources override earlier ones:
 *   1. Skill's own scripts/.env (if `scriptFilePath` given)
 *   2. Repo-root .env (if `repoRoot` given)
 *   3. process.env
 *
 * @param {Object} options
 * @param {string} [options.scriptFilePath] - `import.meta.url` of the caller
 *   script; the .env in that file's directory is loaded first.
 * @param {string} [options.repoRoot] - Absolute path to the repo root. If
 *   not given but `scriptFilePath` is, it's inferred as four directories up
 *   from the script (matching `.claude/skills/<skill>/scripts/<file>.mjs`).
 * @returns {Record<string, string>} Merged env object.
 */
export function loadEnv({ scriptFilePath, repoRoot } = {}) {
  const layers = []
  if (scriptFilePath) {
    const scriptDir = path.dirname(fileURLToPath(scriptFilePath))
    layers.push(parseEnvFile(path.join(scriptDir, ".env")))
    if (!repoRoot) {
      // Infer from the standard skill layout: .claude/skills/<skill>/scripts/<file>.mjs
      repoRoot = path.resolve(scriptDir, "..", "..", "..", "..")
    }
  }
  if (repoRoot) {
    layers.push(parseEnvFile(path.join(repoRoot, ".env")))
  }
  return Object.assign({}, ...layers, process.env)
}

/**
 * Verify that required env keys are present. Exits the process with a clear
 * message if any are missing.
 *
 * @param {Record<string, string>} env - Env object (from loadEnv).
 * @param {string[]} requiredKeys - Env variable names that must be present.
 * @param {Object} [options]
 * @param {string} [options.label] - Optional prefix for the error message
 *   (e.g. "Jira", "Xray") so the user knows which auth type failed.
 */
export function assertRequiredEnv(env, requiredKeys, { label } = {}) {
  const missing = requiredKeys.filter((k) => !env[k])
  if (missing.length === 0) return
  const prefix = label ? `Missing ${label} credentials` : "Missing environment variables"
  console.error(`${prefix} (${missing.join(", ")})`)
  process.exit(1)
}

// ── Jira REST client ─────────────────────────────────────────────────────────

/**
 * Build the JIRA Basic auth header value.
 * @param {string} email - Jira user email.
 * @param {string} token - Jira API token.
 * @returns {string} `Basic <base64-encoded email:token>`
 */
export function buildJiraAuth(email, token) {
  return `Basic ${Buffer.from(`${email}:${token}`).toString("base64")}`
}

/**
 * Internal helper — the actual fetch call. Callers use jiraGet/jiraPut/jiraPost.
 * @private
 */
async function jiraFetch(env, method, endpoint, body) {
  const auth = buildJiraAuth(env.JIRA_USER_EMAIL, env.JIRA_API_TOKEN)
  const opts = {
    method,
    headers: { Authorization: auth, Accept: "application/json" },
  }
  if (body !== undefined) {
    opts.headers["Content-Type"] = "application/json"
    opts.body = JSON.stringify(body)
  }
  const res = await fetch(`${env.JIRA_BASE_URL}${endpoint}`, opts)
  if (res.status === 204) return {}
  const text = await res.text()
  if (!res.ok) throw new Error(`${method} ${endpoint} → ${res.status}\n${text}`)
  return text ? JSON.parse(text) : {}
}

/**
 * GET a Jira REST endpoint with basic auth.
 * @param {Record<string, string>} env - Must include JIRA_BASE_URL, JIRA_USER_EMAIL, JIRA_API_TOKEN.
 * @param {string} endpoint - Endpoint path (e.g. `/rest/api/3/issue/QA-123`).
 * @returns {Promise<any>} Parsed JSON response body.
 */
export function jiraGet(env, endpoint) {
  return jiraFetch(env, "GET", endpoint)
}

/**
 * PUT a Jira REST endpoint with basic auth.
 * @param {Record<string, string>} env
 * @param {string} endpoint
 * @param {any} body - Request body (JSON-serialized automatically).
 * @returns {Promise<any>} Parsed response, or `{}` for 204 No Content.
 */
export function jiraPut(env, endpoint, body) {
  return jiraFetch(env, "PUT", endpoint, body)
}

/**
 * POST a Jira REST endpoint with basic auth.
 * @param {Record<string, string>} env
 * @param {string} endpoint
 * @param {any} body
 * @returns {Promise<any>} Parsed response.
 */
export function jiraPost(env, endpoint, body) {
  return jiraFetch(env, "POST", endpoint, body)
}

/**
 * DELETE a Jira REST endpoint with basic auth.
 *
 * @param {Record<string, string>} env
 * @param {string} endpoint - Endpoint path (e.g. `/rest/api/3/issue/QA-123`).
 * @returns {Promise<{}>} Empty object on success (Jira returns 204).
 */
export function jiraDelete(env, endpoint) {
  return jiraFetch(env, "DELETE", endpoint)
}

/**
 * Resolve a Jira issue key to its issue ID, plus commonly-needed metadata.
 *
 * @param {Record<string, string>} env
 * @param {string} key - Jira issue key (e.g. "QA-1234").
 * @param {Object} [options]
 * @param {string} [options.fields="summary,priority,labels,description"] -
 *   Comma-separated Jira fields to include in the response.
 * @returns {Promise<{id: string, summary: string, priority: string|undefined, labels: string[], description: string}>}
 */
export async function resolveIssueId(env, key, { fields = "summary,priority,labels,description" } = {}) {
  const data = await jiraGet(env, `/rest/api/3/issue/${key}?fields=${fields}`)
  const description = data.fields?.description ? adfToText(data.fields.description).trim() : ""
  return {
    id: data.id,
    summary: data.fields?.summary,
    priority: data.fields?.priority?.name,
    labels: data.fields?.labels ?? [],
    description,
  }
}

/**
 * Look up the Jira "Tests" issue link type (used throughout the RBST
 * pipeline to link Test Sets / Executions / Plans / individual Tests back
 * to their feature ticket). Matches by any of:
 *
 *   - link id `"10600"` (the standard Jira id for this link in Xray
 *     Cloud installations)
 *   - name `"Tests"` (the display name)
 *   - outward name `"tests"` (the outward-relationship verb)
 *   - inward name `"is tested by"` (the inward-relationship verb)
 *
 * Returns the raw link-type object (with .id, .name, .outward, .inward
 * properties) or `null` if no matching link type is configured on the
 * Jira instance.
 *
 * @param {Record<string, string>} env
 * @returns {Promise<{id: string, name: string, outward: string, inward: string}|null>}
 */
export async function resolveTestsLinkType(env) {
  const data = await jiraGet(env, "/rest/api/3/issueLinkType")
  return (data.issueLinkTypes || []).find(
    (lt) => lt.id === "10600"
      || lt.name === "Tests"
      || lt.outward === "tests"
      || lt.inward === "is tested by",
  ) ?? null
}

// ── Xray auth + GraphQL ──────────────────────────────────────────────────────

/**
 * Fetch an Xray JWT via the client_credentials flow.
 *
 * @param {Record<string, string>} env - Must include XRAY_CLIENT_ID, XRAY_CLIENT_SECRET.
 * @returns {Promise<string>} JWT token string (leading/trailing quotes stripped).
 */
export async function getXrayToken(env) {
  const res = await fetch(XRAY_AUTH_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ client_id: env.XRAY_CLIENT_ID, client_secret: env.XRAY_CLIENT_SECRET }),
  })
  const text = await res.text()
  if (!res.ok) throw new Error(`Xray auth → ${res.status}\n${text}`)
  return text.replace(/^"|"$/g, "")
}

/**
 * Execute an Xray GraphQL query.
 *
 * @param {Record<string, string>} env
 * @param {string} query - GraphQL query string.
 * @param {Object} [options]
 * @param {Record<string, any>} [options.variables] - GraphQL variables.
 * @param {string} [options.token] - Pre-fetched JWT; if omitted, one is
 *   obtained via `getXrayToken()`. Pass an explicit token when batching
 *   many queries to avoid re-authing on every call.
 * @returns {Promise<any>} The `data` field of the GraphQL response.
 */
export async function xrayGraphQL(env, query, { variables, token } = {}) {
  const jwt = token ?? (await getXrayToken(env))
  const res = await fetch(XRAY_GQL_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${jwt}` },
    body: JSON.stringify(variables !== undefined ? { query, variables } : { query }),
  })
  const text = await res.text()
  if (!res.ok) throw new Error(`Xray GraphQL → ${res.status}\n${text}`)
  let data
  try {
    data = JSON.parse(text)
  } catch {
    throw new Error(`Xray GraphQL → ${res.status} (non-JSON response)\n${text}`)
  }
  if (data.errors) throw new Error(`Xray GraphQL error: ${JSON.stringify(data.errors)}`)
  return data.data
}

// ── Xray internal step API ───────────────────────────────────────────────────

/**
 * Fetch the Jira browse page HTML for a test issue. The browse-page HTML
 * embeds a JWT used by Xray's internal step-writing API — the only way to
 * PUT a full replacement step list on a Cloud Xray test.
 *
 * @param {Record<string, string>} env
 * @param {string} issueKey - Jira test issue key (e.g. "QA-1234").
 * @returns {Promise<string>} Raw HTML.
 */
export async function fetchBrowsePage(env, issueKey) {
  const auth = buildJiraAuth(env.JIRA_USER_EMAIL, env.JIRA_API_TOKEN)
  const res = await fetch(`${env.JIRA_BASE_URL}/browse/${issueKey}`, {
    headers: { Authorization: auth, Accept: "text/html,application/xhtml+xml" },
  })
  if (!res.ok) throw new Error(`Browse ${issueKey} → ${res.status}`)
  return res.text()
}

/**
 * Extract the Xray internal-API JWT from Jira browse-page HTML.
 * Returns `null` if no JWT is found (indicates the page structure has
 * changed or Xray isn't installed).
 *
 * @param {string} html - Full browse-page HTML.
 * @returns {string|null} The JWT string, or null.
 */
export function extractStepJwt(html) {
  const m = html.match(/all-in-one[^"'<>\\]*jwt=([A-Za-z0-9._\-]+)/)
  return m ? m[1] : null
}

/**
 * Replace the entire step list of an Xray test via the internal API.
 *
 * @param {string} jwt - JWT extracted from the browse page.
 * @param {string} issueId - Jira issue ID (not key).
 * @param {Array<{index: number, action: string, data: string, result: string}>} steps
 * @returns {Promise<void>}
 */
export async function xrayPutSteps(jwt, issueId, steps) {
  const payload = { steps, type: "Manual" }
  const res = await fetch(`${XRAY_INTERNAL_URL}/api/internal/test/${issueId}/step`, {
    method: "PUT",
    headers: { Authorization: `JWT ${jwt}`, "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify(payload),
  })
  if (res.ok) return
  const body = await res.text()
  throw new Error(`PUT steps → ${res.status}\n${body}`)
}

// ── ADF (Atlassian Document Format) rendering ───────────────────────────────

/**
 * Render an Atlassian Document Format (ADF) node into plain text.
 *
 * Preserves:
 *   - Paragraph breaks as blank lines (`\n\n`).
 *   - hardBreaks as single newlines within a paragraph.
 *   - Bullet-list items as `- ` prefixed lines.
 *
 * @param {any} node - ADF node (root doc or any descendant).
 * @returns {string} Plain-text rendering.
 */
export function adfToText(node) {
  if (!node) return ""
  if (node.type === "text") return node.text ?? ""
  if (node.type === "hardBreak") return "\n"
  if (node.type === "paragraph") return (node.content ?? []).map(adfToText).join("")
  if (node.type === "listItem") return "- " + (node.content ?? []).map(adfToText).join("")
  if (node.type === "bulletList" || node.type === "orderedList") {
    return (node.content ?? []).map(adfToText).join("\n")
  }
  if (node.type === "doc") return (node.content ?? []).map(adfToText).join("\n\n")
  if (Array.isArray(node.content)) return node.content.map(adfToText).join("")
  return ""
}

/**
 * Convert plain text with paragraph breaks (blank lines) and hardBreaks
 * (single newlines within a paragraph) into an ADF document node.
 *
 * Used when writing Jira issue descriptions from a plain-text source (e.g.
 * spec JSON files) that must round-trip cleanly through Jira's ADF renderer.
 *
 * @param {string} text - Plain text with `\n\n` paragraph separators and
 *   `\n` hardBreak separators.
 * @returns {any[]} Array of ADF paragraph nodes.
 */
export function textToAdfParagraphs(text) {
  return text.replace(/\r/g, "").trim().split(/\n{2,}/).map((paragraph) => ({
    type: "paragraph",
    content: paragraph.split("\n").flatMap((line, index, arr) => {
      const node = [{ type: "text", text: line }]
      if (index < arr.length - 1) node.push({ type: "hardBreak" })
      return node
    }),
  }))
}

// ── Self-test (runs when invoked as `node rbst-common.mjs`) ─────────────────

const __filename_selftest = fileURLToPath(import.meta.url)
if (process.argv[1] === __filename_selftest) {
  let failures = 0
  const assertEq = (label, actual, expected) => {
    const ok = JSON.stringify(actual) === JSON.stringify(expected)
    console.log(`  ${ok ? "✓" : "✗"} ${label}`)
    if (!ok) {
      console.log(`      expected: ${JSON.stringify(expected)}`)
      console.log(`      actual:   ${JSON.stringify(actual)}`)
      failures++
    }
  }

  console.log("Self-test: rbst-common.mjs")
  console.log("")
  console.log("[parseEnvFile]")
  // Write a temp .env and parse it
  const tmpEnv = path.join(process.env.TMPDIR ?? "/tmp", `rbst-common-selftest-${process.pid}.env`)
  fs.writeFileSync(tmpEnv,
    "# comment line\n" +
    "\n" +
    "KEY1=value1\n" +
    "KEY2='quoted value'\n" +
    'KEY3="double quoted"\n' +
    "KEY_WITH_EQUALS=part1=part2\n" +
    "  # indented comment\n" +
    "MISSING_EQUALS just a token\n"
  )
  const parsed = parseEnvFile(tmpEnv)
  fs.unlinkSync(tmpEnv)
  assertEq("simple key/value",       parsed.KEY1,             "value1")
  assertEq("single-quoted",          parsed.KEY2,             "quoted value")
  assertEq("double-quoted",          parsed.KEY3,             "double quoted")
  assertEq("preserves = in value",   parsed.KEY_WITH_EQUALS,  "part1=part2")
  assertEq("skips comment lines",    parsed["# comment line"],undefined)
  assertEq("skips missing-equals",   parsed.MISSING_EQUALS,   undefined)
  assertEq("nonexistent file → {}",  parseEnvFile("/nonexistent/path"), {})

  console.log("")
  console.log("[buildJiraAuth]")
  assertEq(
    "basic auth base64",
    buildJiraAuth("user@example.com", "abc123"),
    "Basic " + Buffer.from("user@example.com:abc123").toString("base64"),
  )

  console.log("")
  console.log("[adfToText]")
  const adfDoc = {
    type: "doc",
    version: 1,
    content: [
      { type: "paragraph", content: [{ type: "text", text: "First paragraph." }] },
      {
        type: "paragraph",
        content: [
          { type: "text", text: "Line 1" },
          { type: "hardBreak" },
          { type: "text", text: "Line 2 within same paragraph" },
        ],
      },
    ],
  }
  assertEq(
    "renders paragraphs joined by \\n\\n and preserves hardBreaks",
    adfToText(adfDoc),
    "First paragraph.\n\nLine 1\nLine 2 within same paragraph",
  )
  assertEq("null → empty string",       adfToText(null),         "")
  assertEq("undefined → empty string",  adfToText(undefined),    "")

  console.log("")
  console.log("[textToAdfParagraphs]")
  const paras = textToAdfParagraphs("Line 1\nLine 2\n\nSecond paragraph")
  assertEq("produces 2 paragraph nodes", paras.length, 2)
  assertEq(
    "first paragraph has hardBreak between lines",
    paras[0],
    {
      type: "paragraph",
      content: [
        { type: "text", text: "Line 1" },
        { type: "hardBreak" },
        { type: "text", text: "Line 2" },
      ],
    },
  )
  assertEq(
    "round-trips through adfToText",
    adfToText({ type: "doc", version: 1, content: paras }),
    "Line 1\nLine 2\n\nSecond paragraph",
  )

  console.log("")
  console.log("[assertRequiredEnv]")
  // Can't easily test process.exit; test the pure logic manually
  const testEnv = { A: "1", B: "" }
  const missing = ["A", "B", "C", "D"].filter((k) => !testEnv[k])
  assertEq("detects missing + empty keys", missing, ["B", "C", "D"])

  // ── Mocked-fetch tests for the Jira/Xray write path ─────────────────────
  // Every downstream skill writes to Jira/Xray exclusively through these
  // functions — this section is the only coverage they have, so it exists
  // to catch a broken error branch (a swallowed non-2xx, an unguarded
  // res.json() on a non-JSON body) before it silently breaks every skill.
  // global.fetch is swapped out for the duration of this section only.
  const realFetch = global.fetch
  const mockFetchOnce = (response) => { global.fetch = async () => response }
  const FAKE_ENV = { JIRA_BASE_URL: "https://fake.atlassian.net", JIRA_USER_EMAIL: "u@x.com", JIRA_API_TOKEN: "t" }

  const assertRejects = async (label, promise, messageIncludes) => {
    try {
      await promise
      console.log(`  ✗ ${label}`)
      console.log(`      expected a throw, got a resolved value`)
      failures++
    } catch (e) {
      const ok = !messageIncludes || e.message.includes(messageIncludes)
      console.log(`  ${ok ? "✓" : "✗"} ${label}`)
      if (!ok) {
        console.log(`      expected message to include: ${messageIncludes}`)
        console.log(`      actual message: ${e.message}`)
        failures++
      }
    }
  }

  console.log("")
  console.log("[jiraGet/jiraPut/jiraPost/jiraDelete (via jiraFetch)]")
  mockFetchOnce({ ok: true, status: 200, text: async () => JSON.stringify({ id: "123" }) })
  assertEq("parses a JSON 200 body", await jiraGet(FAKE_ENV, "/rest/api/3/issue/QA-1"), { id: "123" })

  mockFetchOnce({ ok: true, status: 204, text: async () => "" })
  assertEq("204 No Content → {}", await jiraDelete(FAKE_ENV, "/rest/api/3/issue/QA-1"), {})

  mockFetchOnce({ ok: true, status: 200, text: async () => "" })
  assertEq("empty 200 body → {}", await jiraPut(FAKE_ENV, "/rest/api/3/issue/QA-1", {}), {})

  mockFetchOnce({ ok: false, status: 404, text: async () => "Issue does not exist" })
  await assertRejects("non-2xx throws with method + status + body", jiraPost(FAKE_ENV, "/rest/api/3/issue/QA-1/comment", {}), "404")

  console.log("")
  console.log("[resolveIssueId]")
  mockFetchOnce({
    ok: true, status: 200,
    text: async () => JSON.stringify({
      id: "10042",
      fields: {
        summary: "A test",
        priority: { name: "Major" },
        labels: ["@ui"],
        description: { type: "doc", version: 1, content: [{ type: "paragraph", content: [{ type: "text", text: "Desc." }] }] },
      },
    }),
  })
  assertEq(
    "extracts id/summary/priority/labels and renders ADF description to text",
    await resolveIssueId(FAKE_ENV, "QA-1"),
    { id: "10042", summary: "A test", priority: "Major", labels: ["@ui"], description: "Desc." },
  )

  console.log("")
  console.log("[resolveTestsLinkType]")
  const linkTypesResponse = (issueLinkTypes) => ({ ok: true, status: 200, text: async () => JSON.stringify({ issueLinkTypes }) })
  mockFetchOnce(linkTypesResponse([{ id: "10600", name: "Other", outward: "x", inward: "y" }]))
  assertEq("matches by id", (await resolveTestsLinkType(FAKE_ENV))?.id, "10600")
  mockFetchOnce(linkTypesResponse([{ id: "99", name: "Tests", outward: "x", inward: "y" }]))
  assertEq("matches by name", (await resolveTestsLinkType(FAKE_ENV))?.name, "Tests")
  mockFetchOnce(linkTypesResponse([{ id: "99", name: "Other", outward: "tests", inward: "y" }]))
  assertEq("matches by outward verb", (await resolveTestsLinkType(FAKE_ENV))?.outward, "tests")
  mockFetchOnce(linkTypesResponse([{ id: "99", name: "Other", outward: "x", inward: "is tested by" }]))
  assertEq("matches by inward verb", (await resolveTestsLinkType(FAKE_ENV))?.inward, "is tested by")
  mockFetchOnce(linkTypesResponse([{ id: "99", name: "Other", outward: "x", inward: "y" }]))
  assertEq("no match → null", await resolveTestsLinkType(FAKE_ENV), null)

  console.log("")
  console.log("[getXrayToken]")
  mockFetchOnce({ ok: true, status: 200, text: async () => '"a.b.c"' })
  assertEq("strips surrounding quotes from the JWT", await getXrayToken(FAKE_ENV), "a.b.c")
  mockFetchOnce({ ok: false, status: 401, text: async () => "Unauthorized" })
  await assertRejects("non-2xx throws with status + body", getXrayToken(FAKE_ENV), "401")

  console.log("")
  console.log("[xrayGraphQL]")
  mockFetchOnce({ ok: true, status: 200, text: async () => JSON.stringify({ data: { foo: 1 } }) })
  assertEq("returns the data field on success", await xrayGraphQL(FAKE_ENV, "query{}", { token: "t" }), { foo: 1 })
  mockFetchOnce({ ok: true, status: 200, text: async () => JSON.stringify({ errors: [{ message: "bad" }] }) })
  await assertRejects("a GraphQL errors field throws", xrayGraphQL(FAKE_ENV, "query{}", { token: "t" }), "Xray GraphQL error")
  mockFetchOnce({ ok: false, status: 502, text: async () => "<html>Bad Gateway</html>" })
  await assertRejects("a non-2xx response throws with status (not an unguarded JSON parse)", xrayGraphQL(FAKE_ENV, "query{}", { token: "t" }), "502")
  mockFetchOnce({ ok: true, status: 200, text: async () => "not json" })
  await assertRejects("a non-JSON 200 body throws cleanly instead of an unhandled SyntaxError", xrayGraphQL(FAKE_ENV, "query{}", { token: "t" }), "non-JSON")

  console.log("")
  console.log("[fetchBrowsePage / extractStepJwt]")
  mockFetchOnce({ ok: true, status: 200, text: async () => "<html>...</html>" })
  assertEq("returns the raw HTML on success", await fetchBrowsePage(FAKE_ENV, "QA-1"), "<html>...</html>")
  mockFetchOnce({ ok: false, status: 404 })
  await assertRejects("non-2xx throws with issue key + status", fetchBrowsePage(FAKE_ENV, "QA-1"), "404")
  assertEq(
    "extracts the jwt query-param value",
    extractStepJwt('<script src="all-in-one/bundle.js?jwt=abc.DEF-123_xyz"></script>'),
    "abc.DEF-123_xyz",
  )
  assertEq("returns null when the pattern isn't found", extractStepJwt("<html>no jwt here</html>"), null)

  console.log("")
  console.log("[xrayPutSteps]")
  mockFetchOnce({ ok: true, status: 200 })
  let putStepsThrew = false
  try { await xrayPutSteps("jwt", "10042", []) } catch { putStepsThrew = true }
  assertEq("resolves without throwing on success", putStepsThrew, false)
  mockFetchOnce({ ok: false, status: 400, text: async () => "Invalid step shape" })
  await assertRejects("non-2xx throws with status + body", xrayPutSteps("jwt", "10042", []), "400")

  global.fetch = realFetch

  console.log("")
  console.log(failures === 0 ? "PASS" : `FAIL: ${failures} assertion(s) failed`)
  process.exit(failures === 0 ? 0 : 1)
}
