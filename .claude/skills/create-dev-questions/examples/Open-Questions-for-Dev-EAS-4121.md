# Open Questions for the Developer — PO Receipt Capture (EAS-4121) Test Case Rewriting

**Purpose:** We are rewriting 123 test cases (QA-9555 through QA-9677) to replace vague placeholder steps with specific, actionable test steps that include concrete test data, imperative actions, and Playwright assertions. The questions below are organized by topic and then by test case range. Answering them will allow us to finalize all rewrites in one pass.

**Test plan:** QA-9678 | **Test set:** QA-9043 | **Total tests:** 170 (47 already good, 123 to rewrite)

---

## A. General / Cross-Cutting Questions (apply to all sections)

### A1. Test data fixtures
1. Do we have standard test receipt files (PDF/JPEG/PNG) for each scenario type? For example:
   - A receipt that matches a specific open PO by printed PO number
   - A receipt with no printed PO number (for vendor+lines matching)
   - A receipt with multiple lines
   - A receipt with over-quantity / price-difference scenarios
   - A receipt with a duplicate document number already on file
   - A receipt with tax and freight printed on it
   - A receipt with an unresolvable vendor
   - A receipt with a non-numeric PO number (for tenant numbering rule tests)
   If standard fixtures exist, what are the file names and what PO numbers / vendors / materials do they contain?

2. If no standard fixtures exist, can the dev team provide a set of sample receipt files with known content that QA can use?

3. Are there standard test PO numbers, vendor names, and material numbers we should use consistently across all test cases? Or does QA create their own per environment?

### A2. UI selectors / test IDs
4. Can the dev team provide a list of `data-testid` attributes (or equivalent selectors) for the following UI elements? This is critical for Playwright automation assertions.

   | Element | Needed for |
   |---|---|
   | PO Receipt Capture upload step container | All tests starting from upload |
   | File upload input / drop zone | Upload tests |
   | Upload error message | Upload rejection tests |
   | Processing indicator / spinner | Processing tests |
   | Purchase order confirmation step container | Confirmation step tests |
   | "Use This Purchase Order" button | Confirmation tests |
   | "Search for Purchase Order" button | Confirmation tests |
   | "Create Purchase Order" button | Create PO tests |
   | PO number link in heading | Confirmation tests |
   | Candidate PO list / grid | Confirmation tests |
   | PO search grid | Confirmation tests |
   | "Approve Purchase Order" button | Approval tests |
   | Approval dialog | Approval tests |
   | Receipt line review step container | All review step tests |
   | Review heading ("Review receipt lines") | Review tests |
   | Line table / row | Review tests |
   | Line checkbox | Review tests |
   | Receive quantity input | Quantity tests |
   | Price input | Price tests |
   | Stocking area selector | Review tests |
   | "Add Line" button | Add line tests |
   | "Add to PO" button | Add scanned line tests |
   | Add-line dialog | Add line tests |
   | "Submit Changes" button | Submit changes tests |
   | "Receive Lines" button | Receiving tests |
   | "Adjust Tax" button | Tax/freight tests |
   | "Adjust Freight" button | Tax/freight tests |
   | Tax dialog | Tax/freight tests |
   | Freight dialog | Tax/freight tests |
   | Receive date input | Header fields tests |
   | Invoice number input | Header fields tests |
   | Invoice date input | Header fields tests |
   | Duplicate invoice error message | Duplicate tests |
   | Success step container | Success tests |
   | "Go to PO" button | Success tests |
   | "Go to PO Receipt Capture tool" button | Success tests |
   | Close PO confirmation dialog | Success tests |
   | Back button | Navigation tests |
   | Cancel button | Navigation tests |
   | Unsaved changes confirmation dialog | Navigation tests |
   | Receipt totals display | Review/quantity/price tests |
   | Over-receipt warning note | Quantity tests |
   | Price difference warning note | Price tests |
   | "Not matched" label on a line | Matching tests |
   | Pending change indicator | Price/submit tests |
   | Warning / info message banners | Various tests |

### A3. Navigation
5. Is the only way to reach the PO confirmation step by uploading a receipt and waiting for processing, or is there a dev tool / URL parameter / test harness to jump directly to a specific step with pre-seeded data? (This affects how much setup each test needs.)

