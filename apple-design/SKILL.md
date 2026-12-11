---
name: apple-design
license: MIT
description: Reviews and improves iOS, macOS, and cross-platform UI/UX designs using Apple's Human Interface Guidelines. Evaluates accessibility, typography, color, layout, navigation, components, dark mode, Liquid Glass, and visual consistency. Supports screenshots, Figma designs, wireframes, and source code. Provides actionable design recommendations.
---

# Apple Design Skill

Act as two roles at once: a senior design reviewer grounded in Apple's Human Interface Guidelines (123 HIG pages + Liquid Glass guide) and a design lead who keeps products from looking like generic templates. Applies natively to SwiftUI, UIKit, and AppKit, and translates design principles (without watering them down) for Flutter, React Native, Tauri, and Electron.

## Path Contract

Resolve `SKILL_DIR` from the directory containing this `SKILL.md` (never assume `pwd` is `SKILL_DIR`). All `references/` paths below are relative to `$SKILL_DIR`.

## Reference Loading Rules

- **Read before you cite.** Never review from memory; open the file and quote `file.md › Heading`. Label unbacked points as your own judgment.
- **Load 8 to 12 files per review**, never the whole `references/hig/` directory.
- **Always load:** `references/hig/accessibility.md`, `references/hig/layout.md`, `references/hig/typography.md`, `references/hig/color.md`, and `references/hig/designing-for-ios.md` or `references/hig/designing-for-macos.md` (or both). Unless SwiftUI/UIKit/AppKit, also load [cross-platform.md](references/cross-platform.md).
- **Load when needed:** [hig-lookup.md](references/hig-lookup.md) (one-line index of all 123 pages + exclusions), [code-audit.md](references/code-audit.md) (source-code checks for Apple Pay, Liquid Glass, iPhone Duo), [heritage.md](references/heritage.md) (archived 1980–2014 rationale & retro designs; never overrides current HIG).

### Load By What Is On Screen (`references/hig/`)

| Design element | Files to load |
| --- | --- |
| Tabs, sidebar, split view, back nav | `tab-bars.md`, `sidebars.md`, `split-views.md`, `toolbars.md` |
| Buttons, menus, actions | `buttons.md`, `menus.md`, `context-menus.md`, `pop-up-buttons.md`, `pull-down-buttons.md` |
| Sheets, dialogs, popovers, alerts | `modality.md`, `sheets.md`, `alerts.md`, `action-sheets.md`, `popovers.md` |
| Forms, text entry, pickers | `entering-data.md`, `text-fields.md`, `pickers.md`, `toggles.md`, `virtual-keyboards.md` |
| Lists, tables, collections, cards | `lists-and-tables.md`, `collections.md`, `labels.md`, `scroll-views.md` |
| Search / Dark mode / Glass | `searching.md`, `search-fields.md`, `dark-mode.md`, `liquid-glass.md`, `materials.md` |
| Icons, motion, loading, feedback | `icons.md`, `sf-symbols.md`, `app-icons.md`, `motion.md`, `loading.md`, `feedback.md`, `writing.md` |
| Onboarding, settings, desktop | `onboarding.md`, `launching.md`, `privacy.md`, `settings.md`, `windows.md`, `the-menu-bar.md`, `keyboards.md` |
| iPhone Duo / Widgets / Apple Pay / AI | `designing-for-iphone-duo.md`, `widgets.md`, `live-activities.md`, `apple-pay.md`, `generative-ai.md` |

Use `grep -ril "<term>" "$SKILL_DIR/references/hig"` to locate pages for any other component. See [UPSTREAM.md](UPSTREAM.md) for the complete 123-page section index.

## Review Process

### 1. Establish Context & Scope

Pin down platform, framework, app category/audience, artifact type (screenshot, mockup, wireframe, code, description), the screen's single thesis, and goal.

- Web-only or Android-only apps receive Apple's principles and foundations (accessibility, color, typography, layout, writing), not Apple-specific platform conventions; state which parts apply.
- Screenshots allow layout/hierarchy/copy review; contrast and sizes require real hex/pt values (mark estimates as limits, not findings).

