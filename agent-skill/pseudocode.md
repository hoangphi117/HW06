# Pseudocode: AI-Driven API Test Generator for EShop SUT (G9.5)

## 1. Design Decisions
- **Multi-pass over one-shot:** Instead of prompting an LLM once to "generate 35 test cases", the generator splits test design into **4 focused passes** (`DOMAIN_PARTITION`, `STATE_TRANSITION`, `SECURITY_SEC`, `SCHEMA_VALIDATION`) so each technique receives dedicated reasoning depth.
- **Specification grounding:** Every pass consumes a structured `APIContract` extracted from `api_specification.md` and `SEC-01..SEC-07`, reducing hallucinated endpoints or fields.
- **Coverage & deduplication gate:** Generated cases are normalized and deduplicated; if the unique count for an FR is below `MIN_CASES = 35`, the loop triggers an expansion pass targeting underrepresented boundary/negative cases.
- **Human-in-the-loop & Anti-AI-Cheat enforcement:** All generated cases start with `audit_status = "PENDING_AUDIT"`, forcing human review (`VALID / INVALID / INCOMPLETE`) and `>= 5` manual extensions before Postman/Newman execution with `X-Student-Id`.
- **Automatic AI Audit logging:** Every LLM invocation appends `{tool_name, timestamp, prompt, raw_output}` to `ai_audit_log`.

---

## 2. Formal Pseudocode

```text
ALGORITHM Generate_EShop_API_Test_Suite
INPUT:
    spec_file       : Path to api_specification.md
    sec_rules       : List of security rules [SEC-01 .. SEC-07]
    target_fr_list  : List of selected FRs (e.g., [FR-03, FR-07, FR-17])
    student_id      : String (used for X-Student-Id header in execution export)
    llm_client      : Configured AI Model interface
    min_cases       : Integer = 35

OUTPUT:
    test_suite_drafts : Map<FR_ID, List<TestCase>> (ready for Human Audit & Excel export)
    postman_template  : Postman Collection JSON skeleton with pre-request script
    ai_audit_log      : List<AuditLogEntry>

BEGIN
    raw_spec <- READ_FILE(spec_file)
    ai_audit_log <- EMPTY_LIST
    test_suite_drafts <- EMPTY_MAP

    FOR EACH fr_id IN target_fr_list DO
        // Step 1: Extract structured API contract from raw Markdown spec
        contract_prompt <- BUILD_EXTRACTION_PROMPT(raw_spec, fr_id, sec_rules)
        contract_raw    <- llm_client.INVOKE(contract_prompt)
        APPEND_AUDIT_LOG(ai_audit_log, llm_client.name, NOW(), contract_prompt, contract_raw)
        contract <- PARSE_CONTRACT(contract_raw)

        // Step 2: Iterative 4-Pass Test Generation
        passes <- [
            ("DOMAIN_PARTITION",  12),
            ("STATE_TRANSITION",   7),
            ("SECURITY_SEC",      10),
            ("SCHEMA_VALIDATION",  6)
        ]

        fr_cases <- EMPTY_LIST

        FOR EACH (technique, target_count) IN passes DO
            prompt <- BUILD_PASS_PROMPT(contract, technique, target_count, sec_rules)
            output <- llm_client.INVOKE(prompt)
            APPEND_AUDIT_LOG(ai_audit_log, llm_client.name, NOW(), prompt, output)

            parsed_cases <- PARSE_TEST_CASES(output, fr_id, technique)
            FOR EACH tc IN parsed_cases DO
                tc.audit_status <- "PENDING_AUDIT"
                tc.source       <- "AI_GENERATED"
                APPEND(fr_cases, tc)
            END FOR
        END FOR

        // Step 3: Deduplication & Minimum Volume Gate (>= 35)
        fr_cases <- DEDUPLICATE_BY_ENDPOINT_AND_PAYLOAD(fr_cases)

        WHILE LENGTH(fr_cases) < min_cases DO
            missing_qty <- min_cases - LENGTH(fr_cases)
            gap_prompt  <- BUILD_GAP_EXPANSION_PROMPT(contract, fr_cases, missing_qty)
            gap_output  <- llm_client.INVOKE(gap_prompt)
            APPEND_AUDIT_LOG(ai_audit_log, llm_client.name, NOW(), gap_prompt, gap_output)

            extra_cases <- PARSE_TEST_CASES(gap_output, fr_id, "BOUNDARY_EXPANSION")
            fr_cases    <- DEDUPLICATE_BY_ENDPOINT_AND_PAYLOAD(fr_cases + extra_cases)
        END WHILE

        test_suite_drafts[fr_id] <- fr_cases
    END FOR

    // Step 4: Export Postman skeleton (localhost:3000 + X-Student-Id pre-request script)
    postman_template <- BUILD_POSTMAN_COLLECTION(
        test_suite_drafts,
        base_url = "http://localhost:3000",
        pre_request_script = "pm.request.headers.add({key: 'X-Student-Id', value: '" + student_id + "'}); console.log('X-Student-Id:', '" + student_id + "');"
    )

    // Step 5: Handoff to Mandatory Human Audit & Manual Extension (>= 5/API)
    RETURN (test_suite_drafts, postman_template, ai_audit_log)
END
```