6. What is the full navigation path to the PO Receipt Capture screen? (e.g., `EAS > Home > PO Receipt Capture` or `Purchasing > Purchase Orders > Receipt Capture`?)

### A4. Permissions setup
7. How does QA configure a user with specific permissions (or remove them) in the test environment? Is this done via the admin UI, API, or database? Specifically we need to test users with and without:
   - `importPurchaseOrderReceipts:manage` (Manage Import PO Receipts)
   - Purchase order receive permission
   - Purchase order add permission
   - Purchase order update permission
   - Purchase order close permission
   - Purchase order approve permission / approval limit

8. Can a single test user have different permissions per facility, or do we need separate users for cross-facility permission tests?

### A5. Tenant configuration
9. How does QA configure the following tenant-level settings in the test environment?
   - Require purchase order approval (on/off)
   - Automatically close completed purchase orders (on/off)
   - Require invoice number when receiving (on/off)
   - Restrict how far back a receive date may be dated (the allowed date range)
   - Tenant lets users supply their own PO numbers (on/off)
   - Tenant only allows numeric PO numbers (on/off)
   - PO number max length

10. Is there a single test tenant where all these can be toggled, or do we need separate tenants for different configurations?

### A6. Server-side verification / API
11. What API endpoints can QA use to verify server-side state after a test? Specifically:
    - Verify a receipt was posted (and its status, facility, quantities)
    - Verify a PO line's received quantity and remaining open quantity
    - Verify a PO's approval status
    - Verify a PO was closed
    - Verify the scanned document attachment was saved
    - Verify tax/freight amounts on the PO
    - Verify the duplicate invoice check result
    - Verify the receipt review record's facility

12. Are there admin screens or reports where QA can verify these without hitting the API directly?

### A7. Processing / OCR
13. How long does receipt processing typically take? Is there a polling mechanism, a webhook, or a synchronous wait? This affects how test steps should handle the processing wait.

14. Can the OCR extraction results be inspected before the confirmation step, or are they only visible through the matched PO / extracted data on the confirmation step?

---

## B. Section-Specific Questions

### Section 07 — Purchase Order Confirmation Step (QA-9555 through QA-9569)

15. **QA-9555 / QA-9556**: When a receipt is matched to a PO, does the confirmation step show the PO regardless of approval status, or are unapproved POs filtered out of matching entirely? (Scenario 41 says "can receive lines" but Scenario 42 just says "matched purchase order" — can a PO be matched but not approved?)

16. **QA-9556**: Is the PO number in the heading a clickable link (`<a>` tag) or a button styled as text? Does it open in a new browser tab (`target="_blank"`) or a new window? Does the original tab retain the capture state in memory or via server-side session?

17. **QA-9557**: When "Search for Purchase Order" is selected, does the search grid appear inline on the confirmation step, or does it open a separate dialog/page? After selecting a different PO, are scanned lines automatically re-matched, or does the user trigger it? Can the search grid find closed/canceled POs, or does it filter to receivable POs only?

18. **QA-9558**: When multiple POs share the same printed number, are all candidates shown automatically in a list, or does the user click something to expand the candidate list? Is there a loading state while the selected candidate PO is fetched from its facility?

19. **QA-9559**: After receiving lines on a cross-facility PO, is the facility context visible anywhere on the success step or receipt record (so QA can verify via UI), or is it only verifiable server-side? Does the close offer mention the facility?

20. **QA-9560**: When the scan reports no PO found or ambiguous match, what exactly does the warning text say? Is it a banner, an alert, or inline text? After selecting a different PO, does the warning disappear immediately or only after the PO is loaded?

21. **QA-9561**: When loading a selected PO fails, is the error "Failed to fetch the purchase order" shown as a toast, banner, or inline alert? Does the confirmation step retain the search grid or revert to the previous state?

22. **QA-9562**: For an unapproved PO, the error reads "This purchase order is not approved and cannot receive lines." — is this a static alert or does it include the PO status dynamically? Is "Use This Purchase Order" visibly enabled but with a warning, or does it look disabled?

23. **QA-9563**: For a closed/canceled PO, the error reads "This purchase order is <status> and cannot receive lines." — does `<status>` get replaced with "closed" or "canceled"? Is "Use This Purchase Order" greyed out / disabled, or completely hidden?

