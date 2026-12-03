#!/usr/bin/env python3
"""Embryo Tasks branding (2026-12-01): our logo + name where Plane's showed, Plane's customer logos replaced by our credit.
Usage: brand_tasks.py <repo root>. Idempotent. Keeps Plane's copyright headers and the AGPL source link."""
import glob, json, re, sys
R = sys.argv[1].rstrip("/") + "/"
ICON = open("embryo/embryo-icon64.b64").read().strip()
def put(path, text):
    open(R + path, "w").write(text)
HDR = "/**\n * Copyright (c) 2023-present Plane Software, Inc. and contributors\n * SPDX-License-Identifier: AGPL-3.0-only\n * See the LICENSE file for details.\n * Embryo Tasks (2026-12-01): our icon and name instead of Plane's artwork.\n */\n\nimport * as React from \"react\";\n\n"
ICONC = f'const EMBRYO_ICON = "data:image/png;base64,{ICON}";\n\n'
put("packages/blocks/src/icons/brand/plane-lockup.tsx", HDR + ICONC +
 'export type PlaneLockupProps = React.ComponentPropsWithoutRef<"svg">;\n\n'
 'export function PlaneLockup({ height = "53", className }: PlaneLockupProps) {\n'
 '  const h = Number(height) || 53;\n'
 '  return (\n    <span className={className} style={{ display: "inline-flex", alignItems: "center", gap: h * 0.3, height: h, whiteSpace: "nowrap" }}>\n'
 '      <img src={EMBRYO_ICON} alt="" style={{ height: h, width: h, borderRadius: h * 0.22 }} />\n'
 '      <span style={{ fontWeight: 600, fontSize: h * 0.8, lineHeight: 1 }}>Embryo Tasks</span>\n    </span>\n  );\n}\n')
put("packages/blocks/src/icons/brand/plane-logo.tsx", HDR + ICONC +
 'export type PlaneLogoProps = React.ComponentPropsWithoutRef<"svg">;\n\n'
 'export function PlaneLogo({ height = "52", className }: PlaneLogoProps) {\n'
 '  const h = Number(height) || 52;\n'
 '  return <img src={EMBRYO_ICON} alt="Embryo Tasks" className={className} style={{ height: h, width: "auto", borderRadius: 8 }} />;\n}\n')
# credit instead of Plane's customer logos
p = "apps/web/components/auth-screens/footer.tsx"; s = open(R + p).read()
if "Embryo Tasks, based on Plane" not in s:
    i = s.index("export function AuthFooter")
    s = s[:i] + ('export function AuthFooter() {\n  return (\n    <div className="flex flex-col items-center gap-2">\n'
                 '      <span className="text-body-xs-regular text-tertiary">Embryo Tasks, based on Plane (AGPL-3.0) · source: github.com/embryo-zero</span>\n'
                 '    </div>\n  );\n}\n// Embryo Tasks: Plane\'s customer logos (BRAND_LOGOS) are not shown in our fork.\nvoid BRAND_LOGOS;\n')
    put(p, s)
# titles
def sub_all(path, pairs):
    s = open(R + path).read(); t = s
    for a, b in pairs: t = t.replace(a, b)
    if t != s: put(path, t)
T = "Embryo Tasks | Projects, work items and plans (based on Plane)"
sub_all("packages/constants/src/metadata.ts", [('"Plane | Simple, extensible, open-source project management tool."', f'"{T}"'),
  ('"Plane Publish | Make your Plane boards and roadmaps pubic with just one-click. "', '"Embryo Tasks Publish"'),
  ('"Plane Publish | Make your Plane boards public with one-click"', '"Embryo Tasks Publish"')])
for a in ("web", "admin", "space"):
    sub_all(f"apps/{a}/app/root.tsx", [('"Plane | Simple, extensible, open-source project management tool."', f'"{T}"'),
      ('"Plane Publish | Make your Plane boards public with one-click"', '"Embryo Tasks Publish"'),
      ('content="Plane"', 'content="Embryo Tasks"'), ('"Plane - Modern project management"', '"Embryo Tasks"')])
# hard-coded sign-in words, then English text values
for f in glob.glob(R + "apps/*/components/**/*.tsx", recursive=True) + glob.glob(R + "apps/*/app/**/*.tsx", recursive=True):
    s = open(f).read()
    t = re.sub(r'(?<=["`> ])(Welcome back to|Welcome to|Join|Sign in to|Sign up for|Sign up to|Get started with|teams building with) Plane\b', r'\1 Embryo Tasks', s)
    if t != s: open(f, "w").write(t)
n = 0
for f in glob.glob(R + "packages/i18n/src/locales/en/*.json"):
    d = json.load(open(f))
    def walk(o):
        global n
        if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
        if isinstance(o, list): return [walk(v) for v in o]
        if isinstance(o, str) and re.search(r"\bPlane\b", o) and "plane.so" not in o:
            n += 1; return re.sub(r"\bPlane\b", "Embryo Tasks", o)
        return o
    json.dump(walk(d), open(f, "w"), ensure_ascii=False, indent=2); open(f, "a").write("\n")
# page titles like "Sign up - Plane"
for f in glob.glob(R + "apps/*/app/**/*.tsx", recursive=True):
    s = open(f).read(); t = re.sub(r' - Plane(["`])', r' - Embryo Tasks\1', s).replace('const DEFAULT_TITLE = "Plane";', 'const DEFAULT_TITLE = "Embryo Tasks";')
    if t != s: open(f, "w").write(t)
print("brand ok, english strings changed:", n)
