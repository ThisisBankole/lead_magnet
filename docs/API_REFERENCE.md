# API Reference

This document describes the backend REST API endpoints.

---

## GET /health
- **Description:** Check the backend service health.
- **Request:** None
- **Response:**
  ```json
  {
    "status": "ok"
  }
  ```
- **Error Responses:** None expected.

---

## POST /calculate
- **Description:** Calculate the Client Friction Score based on user inputs.
- **Request:** JSON payload matching `FrictionRequest` schema.

### Request schema `FrictionRequest`:
```json
{
  "active_clients": "int, min 0, max 500",
  "documents_per_client": "int, min 1, max 100",
  "followup_emails_per_client": "int, min 0, max 20",
  "request_method": "string",
  "missing_doc_visibility": "string",
  "confirmation_when_received": "string",
  "email_threads_per_client": "string",
  "incorrect_files_frequency": "string",
  "status_update_requests": "string",
  "single_place_visibility": "string"
}
```

### Example request:
```json
{
  "active_clients": 30,
  "documents_per_client": 8,
  "followup_emails_per_client": 3,
  "request_method": "Email with a list",
  "missing_doc_visibility": "They reply and ask",
  "confirmation_when_received": "No",
  "email_threads_per_client": "4-5",
  "incorrect_files_frequency": "Often",
  "status_update_requests": "Often",
  "single_place_visibility": "No"
}
```

- **Response:** JSON matching `FrictionResponse` schema.

### Response schema `FrictionResponse`:
```json
{
  "result_segment": "string",            
  "result_score": "float",
  "raw_points": "integer",
  "monthly_burden": "integer",
  "baseline_burden": "integer",
  "multipliers": {"string": "float"},
  "highlights": ["string"],
  "friction_breakdown": {"string": "integer"}
}
```

### Example response:
```json
{
  "result_segment": "CRITICAL",
  "result_score": 100.0,
  "raw_points": 100,
  "monthly_burden": 167,
  "baseline_burden": 90,
  "multipliers": {
    "No confirmation": 0.15,
    "No single visibility": 0.2,
    "4-5 threads": 0.2,
    "Incorrect files Often": 0.2,
    "Status update requests Often": 0.1
  },
  "highlights": [
    "Request method: Email with a list (15 pts)",
    "Visibility: They reply and ask (18 pts)",
    "Confirmation: No (12 pts)"
  ],
  "friction_breakdown": {
    "request_method": 15,
    "missing_doc_visibility": 18,
    "confirmation_when_received": 12,
    "email_threads_per_client": 14,
    "incorrect_files_frequency": 14,
    "status_update_requests": 12,
    "single_place_visibility": 15
  }
}
```

- **Error Responses:**
  - 422 - Validation errors if input out of range/invalid
  - 500 - Server error

---

## POST /leads
- **Description:** Capture lead email and sync with ConvertKit.
- **Request:** JSON payload matching `LeadCreate` schema.

### Request schema `LeadCreate`:
```json
{
  "email": "string (valid email)",
  "first_name": "string (optional, default \"\")",
  "result_segment": "string (optional)",
  "result_score": "float (optional)",
  "result_payload": {"string": "any"} (optional)
}
```

### Example request:
```json
{
  "email": "user@example.com",
  "first_name": "Alice",
  "result_segment": "HIGH",
  "result_score": 74.0,
  "result_payload": {
    "some": "result details"
  }
}
```

- **Response:** JSON matching `LeadResponse` schema.

### Response schema `LeadResponse`:
```json
{
  "success": true,
  "error": "string or null"
}
```

### Example response:
```json
{
  "success": true,
  "error": null
}
```

- **Error Responses:**
  - 400 - Invalid email address
  - 500 - Server error

---

All requests and responses use JSON.
Errors are returned as HTTP status codes with JSON error messages where applicable.