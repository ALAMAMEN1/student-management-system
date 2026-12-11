## User story

<!-- US0x — As a ..., I want ..., so that ... -->

## What changed

<!-- One paragraph. Mention the endpoint, the screen and the test file. -->

## How it was tested

- [ ] `python3 -m unittest discover -t . -s tests` is green
- [ ] Manual scenario: <!-- steps -->
- [ ] Screenshot attached (UI changes)

## Definition of Done

- [ ] Acceptance criteria met
- [ ] Reviewed by a second Developer
- [ ] ClickUp task linked and moved to **Testing**
- [ ] No secret, no `data/` file, no `__pycache__/` in the diff

## Review checklist

- [ ] The server validates every rule, not only the form
- [ ] Errors use the right status (400 / 404 / 409)
- [ ] The JSON contract is unchanged or documented in the README
- [ ] The code follows the existing structure (one module per story)
