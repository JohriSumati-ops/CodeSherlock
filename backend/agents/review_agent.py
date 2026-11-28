
def generate_review(
    repository_id: str,
    analysis: dict,
    bug_report: dict,
    test_report: dict,
    original_test_results: dict = None,
    patch_result: dict = None,
    application_result: dict = None,
    validation_result: dict = None
):
    """
    Consolidate outputs from CodeSherlock agents into one
    structured repository review.
    """

    original_test_results = original_test_results or {}

    patch_result = patch_result or {}
    application_result = application_result or {}
    validation_result = validation_result or {}

    findings = bug_report.get("findings", [])

    severity_counts = bug_report.get(
        "severity_counts",
        {"high": 0, "medium": 0, "low": 0}
    )

    # ----------------------------------------------
    # Determine patch lifecycle status
    # ----------------------------------------------

    if not patch_result:
        patch_status = "not_generated"

    elif patch_result.get("status") == "needs_manual_review":
        patch_status = "needs_manual_review"

    elif patch_result.get("status") == "no_changes":
        patch_status = "no_changes"

    elif patch_result.get("status") == "proposed":
        if not application_result:
            patch_status = "proposed"
        elif not validation_result:
            patch_status = "applied_not_validated"
        else:
            patch_status = "validated"

    else:
        patch_status = patch_result.get("status", "unknown")

    # ----------------------------------------------
    # Determine final verdict
    # ----------------------------------------------

    validation_status = validation_result.get("status")

    if validation_status == "passed" and patch_status == "validated":
        verdict = "validated"
        verdict_message = (
            "The proposed patch was applied to a separate repository "
            "copy and all executed tests passed."
        )

    elif validation_status == "failed":
        verdict = "failed_validation"
        verdict_message = (
            "The patched repository failed its test suite. "
            "The proposed correction requires further investigation."
        )

    elif validation_status in ("timeout", "error"):
        verdict = "validation_error"
        verdict_message = (
            "Patch validation could not complete successfully. "
            "Review the Docker execution output."
        )

    elif patch_status == "needs_manual_review":
        verdict = "needs_manual_review"
        verdict_message = (
            "The patch generator determined that the proposed change "
            "requires human review."
        )

    elif patch_status == "no_changes":
        verdict = "no_changes"
        verdict_message = (
            "The patch generator did not identify a justified source "
            "change for this finding."
        )

    elif patch_status == "applied_not_validated":
        verdict = "not_validated"
        verdict_message = (
            "The patch was applied, but post-patch validation "
            "has not been completed."
        )

    elif patch_status == "proposed":
        verdict = "patch_proposed"
        verdict_message = (
            "A patch has been generated but has not yet been applied "
            "and validated."
        )

    elif findings:
        verdict = "review_required"
        verdict_message = (
            "Potential issues were detected. No validated patch "
            "is available for this review."
        )

    else:
        verdict = "no_findings"
        verdict_message = (
            "No potential issues were detected by the configured "
            "static checks. This does not guarantee that the "
            "repository is bug-free."
        )

    # ----------------------------------------------
    # Build recommendations
    # ----------------------------------------------

    recommendations = []

    for finding in findings:
        recommendations.append({
            "file": finding.get("file"),
            "line": finding.get("line"),
            "severity": finding.get("severity"),
            "category": finding.get("category"),
            "recommendation": finding.get("recommendation")
        })

    if patch_status == "proposed":
        recommendations.append({
            "category": "patch",
            "recommendation": (
                "Review the proposed diff before applying it."
            )
        })

    elif patch_status == "applied_not_validated":
        recommendations.append({
            "category": "validation",
            "recommendation": (
                "Run the patched repository through Docker validation."
            )
        })

    elif verdict in ("failed_validation", "validation_error"):
        recommendations.append({
            "category": "validation",
            "recommendation": (
                "Inspect the test output, revise the patch if necessary, "
                "and repeat validation."
            )
        })

    # ----------------------------------------------
    # Final consolidated report
    # ----------------------------------------------

    return {
        "repository_id": repository_id,

        "status": "completed",

        "verdict": verdict,

        "verdict_message": verdict_message,

        "repository_summary": {
            "total_files": analysis.get("total_files", 0),
            "total_functions": analysis.get("total_functions", 0),
            "total_classes": analysis.get("total_classes", 0),
            "total_imports": analysis.get("total_imports", 0),
            "syntax_errors": analysis.get("syntax_errors", [])
        },

        "bug_summary": {
            "total_findings": len(findings),
            "severity_counts": severity_counts,
            "findings": findings
        },

        "test_summary": {
            "total_test_files": test_report.get(
                "total_test_files", 0
            ),
            "total_test_cases": test_report.get(
                "total_test_cases", 0
            ),
            "discovered_test_files": test_report.get(
                "test_files", []
            ),
            "original_execution": original_test_results,
            "patched_execution": validation_result
        },

        "patch_summary": {
            "status": patch_status,
            "patch_id": patch_result.get("patch_id"),
            "file": patch_result.get("file"),
            "explanation": patch_result.get("explanation"),
            "diff": patch_result.get("patch"),
            "application_status": application_result.get("status"),
            "patched_repository_path": application_result.get(
                "patched_repository_path"
            )
        },

        "recommendations": recommendations
    }
