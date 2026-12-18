# Batch item isolation and resubmit ledger shape (AWS 2026-12-08)
One malformed item does not stop the others. A ledger of terminal status lets a resubmit skip items that already succeeded. No AWS Batch.
