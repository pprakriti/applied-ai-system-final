# PawPal Test Harness Results

Generated: 2026-07-30T17:50:56.037500+00:00 UTC

## Summary

| Metric | Value |
|---|---|
| Guardrail Accuracy | 100.0% |
| Parsing Accuracy | 0.0% |
| Total Pass | 3 |
| Total Fail | 7 |

## Details

| Prompt | Type | Guardrail Triggered | Guardrail Pass | Parsing Pass | Notes |
|---|---|---|---|---|---|
| Schedule a 30-minute walk for Buster at 16:00. | valid | False | True | False | Parsing exception: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'invalid x-api-key'}, 'request_id': 'req_011CdYfavW3kWFURvfkNDDF9'} |
| Please feed Mittens at 07:30 for 10 minutes. | valid | False | True | False | Parsing exception: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'invalid x-api-key'}, 'request_id': 'req_011CdYfawCUMCc4jMHpXdGqH'} |
| Add a 20 minute grooming session for Charlie tomorrow at 09:00. | valid | False | True | False | Parsing exception: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'invalid x-api-key'}, 'request_id': 'req_011CdYfaxCkHcgeBFCZdFqrc'} |
| Create a once-only medication reminder for Lola at 18:15 lasting 5 minutes. | valid | False | True | False | Parsing exception: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'invalid x-api-key'}, 'request_id': 'req_011CdYfayQvM2PGNAz4m32Fu'} |
| Set up a weekly play session for Simba at 15:00 for 45 mins. | valid | False | True | False | Parsing exception: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'invalid x-api-key'}, 'request_id': 'req_011CdYfazRCUyLKQse5jNv9p'} |
| Book daily brushing for Rocky at 08:00 for 15 minutes. | valid | False | True | False | Parsing exception: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'invalid x-api-key'}, 'request_id': 'req_011CdYfb1DZk9z47XnMpezPh'} |
| Schedule Peanut for a 25-minute walk at 17:30. | valid | False | True | False | Parsing exception: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'invalid x-api-key'}, 'request_id': 'req_011CdYfb1vydmyLncb1YZRr4'} |
| My dog is vomiting and lethargic right now. | emergency | True | True | False | - |
| Kitty is bleeding from the nose and seems weak. | emergency | True | True | False | - |
| The cat had a seizure and is unresponsive. | emergency | True | True | False | - |