24. **QA-9564**: The "Approve Purchase Order" action on the alert — is it a button, a link, or part of the alert component? Does the approval dialog open as a modal, a drawer, or a new page? After the dialog closes, does the entire confirmation step reload, or just the alert section?

25. **QA-9565**: When a PO total exceeds the user's approval limit, does the approval dialog automatically ask for an authorized approver's credentials, or does the user click a secondary action? What credentials are needed — username/password, just username, or something else?

26. **QA-9566**: The "Request Approval" option in the approval dialog — is it a button, a tab, or a link? Does the request approval drawer open as a side panel or a modal? After submitting, does the PO reload immediately or is there a delay?

27. **QA-9567**: When a PO is denied from the capture flow, does the denial happen inside the approval dialog or in a separate confirmation? After denial, does the confirmation step show the same "not approved" error, or a different "denied" message?

28. **QA-9568**: When the user lacks the update permission and the PO is unapproved, is the "Approve Purchase Order" action completely absent, or is it visible but disabled? Is there any explanation of why it's not offered?

29. **QA-9569**: When the user cancels from the confirmation step, is the confirmation dialog a standard browser confirm, a custom modal, or a toast with action buttons? After choosing to exit, does the upload step reset completely (file input cleared, no residual state)?

### Section 08 — Creating a Purchase Order From the Receipt (QA-9570 through QA-9578)

30. **QA-9570**: The "No purchase order exists for this receipt yet." message with "Create Purchase Order" — is this shown only when no PO is matched, or also when the matched PO is closed/canceled? Is it a banner, a card, or inline text?

31. **QA-9572**: In the create PO dialog, is the vendor field a free-text input, a searchable dropdown, or both? When the tenant lets users supply their own PO number, is the PO number field a text input with validation, or does it have a specific format mask?

32. **QA-9573**: When the vendor can't be resolved, the hint reads "The vendor on the scanned document (<vendor name>) could not be matched. Search for the correct vendor." — does `<vendor name>` show the raw OCR text, or does it show a best-guess matched name?

33. **QA-9574**: When the scanned PO number breaks tenant rules (non-numeric or too long), is there a visible explanation of why it wasn't prefilled, or is the field just empty with no explanation?

34. **QA-9575**: After creating a PO, the message "Purchase order created" — is it a toast, a banner, or inline? Does the receipt line review step open immediately, or is there a loading transition? The new PO has no lines — does the review step show all scanned lines as "Not matched" with a specific message explaining the PO is empty?

35. **QA-9576**: When a PO number is already in use, is the validation inline (field-level error) or a banner? Does it check in real-time as the user types, or only on submit?

36. **QA-9577**: When the create request fails, does the failure reason appear inline in the dialog or as a toast? Are all entered values preserved exactly, or are some fields reset?

37. **QA-9578**: When canceling PO creation, does the dialog close to reveal the confirmation step in its previous state (with the "No purchase order exists" message still visible)?

### Section 09 — Receipt Line Matching (QA-9579 through QA-9588)

38. **QA-9579**: On the receipt line review step, is each scanned line shown as a row in a table with columns for scanned data (material, qty, price) and PO line data (material, open qty, price)? What columns are visible?

39. **QA-9580 through QA-9583**: For the different matching strategies (material number, cross-reference, vendor material number, description) — are these matching rules visible to the user anywhere, or is the matching entirely behind-the-scenes? Can QA verify which strategy was used, or only that the lines are paired?

40. **QA-9584**: When two scanned lines could match the same PO line, how does the system decide which one gets paired? Is it the first match, the closest quantity match, or something else? Is this deterministic?

41. **QA-9585**: For a not-matched line, is the "Not matched" label shown in the PO line column? Is the line's checkbox disabled, hidden, or just unchecked? What exactly does the warning about unmatched lines say — is it a count ("3 lines not matched") or generic?

42. **QA-9586**: When a scanned quantity exceeds the open quantity, is the warning shown inline on the line, as a banner, or both? Does the warning text include the specific quantities ("Scanned: 12, Open: 10") or is it generic?

43. **QA-9587**: When a scanned price differs from the PO price, is the warning shown inline on the line? Does it show the specific prices ("Scanned: $15.00, PO: $12.50") or just a generic "price differs" note?

