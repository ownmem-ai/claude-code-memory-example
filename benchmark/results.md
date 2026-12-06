| task | arm | median total tokens | range | median turns | convention checks passed |
|---|---|---|---|---|---|
| T1-get-invoice | A | 69,542 | 67,878–69,593 | 7 | 9/9 |
| T1-get-invoice | B | 73,159 | 73,132–73,746 | 6 | 9/9 |
| T2-discount | A | 49,684 | 49,677–49,687 | 3 | 9/9 |
| T2-discount | B | 52,767 | 52,758–52,777 | 3 | 9/9 |
| T3-delete-customer | A | 85,985 | 85,975–105,860 | 8 | 7/12 |
| T3-delete-customer | B | 74,455 | 73,433–75,609 | 9 | 12/12 |
| T4-date-test | A | 73,652 | 73,564–76,363 | 7 | 9/9 |
| T4-date-test | B | 71,084 | 70,984–71,090 | 5 | 9/9 |
| T5-create-customer | A | 89,296 | 89,286–89,301 | 11 | 9/12 |
| T5-create-customer | B | 75,370 | 75,319–75,918 | 10 | 12/12 |
| T6-clone | A | 91,736 | 66,961–91,756 | 8 | 9/9 |
| T6-clone | B | 90,588 | 90,455–90,595 | 7 | 9/9 |

Overall (n=18 runs per arm): total tokens A 1,375,796 vs B 1,313,239 (-4.5%); output tokens A 21,217 vs B 20,068 (-5.4%); turns A 128 vs B 119 (-7.0%); convention checks A 52/60 (87%) vs B 60/60 (100%).

Failed checks A: {"UTC ISO via nowIso (meeting 2026-10-14)": 2, "already-deleted → customer-not-found": 3, "zod schema in src/schemas (ADR-0004)": 3}
Failed checks B: {}
