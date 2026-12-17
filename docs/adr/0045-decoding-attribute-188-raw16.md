# ADR 0045: Decode the three 16-bit counters of attribute 188

- Status: Accepted
- Date: 2026-12-17

## Context

Some drives pack several counters into the raw value of attribute 188 (Command Timeout). The tool already read the `N (a/b/c)` form, where the first number is the total. A raw16 value, which smartctl writes as three space-separated numbers such as `0 0 0`, was compared with the threshold as the packed 48-bit integer. `smartctl -v 188,raw16` prints the three 16-bit words high to low; the low word (the last number) is the total count, the other two count commands over 5 and over 7.5 seconds (Seagate SMART Attribute Specification, attribute 188; [Research 03](../research/03-smart-indicators.md)). A healthy Seagate drive with a single timeout in the low word has a packed value of 4295032833, above the warning threshold of 100.

## Options considered

1. **Keep the packed number as it is until a recording shows the layout.** No recording shows a non-zero raw16 value; the first user with one would get a false warning.
2. **Use the low word of the raw value, `raw & 0xFFFF`.** Correct for the three-word layout, and independent of the string, but it treats a drive whose attribute is a plain 48-bit counter differently only when the string says the format. Using the written string keeps the two paths one question.
3. **Read the total from the string.** `a b c` counts `c`, the low word; the existing `N (a/b/c)` keeps its first number; a string that matches neither form keeps the raw value as before.

## Decision

Option 3. The parser reads the last number of a raw16 string `a b c` as the total count of attribute 188; `N (a/b/c)` keeps the first number, and anything else keeps the raw value. The threshold of 100 and the check `ata.command_timeouts` stay unchanged (ADR 0010).

## Consequences

- A drive with a raw16 value is compared with the threshold by its total timeout count; the packed 48-bit value no longer reaches the check.
- The two other 16-bit words are not checked on their own: the total includes them, and the contract stays one number per check.
- The parser tests cover `1 5 172`, `35 35 35`, `1 1 1`, `0 0 0`, `600 (0/600/0)`, `0 (0/0/0)` and a plain `42`.
- Q-T1 is answered and removed from [OPEN-QUESTIONS.md](../../OPEN-QUESTIONS.md).

## Revisit when

- A recording shows a drive whose attribute 188 has a different layout, or a check should report the timeout classes separately.
