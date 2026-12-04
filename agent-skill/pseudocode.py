"""
Reference Python Pseudocode for EShop AI-Driven API Test Generator (HW06 - G9.5)
Demonstrates the 4-pass guided prompting pipeline, deduplication gate (>= 35 TCs/API),
AI Audit Log capture, and Postman Collection skeleton export with X-Student-Id.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable, Dict, List, Tuple
import hashlib
import json


@dataclass
class APIContract:
    fr_id: str
    endpoints: List[Dict[str, str]]
    parameters: List[Dict[str, str]]
    state_rules: List[str]
    security_constraints: List[str]
    response_schemas: Dict[str, Dict]


@dataclass
class TestCase:
    tc_id: str
    fr_id: str
    endpoint: str
    technique: str
    title: str
    preconditions: str
    input_payload: Dict
    expected_status: int
    expected_behavior: str
    audit_status: str = "PENDING_AUDIT"  # Updated by human: VALID | INVALID | INCOMPLETE
    source: str = "AI_GENERATED"         # AI_GENERATED | MANUAL_EXTENSION


@dataclass
class AuditLogEntry:
    tool_name: str
    timestamp: str
    task_stage: str
    prompt: str
    ai_output: str


PASS_PLAN: List[Tuple[str, int]] = [
    ("Domain Partition", 12),
    ("State Transition", 7),
    ("Security (SEC-01..07)", 10),
    ("Schema Validation", 6),
]

SEC_RULES: List[str] = [
    "SEC-01: No plaintext password storage/exposure",
    "SEC-02: Valid JWT required on protected endpoints",
    "SEC-03: Admin role check (role='admin'), not just token presence",
    "SEC-04: Escape/sanitize user input to prevent XSS",
    "SEC-05: Parameterized DB queries to prevent SQLi",
    "SEC-06: Block client-side mass assignment (e.g., role, price tampering)",
    "SEC-07: OTP >= 6 digits, expiring, single-use, bound to requesting email",
]


def record_audit(
    audit_log: List[AuditLogEntry],
    tool_name: str,
    stage: str,
    prompt: str,
    output: str,
) -> None:
    audit_log.append(
        AuditLogEntry(
            tool_name=tool_name,
            timestamp=datetime.now(timezone.utc).astimezone().isoformat(timespec="minutes"),
            task_stage=stage,
            prompt=prompt,
            ai_output=output,
        )
    )


def deduplicate_cases(cases: List[TestCase]) -> List[TestCase]:
    seen = set()
    unique_cases: List[TestCase] = []
    for tc in cases:
        fingerprint_src = f"{tc.endpoint}|{tc.technique}|{json.dumps(tc.input_payload, sort_keys=True)}"
        fp = hashlib.sha256(fingerprint_src.encode("utf-8")).hexdigest()
        if fp not in seen:
            seen.add(fp)
            unique_cases.append(tc)
    return unique_cases


def build_postman_skeleton(
    suite: Dict[str, List[TestCase]],
    student_id: str,
    base_url: str = "http://localhost:3000",
) -> Dict:
    pre_request_lines = [
        f"const sid = pm.environment.get('studentId') || '{student_id}';",
        "pm.request.headers.upsert({ key: 'X-Student-Id', value: sid });",
        "console.log('X-Student-Id:', sid, '->', pm.request.url.toString());",
    ]
    folders = []
    for fr_id, cases in suite.items():
        items = [
            {
                "name": f"{tc.tc_id} - {tc.title}",
                "request": {
                    "method": tc.endpoint.split(" ")[0],
                    "url": f"{{{{baseUrl}}}}{tc.endpoint.split(' ', 1)[1]}",
                    "body": {"mode": "raw", "raw": json.dumps(tc.input_payload, ensure_ascii=False)},
                },
                "event": [
                    {
                        "listen": "test",
                        "script": {
                            "exec": [
                                f"pm.test('Status is {tc.expected_status}', () => pm.response.to.have.status({tc.expected_status}));"
                            ]
                        },
                    }
                ],
            }
            for tc in cases
        ]
        folders.append({"name": fr_id, "item": items})

    return {
        "info": {"name": "EShop_HW06_Generated_Suite", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
        "variable": [{"key": "baseUrl", "value": base_url}, {"key": "studentId", "value": student_id}],
        "event": [{"listen": "prerequest", "script": {"exec": pre_request_lines}}],
        "item": folders,
    }


def generate_api_test_suite(
    raw_spec: str,
    target_frs: List[str],
    student_id: str,
    llm_invoke: Callable[[str], str],
    tool_name: str = "LLM-Assistant",
    min_cases_per_fr: int = 35,
) -> Tuple[Dict[str, List[TestCase]], Dict, List[AuditLogEntry]]:
    audit_log: List[AuditLogEntry] = []
    generated_suite: Dict[str, List[TestCase]] = {}

    for fr_id in target_frs:
        # Step 1: Extract structured contract
        extract_prompt = f"Extract endpoints, params, state rules, and schemas for {fr_id} from:\n{raw_spec}"
        contract_raw = llm_invoke(extract_prompt)
        record_audit(audit_log, tool_name, f"{fr_id} - Spec Extraction", extract_prompt, contract_raw)

        # Step 2: 4-Pass Guided Generation
        fr_cases: List[TestCase] = []
        for technique, target_qty in PASS_PLAN:
            pass_prompt = (
                f"Generate >= {target_qty} {technique} test cases for {fr_id}.\n"
                f"Contract:\n{contract_raw}\nSecurity baseline:\n" + "\n".join(SEC_RULES)
            )
            pass_output = llm_invoke(pass_prompt)
            record_audit(audit_log, tool_name, f"{fr_id} - {technique}", pass_prompt, pass_output)
            # In real execution, parse JSON/Markdown table into List[TestCase]
            # parsed = parse_test_cases(pass_output, fr_id, technique)
            # fr_cases.extend(parsed)

        # Step 3: Deduplication & Minimum Count Gate (>= 35)
        fr_cases = deduplicate_cases(fr_cases)
        while len(fr_cases) < min_cases_per_fr:
            needed = min_cases_per_fr - len(fr_cases)
            expand_prompt = f"Add {needed} missing boundary/negative cases for {fr_id} avoiding duplicates."
            expand_output = llm_invoke(expand_prompt)
            record_audit(audit_log, tool_name, f"{fr_id} - Gap Expansion", expand_prompt, expand_output)
            break  # Exit placeholder loop in pseudocode representation

        generated_suite[fr_id] = fr_cases

    # Step 4: Export Postman skeleton with X-Student-Id pre-request script
    postman_collection = build_postman_skeleton(generated_suite, student_id=student_id)
    return generated_suite, postman_collection, audit_log
