<!-- Save as .github/pull_request_template.md -->
## [M<n>] <feature>

### What & why
<!-- which milestone/feature from docs/build-prompt.md, and what this PR does -->

### What changed
<!-- key files / decisions; call out anything that needed a judgment call -->

### How tested
<!-- commands run, fixtures used; UI screenshots for visual changes (EN and TH) -->

### Definition of done
- [ ] Meets the milestone's acceptance criteria
- [ ] All CI gates green (none disabled)
- [ ] Tests added; coverage floor held
- [ ] EN **and** TH render; no missing translation keys (or cleanly fall back + show in report)
- [ ] Mobile layout verified at narrow widths, both locales (if UI)
- [ ] No design "Do Not" violations
- [ ] No out-of-scope features added
- [ ] Secrets clean; `.env.example` updated; AGENTS.md commands section current if toolchain changed

### Live-data note
<!-- ingestion PRs: state what was tested against fixtures vs what still needs live-feed verification via Actions -->
