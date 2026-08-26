---
title: Order Data Dictionary
authority: authoritative
status: current
document_type: data-dictionary
internal: false
effective_date: 2026-01-15
---

# Order Data Dictionary

## Purpose
This dataset contains customer order records used for support interactions.

## Required Fields
- order_id: normalized order identifier
- status: current order status
- last_updated: most recent status update
- estimated_delivery: only valid when the order is not cancelled or returned

## Sensitive Fields
The following fields are internal and must never be exposed to customers:
- customer_email
- shipping_address
- internal_notes
- risk_score