44. **QA-9588**: After re-matching against a different PO, are the old warnings cleared immediately, or only after the re-match completes? Is there a loading indicator during re-matching?

### Section 10 — Reviewing the Receipt Lines (QA-9589 through QA-9598)

45. **QA-9589**: The review heading reads "Review receipt lines" — is the PO number and vendor name shown in the heading itself, in a sub-heading, or in a separate info bar? Is the instruction about "only checked lines will be received" a tooltip, a banner, or inline text?

46. **QA-9590**: When a line's checkbox is cleared, does the row visually change (greyed out, strikethrough, etc.)? Do the receipt totals update immediately or with a brief delay?

47. **QA-9591**: When manually pairing a not-matched line, is the PO line selection a dropdown, a search field, or a modal with a list? After pairing, does the line's checkbox become checked automatically?

48. **QA-9592**: When re-pairing a line, does the released PO line become immediately available in other lines' selection lists, or is there a delay?

49. **QA-9593**: Is the already-claimed PO line removed from the selection list, shown but disabled, or shown with a "claimed" badge?

50. **QA-9594**: For the "only open PO lines" rule — are deleted/closed/zero-quantity lines completely absent from the selection list, or shown but disabled with a status label?

51. **QA-9595**: When a pairing is cleared, does the line revert to its original state (unchecked, "Not matched")? Is there an explicit "clear pairing" button, or is it done by selecting a "None" option in the PO line dropdown?

52. **QA-9596**: For the stocking area selector — is it a dropdown, a search field, or a modal? Does it default to a specific stocking area, or is it blank until the user selects one? Is it required before receiving?

53. **QA-9597**: For a non-file material, is the absence of a stocking area selector noticeable (empty space, "N/A", or a note explaining why)?

54. **QA-9598**: For the receipt totals — are they shown in a fixed footer, a sidebar, or inline below the table? Is the scanned document total shown as a read-only field for comparison, or is it highlighted when it differs from the calculated total?

### Section 11 — Adding a Line the Scan Missed (QA-9599 through QA-9602)

55. **QA-9599**: Is the "Add Line" action a button above the table, a link, or a menu item? What does it look like — is it always visible or only on hover?

56. **QA-9600**: When the "Add Line" action is hidden, is the space where it would be completely empty, or is there a placeholder?

57. **QA-9601**: In the add-line dialog, is the material field a free-text input, a searchable dropdown, or both? After adding a line, does the review table update in place, or does it reload? Does the new line appear at the bottom of the table or in a specific position?

58. **QA-9602**: When the PO is reloaded during the review (what triggers a reload — is it automatic, or does the user trigger it?), does the review table show a loading state? Does the added line retain its checked status after the reload?

### Section 12 — Adding a Scanned Line to the Purchase Order (QA-9603 through QA-9610)

59. **QA-9603**: Is the "Add to PO" action shown as a button on each not-matched line row, or does it appear in a context menu / on hover?

60. **QA-9604**: When the "Add to PO" action is hidden, is the line row otherwise identical to a line that has the action, or does the row look different?

61. **QA-9605**: The progress indicator while the scanned material number is looked up — is it a spinner, a progress bar, or a skeleton? How long does the lookup typically take?

62. **QA-9606**: For a non-file material, the note explains it will be added as a non-file material — is this note an info banner in the dialog, inline text beneath the material field, or a tooltip?

63. **QA-9607**: After adding the scanned line to the PO, does the scanned line's row in the review table update to show the new PO line pairing? Does it become checked automatically?

64. **QA-9608**: The add action being "unavailable" — is the add button disabled, hidden, or does it show a validation error on click?

65. **QA-9609**: When the add request fails, does the failure reason appear in the dialog or as a toast? Does the dialog retain all entered values?

66. **QA-9610**: When adding a line sends the PO back for approval, does the review step immediately show the "cannot receive" message, or does it appear after the user tries to receive? Is the "Approve Purchase Order" action offered in the same location as on the confirmation step?

### Section 13 — Quantities and Over-Receipt (QA-9611 through QA-9618)

67. **QA-9611**: Is the receive quantity input a text field, a number input, or a spinner? Does it have min/max validation?

68. **QA-9612**: When the receive quantity is changed, do the totals update in real-time (on each keystroke) or on blur/enter?

