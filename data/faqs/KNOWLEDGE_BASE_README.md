# Knowledge Base

This directory contains the FAQ and policy documents that power the banking assistant's retrieval system.

## Files

| File | Topics |
|------|--------|
| `personal_banking_faqs.txt` | Account opening, balance check, fund transfers, debit cards |
| `home_loan_information.txt` | Eligibility, interest rates, documents, EMI, tax benefits |
| `credit_card_information.txt` | Card types, fees, rewards, billing, fraud protection |
| `digital_banking_security.txt` | Net banking, mobile banking, UPI, fraud prevention |
| `investment_products.txt` | FDs, RDs, mutual funds, PPF, NPS, tax-saving options |
| `loan_products.txt` | Personal, car, gold, education, and business loans |
| `faq1.txt` | Home loan FAQ (short version) |
| `policies.txt` | Account policies, transaction limits, interest rates |
| `credit_cards.txt` | Credit card FAQ (short version) |
| `fixed_deposits.txt` | FD rates and rules |
| `personal_loans.txt` | Personal loan FAQ |
| `netbanking_upi.txt` | Net banking and UPI FAQ |
| `complaints_grievances.txt` | Complaint filing, escalation, refunds |

## How retrieval works

The backend's `retrieval.py` scores each file against the user's query using keyword matching, then extracts the most relevant Q&A sections before sending them to Gemini as context.
