# I14: Approval-Record Procedure (DRAFT for your review)

**Status:** this is a draft (Revision 16), not in effect. It depends on **D23 (PENDING USER APPROVAL)**, and every D23-dependent element is marked **[PENDING D23]**. It doesn't invent a signing procedure: whether you sign, and how, is your D23 choice.

## 1. Purpose

Turn each of your approvals into a machine-checkable record, so that the start guard, threshold activation, kill-switch release and `risk_reset` can check every approved value against your exact wording.

## 2. Today, before the host exists

- Your approvals are recorded verbatim in `PHASE8A_DECISION_REGISTER.md`, under "Recorded user decisions". Each entry gives the date of your message, the decision ID, its scope and your text.
- No approval record, signature or identifier exists yet. None is created by this draft.

## 3. On the host, after D23 is approved

1. **Transcription first (F8).** Before any other record, transcribe each register approval into an `approval` record in the separate APPROVALS chain: one decision or parameter per record. **[PENDING D23]** The record format is design 17.2.
2. **Fields** (design 17.2):
   - `decision_id`, `approved_value` (canonical JSON) and `status` (`APPROVED`, `APPROVED_PROVISIONAL`, …);
   - `documents` (path, SHA-256 and the commit, if committed);
   - `approver`, plus `approval_text` and its SHA-256 (verbatim);
   - `source` and `approved_at` (from your message);
   - `recorded_at` (host time and clock offset);
   - the chain fields.

   **[PENDING D23]** for the whole field list.
3. **Conditional and limited approvals** keep their exact scope in `approved_value` and `approval_text`. Examples: D29-R (paper-trading simulation only), D6 (design approved, tests pending) and D1 (provisional). **[Revision 17]** Also D25: core approved, with BE-series exits excluded and X and Y not approved. They are never stored as unconditional approvals.
4. **Timestamp:** an RFC 3161 token over the record hash. **[PENDING D14]** The authority is not chosen (I9).
5. **Signature: [PENDING D23 — your choice].** The design recommends your own signature over the record hash. Without one, a record shows only that the operator transcribed an approval. **No signing procedure is defined until you decide.**
6. **Write once and anchor:**
   - write the record once;
   - mirror it into the database, which rejects UPDATE and DELETE;
   - push its hash to the anchor repository (`approvals/APR-NNNN.json`; D13 approved, execution blocked).

   **[PENDING D23]** for the identifier scheme.
7. **Your review:** a list of the transcribed records, with hashes and text, is sent to you for confirmation before any PRODUCTION profile is built. **[REVIEW]** How you confirm.
8. **Amendments:** a new record with `supersedes`. The old record is kept, and `effective_from` is always the next decision. The timing rules are in design 17.2. **[PENDING D23]**

## 4. Enforcement checks (tests after G1)

- The start guard refuses any missing, mismatched or non-PRODUCTION value, and any REHEARSAL record (G2-INT-05 and G2-INT-06; G5-15 and G5-16).
- A PRODUCTION profile can exist only when every value matches an APPROVED record (G2-RC-11).

## 5. Not covered by this draft

- The D18 values: none is approved. **[Revision 17]** This includes X = 3 and Y = 5 under D25.
- D2.
- Who the operator is.
- Your signing method.