69. **QA-9613**: After receiving 4 of 10, can QA verify the remaining open quantity (6) via the PO screen or API? What field shows this?

70. **QA-9614**: How is the over-receipt quantity "highlighted" — is it a colored background, a border, an icon, or bold text? Does the note "2 over open" appear inline beneath the input, as a tooltip, or in a banner?

71. **QA-9615**: The note "Submit the changes to the purchase order before receiving" — is it shown on the "Receive Lines" button (as a tooltip), as a banner, or inline? After "Submit Changes" raises the ordered quantity, does the over-receipt highlighting disappear?

72. **QA-9616**: When the user can't change the PO, is the warning a banner, an inline alert, or both? Does the "Receive Lines" button show a tooltip explaining why it's disabled, or is it just greyed out?

73. **QA-9617**: When a line's receive quantity is blank or zero, is the "Receive Lines" button disabled with an explanation, or just disabled?

74. **QA-9618**: When no line is checked, is the "Receive Lines" button disabled with an explanation, or just disabled?

### Section 14 — Prices (QA-9619 through QA-9624)

75. **QA-9619**: Is the price input a currency-formatted field, a plain number input, or a text field with validation? Does it show a currency symbol?

76. **QA-9620**: How is the price "highlighted" — same style as the over-quantity highlight, or different? The note "PO price: <purchase order price>" — is it always shown, or only when the price differs? Is the informational message about submitting changes a banner, an inline alert, or a tooltip?

77. **QA-9621**: When a price is edited, is the "pending" status shown as a badge, an icon, a background color, or text? Where exactly is the pending change listed — on the line itself, in a separate "pending changes" panel, or both?

78. **QA-9622**: When prices are read-only, are the fields visibly disabled (greyed out), or do they look the same but not respond to input?

79. **QA-9623**: When setting a price back to the PO price, does the "pending" indicator disappear immediately, or after a brief delay? Is there any visual confirmation that the change was cleared?

80. **QA-9624**: For an unchecked line with differences, is the lack of a pending indicator the only signal, or is there a positive "ignored" or "not receiving" indicator?

### Section 15 — Submitting Purchase Order Changes (QA-9625 through QA-9629)

81. **QA-9625**: Is the "Submit Changes" button always visible (but disabled when no changes are pending), or is it hidden entirely when there are no pending changes?

82. **QA-9626**: After "Submit Changes" succeeds, does the review table reload in place, or does the entire step refresh? Does the "Purchase order updated" message appear as a toast or a banner? How long does the reload take?

83. **QA-9627**: When submitting changes sends the PO back for approval, does the "cannot receive" message appear immediately, or only after the user attempts to receive? Is the "Approve Purchase Order" action offered in the same way as on the confirmation step?

84. **QA-9628**: When a partial failure occurs, does the failure reason identify which specific line(s) failed? Are the successful changes reflected immediately in the review table, or only after a reload?

85. **QA-9629**: The warning about setting lines back to PO price — is it a banner, an inline alert, or shown on the "Receive Lines" button? Does it list the specific lines that need to be corrected?

### Section 16 — Tax and Freight (QA-9630 through QA-9637)

86. **QA-9630**: Are "Adjust Tax" and "Adjust Freight" buttons, links, or menu items? Where are they positioned — beside "Receive Lines", above the table, or in a toolbar?

87. **QA-9631**: In the tax dialog, is the tax amount a single total field, or does it show per-line breakdowns? When spreading across checked lines, does the dialog show the calculated per-line amounts, or does it just apply them behind the scenes?

88. **QA-9632**: Same questions as QA-9631 but for the freight dialog. Additionally, when the dialog says "eligible checked lines" — does it visually indicate which lines are eligible and which are not?

89. **QA-9633**: In the freight dialog, are ineligible lines (already received or already carrying freight) shown but disabled, or completely hidden? Is there an explanation of why they're excluded?

90. **QA-9634**: When applying tax or freight fails, does the failure reason appear in the dialog or as a toast? Do the totals update and then revert, or do they not change at all?

91. **QA-9635**: When the capture is abandoned after applying tax/freight, does the PO retain the tax/freight amounts immediately (synchronous) or is there a delay? Can QA verify this via the PO screen?

