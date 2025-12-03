# Kiro Workflow Configuration

This directory contains the Kiro workflow configuration for the Auto Duplicate File Cleaner.

## workflow.yaml

The `workflow.yaml` file defines an automated workflow that:
- Accepts inputs for target path and execution mode
- Runs the duplicate cleaner script
- Displays generated log files

## Usage

Run the workflow using Kiro CLI or UI with the desired inputs:
- `target_path`: Directory to scan (default: "Downloads")
- `mode`: Execution mode - "dry-run", "quarantine", or "delete" (default: "quarantine")

