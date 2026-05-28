"""Read-only Expensify MCP server.

Wraps Expensify's Integration Server API (https://integrations.expensify.com).
All tools are read-only. Credentials come from env vars:
  EXPENSIFY_PARTNER_USER_ID
  EXPENSIFY_PARTNER_USER_SECRET
Get a pair at https://www.expensify.com/tools/integrations/
"""

import json
import os

import httpx
from mcp.server.fastmcp import FastMCP

API_URL = "https://integrations.expensify.com/Integration-Server/ExpensifyIntegrations"

mcp = FastMCP("expensify")


def _credentials() -> dict:
    user_id = os.environ.get("EXPENSIFY_PARTNER_USER_ID")
    secret = os.environ.get("EXPENSIFY_PARTNER_USER_SECRET")
    if not user_id or not secret:
        raise RuntimeError(
            "Set EXPENSIFY_PARTNER_USER_ID and EXPENSIFY_PARTNER_USER_SECRET "
            "(generate them at https://www.expensify.com/tools/integrations/)."
        )
    return {"partnerUserID": user_id, "partnerUserSecret": secret}


def _call(job: dict, template: str | None = None) -> str:
    """POST a requestJobDescription (+ optional Freemarker template) and return raw text."""
    job["credentials"] = _credentials()
    data = {"requestJobDescription": json.dumps(job)}
    if template is not None:
        data["template"] = template
    with httpx.Client(timeout=120) as client:
        resp = client.post(API_URL, data=data)
        resp.raise_for_status()
        return resp.text


# Freemarker template: emit every expense across every report as a JSON array.
_EXPENSE_TEMPLATE = """[
<#assign first = true>
<#list reports as report>
<#list report.transactionList as e>
<#if first><#assign first = false><#else>,</#if>
{"reportID":"${(report.reportID!"")?json_string}","reportName":"${(report.reportName!"")?json_string}","status":"${(report.status!"")?json_string}","submitter":"${(report.submitterEmail!"")?json_string}","merchant":"${(e.merchant!"")?json_string}","amount":${e.amount!0},"currency":"${(e.currency!"")?json_string}","category":"${(e.category!"")?json_string}","tag":"${(e.tag!"")?json_string}","created":"${(e.created!"")?json_string}","comment":"${(e.comment!"")?json_string}"}
</#list>
</#list>
]"""


@mcp.tool()
def list_policies() -> str:
    """List all Expensify workspaces/policies the credentials can access.

    Single API call, returns JSON. Good first call to verify auth works.
    """
    return _call({"type": "get", "inputSettings": {"type": "policyList"}})


@mcp.tool()
def get_policy(policy_id: str) -> str:
    """Get details for one policy: categories, tags, report fields, tax, employees.

    policy_id: a policyID from list_policies().
    """
    return _call(
        {
            "type": "get",
            "inputSettings": {
                "type": "policy",
                "fields": ["categories", "tags", "reportFields", "tax", "employees"],
                "policyIDList": [policy_id],
            },
        }
    )


@mcp.tool()
def export_report(
    start_date: str,
    end_date: str | None = None,
    report_state: str = "OPEN,SUBMITTED,APPROVED,REIMBURSED,ARCHIVED",
    policy_id: str | None = None,
) -> str:
    """Export every expense in a date range as a JSON array (2-step async job).

    start_date: earliest report date, "yyyy-mm-dd". Required.
    end_date:   latest report date, "yyyy-mm-dd". Max 1 year after start_date.
    report_state: comma-separated states to include.
    policy_id:  optional, restrict to one workspace.

    Runs the report exporter, then downloads and returns the generated file's contents.
    """
    filters: dict = {"startDate": start_date}
    if end_date:
        filters["endDate"] = end_date

    input_settings: dict = {
        "type": "combinedReportData",
        "reportState": report_state,
        "filters": filters,
    }
    if policy_id:
        input_settings["policyIDList"] = policy_id

    submit = _call(
        {
            "type": "file",
            "onReceive": {"immediateResponse": ["returnRandomFileName"]},
            "inputSettings": input_settings,
            "outputSettings": {"fileExtension": "json", "fileBasename": "export"},
        },
        template=_EXPENSE_TEMPLATE,
    ).strip()

    # On success the exporter returns the bare filename; anything with a JSON
    # responseCode is an error worth surfacing as-is.
    if submit.startswith("{"):
        return submit

    return _call(
        {"type": "download", "fileName": submit, "fileSystem": "integrationServer"}
    )


if __name__ == "__main__":
    mcp.run()