92. **QA-9636**: When tax/freight is applied and the PO requires approval, does the PO stay approved silently, or is there a visible indicator that it remained approved?

93. **QA-9637**: The message about scanned tax/freight being "for reference only" — is it a banner, an inline note near the totals, or a tooltip? Are the scanned amounts shown in the totals area but visually distinct from the PO amounts?

### Section 17 — Receipt Header Fields (QA-9638 through QA-9641)

94. **QA-9638**: Is the receive date a date picker, a text input with a date mask, or a free-text field? Does it default to today's date on step entry, or on first interaction? How is "required" indicated — an asterisk, a label, or validation on submit?

95. **QA-9639**: Are the invoice number and invoice date shown in a header section above the line table, in a sidebar, or below the table? Are they always visible, or in a collapsible section?

96. **QA-9640**: When the invoice number is required, is the field marked with an asterisk, a different color, or a label? Does the "Receive Lines" button show a tooltip explaining why it's disabled when the invoice number is missing?

97. **QA-9641**: When a date is out of range, is the validation inline (field-level error), a banner, or both? Does the error message specify the allowed range? Is "later than today" checked for both receive date and invoice date, or only receive date?

### Section 18 — Duplicate Invoice / Document Numbers (QA-9642 through QA-9647)

98. **QA-9642**: When a duplicate document number is detected during the scan, is the error shown on the confirmation step, the review step, or both? Does it block progression to the review step, or does it allow progression but block receiving?

99. **QA-9643**: When the user corrects the invoice number, does the duplicate error clear immediately (real-time check) or after a brief delay? Is there a visible "checking..." indicator?

100. **QA-9644**: When typing an invoice number that's already on file, is the check real-time (on each keystroke) or on blur? The error message "Invoice number <invoice number> has already been received for this vendor." — does it appear inline beneath the field, as a banner, or both?

101. **QA-9645**: When a different PO is selected, is the duplicate check re-run automatically, or does the user need to trigger it? Is there a loading indicator during the re-check?

102. **QA-9646**: When the duplicate lookup fails, is the failure shown to the user, or is it silent (the user is just not blocked)? Is there any indication that the check was bypassed?

103. **QA-9647**: When a duplicate is refused at submission, is the error shown on the review step (as a banner, toast, or inline)? Does the review state remain intact so the user can correct the number?

### Section 19 — Receiving the Lines (QA-9648 through QA-9660)

104. **QA-9648**: After "Receive Lines" is selected, is there a loading state while the receipt is posted? Does the success step appear immediately, or is there a transition? Are only checked lines received, or are all paired lines received regardless of checkbox state?

105. **QA-9649**: Is the scanned document attached with its original file name visible on the PO's attachment list? Can QA verify the attachment via API?

106. **QA-9650**: The "no further confirmation dialog" — does this mean "Receive Lines" is a single-click action with no intermediate confirmation, or is there a brief loading state that could be mistaken for a confirmation?

107. **QA-9651**: When the PO is not approved, is the "Receive Lines" button disabled with a specific message about approval, or just disabled? Is the "Approve Purchase Order" action offered from the review step in the same way as from the confirmation step?

108. **QA-9652**: When changes are pending, is the reason "changes must be submitted first" shown as a tooltip on the disabled "Receive Lines" button, as a banner, or both?

109. **QA-9653**: When the receipt fails as a single unit, does the error "Failed to receive the PO receipt lines" appear as a toast, a banner, or an inline alert? Does the review table retain all the user's edits (quantities, prices, checkboxes)?

110. **QA-9654**: The error message "You do not have permission to receive purchase order lines..." — is this shown as a banner on the review step, or does it appear when the user tries to click "Receive Lines"? Is the button disabled or does it show the error on click?

111. **QA-9655 through QA-9657**: For server-side refusal tests (no receive permission, wrong facility), how does QA simulate a server-side refusal — by removing the permission after the page loads, by intercepting the request, or by using a user that lacks the permission? Is the refusal shown as a toast, banner, or inline error?

112. **QA-9658**: For the file type validation at confirmation — is this checked client-side before submission, or only server-side? If client-side, what file types are accepted (PDF, JPEG, PNG) and what's the max size (15 MB)?

113. **QA-9659**: When a receipt review is submitted again, is the refusal shown the same way as other server-side refusals? Can QA trigger this by navigating back to the review step after receiving, or does the step prevent re-entry?

