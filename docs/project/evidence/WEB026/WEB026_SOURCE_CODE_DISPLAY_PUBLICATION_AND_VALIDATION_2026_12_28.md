# WEB026 — Line numbers, no ligatures and wider source pages: publication and validation

Historical, non-normative implementation evidence for [WEB026 #1868](https://github.com/protoslang/protos/issues/1868).

## Result

Source file pages on the website show line numbers and use the width of the window. No code on the site uses ligatures, so `===`, `==` and `=>` appear as separate characters.

## Publication

- Implementation: [`6965eb1`](https://github.com/protoslang/protos-website/commit/6965eb142b51e46f5a8270f0ab6a6064b40b7382) on `main` of `protoslang/protos-website`.
- [Workflow run 52204153827](https://github.com/protoslang/protos-website/actions/runs/52204153827) built the image below from that commit and the official Protos 0.5.22 release, and verified it.

```text
ghcr.io/protoslang/protos-website@sha256:bb10629bc445f1fe08a2f58b28a755625080f7699a8a80410520cc44bccf1c16
```

This record does not cover its deployment.

## Design

- **Line numbers** are one separate column next to the code block, whose HTML does not change. Code lines never wrap, so both columns stay aligned. This also works for files shown without color, and for comments or strings over several lines.
- **Copying and screen readers:** the column cannot be selected (`user-select: none`) and has `aria-hidden="true"`.
- **Counting:** a final line feed does not open a new line, and CRLF ends one line.
- **Ligatures** are off in code blocks, inline code and the playground editor.
- **Width:** source file pages no longer reserve the column of the table of contents. They grow with the window up to 110rem (1760 px with the default font size); longer lines scroll inside the box. Other pages keep their width.

Examples inside guides have no numbers, and there are no links to individual lines, as the Issue sets out.

## Validation on Protos 0.5.22

| Check | Result |
|---|---|
| `make check` | Passed |
| Tests | 143 functional, 33 repository and 5 transport tests passed |
| Local browser | The maintainer checked `protos/lib/source/internal/Scanner.protos` and reported no problems |

Three new tests cover the numbering, files without color, and the layout of source files compared with prose.

## Limits of this evidence

- The appearance, the copied text and the phone width have no automated test.
- The effect on the time to render a page was not measured.

No normative text, public API, guide, tutorial or example changed. The website README mentions the line numbers.
