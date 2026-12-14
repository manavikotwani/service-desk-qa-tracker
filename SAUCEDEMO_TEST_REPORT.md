# SauceDemo Bug Hunt — Manual QA Test Report

**System under test:** https://www.saucedemo.com (Swag Labs), Sauce Labs' public
demo store built for QA practice. Test accounts are published on the site's own
login page. Checkout is simulated — no real payment, sample info only.
**Date:** December 14, 2026
**Method:** Manual black-box testing. Every failure was re-checked against
`standard_user` as a control with the same steps, so each defect below is
isolated to the account, not the environment.

## Summary
- Test cases executed: **22**
- Pass: **17** · Fail: **5** · **Pass rate: 77.3%**
- Defects logged: **5** (1 Critical, 2 High, 2 Medium)
- All `standard_user` flows passed, including checkout arithmetic
  ($29.99 + $2.40 tax = $32.39) and negative validation.
- Note: `locked_out_user` being rejected is expected behavior and is counted
  as a pass. `performance_glitch_user` login passed; delay was not timed, so
  no performance claim is made.

## Defects

### DEF-01 [Critical] Checkout last-name field corrupts first name (problem_user)
Steps: log in as `problem_user`, add Backpack, Checkout, enter First Name
"Test", Last Name "User", ZIP "32304", Continue.
Expected: fields accepted, proceed to overview.
Actual: Last Name stays empty, First Name is overwritten with "r", error
"Error: Last Name is required". Reproduced on re-entry. Checkout is impossible.
Control: `standard_user` accepts the same input and completes checkout.

### DEF-02 [High] Add to cart does not respond for 3 of 6 products (problem_user)
Bolt T-Shirt, Fleece Jacket, and Test.allTheThings() T-Shirt buttons do not
respond; cart badge stops at 3. Control: `standard_user` adds all 6.

### DEF-03 [High] Inventory prices/image/layout differ (visual_user)
Cart icon misplaced/tilted, Backpack shows a dog placeholder image, and prices
differ from standard (e.g. Bike Light $96.84 vs $9.99; Onesie $58.68 vs $7.99).
Control: `standard_user` prices, images, and layout are normal.

### DEF-04 [Medium] Sort Name (Z to A) does not reorder (problem_user)
Sort control shows "Name (Z to A)" selected but product order is unchanged.
Control: `standard_user` reorders correctly, both name and price sorts.

### DEF-05 [Medium] All product images are the same placeholder (problem_user)
All 6 products show the identical dog placeholder image.
Control: `standard_user` shows 6 distinct product images.

## Files
- `saucedemo_test_cases.csv` — all 22 executed cases with expected/actual/result
- `saucedemo_defects.csv` — the 5 defects with steps, expected, actual, severity
- `saucedemo_report.py` — loads both CSVs into SQLite and reports pass rate and
  defects by severity/module via SQL (`python3 saucedemo_report.py`)