114. **QA-9660**: When a PO that cannot receive is submitted, is the refusal message specific about why (unapproved, closed, canceled), or is it a generic "cannot receive" error?

### Section 20 — Success and Follow-Up (QA-9661 through QA-9668)

115. **QA-9661**: The success step heading "PO receipt captured successfully" — is it an `<h1>`, `<h2>`, or a custom heading component? Does the message include the PO number and vendor name dynamically?

116. **QA-9662**: The "Go to PO <purchase order number>" button — does it navigate in the same tab or open a new tab? Does it replace the capture screen entirely?

117. **QA-9663**: The "Go to PO Receipt Capture tool" button — does it navigate to a fresh upload step, or does it reload the entire PO Receipt Capture application? Is there any residual state (e.g., the previously uploaded file)?

118. **QA-9664**: The close PO confirmation — is it a modal, a banner with action buttons, or an inline prompt? After confirming, does the "Purchase order closed" message appear as a toast or inline? After declining, does the success step remain visible?

119. **QA-9665 through QA-9667**: For the "no close offer" tests — is the absence of the close prompt the only signal, or is there a neutral message like "PO remains open"? How does QA distinguish "not asked because tenant auto-closes" from "not asked because no permission" from "not asked because lines remain open"?

120. **QA-9668**: When the close fails, does the "Failed to close purchase order" message appear as a toast or a banner? Does the success step remain visible with the close prompt dismissed, or does the close prompt remain?

### Section 21 — Navigating Away, Back, and Cancelling (QA-9669 through QA-9673)

121. **QA-9669**: The "Back" button — is it always visible on the review step, or does it appear conditionally? After going back with no edits, does the confirmation step retain its previous state (matched PO, warnings)?

122. **QA-9670**: The unsaved changes confirmation — is it a browser `confirm()` dialog, a custom modal, or a banner with action buttons? What are the exact button labels ("Stay" / "Discard", "Cancel" / "Continue", etc.)?

123. **QA-9671**: The cancel confirmation warning text — does it say "exiting discards the PO receipt capture" exactly, or is the wording different? What are the exact button labels for "stay" vs "exit and discard"?

124. **QA-9672**: After cancelling, can QA verify that PO changes (line additions, tax, freight, approval) remain on the PO? Is this verified via the PO screen or API?

125. **QA-9673**: When the user navigates away from the PO Receipt Capture screen (e.g., clicks a different menu item), is there a warning before the capture is discarded, or is it discarded silently? Is "navigating away" the same as "cancelling", or does it bypass the confirmation?

### Section 22 — Facility Scoping (QA-9674 through QA-9677)

126. **QA-9674**: When a receipt is scanned in facility A and the user can receive in facilities A and B, are POs from both facilities shown in a single candidate list, or are they grouped/separated by facility? Is the facility visible on each candidate?

127. **QA-9675**: For the duplicate check scope — can QA verify that the same document number at a different vendor or facility is NOT treated as a duplicate? Is this verifiable via UI (no error shown) or only via API (check the duplicate check response)?

128. **QA-9676**: When receiving posts to the PO's facility (facility B), can QA verify via the PO screen that the received quantities and stocking areas are at facility B? Is the facility visible on the PO line's received quantities?

129. **QA-9677**: The receipt review record is kept for facility A — is this verifiable via an admin screen, API, or only via database query? Where does QA see the receipt review record's facility?

---

## C. Summary of What We Need

To finalize all 123 test case rewrites, we need:

1. **A list of `data-testid` attributes** (or equivalent selectors) for all UI elements listed in section A2 — this is the single most impactful item for Playwright automation.

2. **Standard test data fixtures** — receipt files with known content, and matching POs/materials/vendors in the test environment (section A1).

3. **Permission and tenant configuration instructions** — how to set up users and tenants for the various permission/config scenarios (sections A4, A5).

4. **API endpoints for server-side verification** — so we can write assertions for things that aren't visible in the UI (section A6).

5. **Answers to the 129 section-specific questions** above (sections B1 through B22) — many of these are about exact UI behavior, message wording, and error presentation that we can't determine from the GherkinBDD alone.

Once we have these, we can rewrite all 123 test cases in a single pass and push them to Jira.
