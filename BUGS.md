# Loan Rule Bug Fixes

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | due_date | The due date is one day early. | LOAN_DAYS - 1 adds only 13 days. | Removed - 1 to add the full 14 days. | The starter test returned 2026-12-19 instead of 2026-12-20. |
| 2 | days_late | Late returns show zero late days, while early returns can show late days. | The due date and return date were subtracted in the wrong order. | Changed the calculation to returned - due. | Ran a Python check with late and early return dates and compared the results. |
| 3 | calculate_fine | The fine can exceed Rs. 100. | The condition checks late days instead of the calculated fine. | Changed the condition to compare fine with MAX_FINE. | An AI-assisted test checked a return that was 55 days late and exposed the incorrect fine. |
| 4 | can_borrow | A member with three active loans can borrow another book. | The condition uses <= instead of <. | Changed <= to < to enforce the borrowing limit. | An AI-assisted test returned True when the member already had three active loans. |
| 5 | is_overdue | Checking an unreturned loan raises TypeError. | A date object is compared with a string. | Converted due_on to a date object before comparison. | An AI-assisted pytest test exposed the date comparison error. |
| 6 | member_summary | The member summary raises KeyError. | The code accesses fines instead of fine. | Replaced loan["fines"] with loan["fine"]. | The failing member summary test showed KeyError: 'fines' in the traceback. |
