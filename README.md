# AWS Cost Optimizer

A read-only Python CLI for analyzing AWS spend using AWS Cost Explorer. It summarizes unblended costs by AWS service, compares total spend with an optional budget threshold, and exports CSV or JSON reports. It does not create, modify, stop, or delete AWS resources.

## Features

- Cost Explorer report grouped by AWS service
- Total unblended spend for a configurable date range
- Optional budget-threshold warning
- CSV service breakdown and raw JSON export
- Unit tests and GitHub Actions CI

## Requirements

- Python 3.10+
- AWS account with Cost Explorer enabled
- IAM identity allowed to call `ce:GetCostAndUsage`
- AWS credentials configured using an AWS-supported provider (environment, shared profile, IAM role, or workload identity)

## Install

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Configure AWS credentials

Use an existing AWS profile or an IAM role. Do not put access keys in source code or commit credential files. For a local profile, set `AWS_PROFILE` before running the CLI.

## Usage

```bash
aws-cost-optimizer --days 30
aws-cost-optimizer --start 2026-01-01 --end 2026-02-01 --budget 250
aws-cost-optimizer --days 90 --csv reports/services.csv --json reports/raw.json
```

The end date is exclusive, following the Cost Explorer API. The report currency is returned by AWS (commonly USD). Cost Explorer data can be delayed and may not represent real-time usage. The `--budget` option is a local threshold comparison; it does not create an AWS Budgets alert or notification.

## IAM permissions

The CLI only requires the read-only Cost Explorer action `ce:GetCostAndUsage`. Attach the action to the identity used to run the tool, following your organization's least-privilege policy process. The Cost Explorer API is a global service endpoint; boto3 selects its endpoint based on the configured SDK region.

## Development

```bash
python -m pytest
ruff check .
```

## Safety

This tool is read-only. It does not automatically stop instances, resize resources, change Savings Plans, purchase Reserved Instances, or apply infrastructure changes. Treat reports as decision support and verify billing data in the AWS console before taking action.