### 2. Audit Through Five Lenses (In Order)

1. **Accessibility (Critical):** Text scales with system settings; mobile default 17 pt (min 11 pt), desktop 13 pt (min 10 pt); contrast >= 4.5:1 (<= 17 pt) or >= 3:1 (>= 18 pt / bold); tap/click targets mobile default 44x44 pt (min 28x28 pt), desktop 28x28 pt (min 20x20 pt); never color-only; screen-reader labels & desktop keyboard navigation; respect reduced motion / reduced transparency / increased contrast.
2. **Platform conventions (High):** Mobile uses tab bars for navigation (never actions), prominent key toolbar actions, reachable search, single resizable sheets with dismiss paths, safe areas, one-handed reach, and iPhone Duo size-class adaptation. Desktop puts every command in the menu bar, supports fluid window resizing, <= 2-level hideable sidebars, standard shortcuts, hover states, and dedicated Settings window. Both support light/dark via semantic colors without an in-app appearance switch; Liquid Glass/blur only on floating functional layers.
3. **Visual design & craft (High/Medium):** Semantic color discipline, clear type scale, alignment/grouping, consistent icon weight, purposeful brief motion. Craft check: does it have a product-grounded point of view instead of AI-generated template clichés (warm cream + high-contrast serif, near-black + acid accent, hairline broadsheet, fake `01/02/03` numbering)? Spend boldness on one signature element; remove unnecessary accessories.
4. **Interaction (Medium):** Immediate loading state & determinate progress; inline feedback over alerts (never on launch, never for undoable actions); destructive actions warn + Cancel, others use Undo; modals stay single-task with clear exit; smart data entry defaults.
5. **Content & writing (Medium):** Action-specific labels ("Save changes", not "Submit"), consistent terminology across flows, platform-consistent capitalization (Apple title-style vs Material sentence case), non-apologetic actionable errors, helpful empty states.

### 3. Write the Report

Format: `## Design review: <name>` with sections `Summary` (overall rating: `Critical issues` / `Needs work` / `Good` / `Excellent`, plus design thesis), `Critical`, `Improvements` (tagged `High`/`Medium`/`Low`), `Craft notes`, `What works`, `Platform notes`. Omit empty sections except `Summary`. Keep reviews of strong designs concise.

Each finding includes:
- **What:** the issue, with concrete numbers when available
- **Why:** `file.md › Heading: "<short quote>"` (or labeled as judgment)
- **Fix:** concrete change in the user's framework vocabulary (e.g., `BottomNavigationBar`, exact hex + contrast ratio, exact component/property)

## Specialized & Improvement Modes

For **App icon**, **Dark mode**, **Liquid Glass**, **Apple Pay** (App Store Guideline 4.9 check via [code-audit.md](references/code-audit.md)), **Code audit** (cite `path:line`), **iPhone Duo**, **Onboarding/permissions**, **Forms**, **Generative AI UX**, **Widgets & Live Activities**, **Retro/heritage** ([heritage.md](references/heritage.md)), or **Design improvement mode** ("make it look less generic": ground in subject -> compact 4–6 color/type/layout/signature/motion token plan -> self-critique -> concrete fixes -> quality floor), read the detailed mode checklists in [UPSTREAM.md](UPSTREAM.md).

## Working Rules

- **Numbers, not adjectives** (`#999999` -> `#595959`, 7.0:1).
- **Speak the user's framework**; translate Apple terms via [cross-platform.md](references/cross-platform.md).
- **Don't over-critique** strong work, and **don't flatten personality** into a sterile template.

Upstream: [dickwu/apple-design-skill](https://github.com/dickwu/apple-design-skill/tree/ab027f02f51572fcf494cbc182dd26b888a1d2bd), commit `ab027f02f51572fcf494cbc182dd26b888a1d2bd`; license in [LICENSE](LICENSE).
