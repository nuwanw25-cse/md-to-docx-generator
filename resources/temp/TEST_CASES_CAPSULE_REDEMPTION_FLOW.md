# Test Cases - Capsule Redemption Flow

## Flow Overview
1. **Customer Subscription Info API** - Verify customer profile and available credits
2. **Customer Subscription Points Redemption API** - Deduct credits for capsule purchase

## Prerequisites
- Valid Magento API credentials configured
- Test customer accounts with active subscriptions
- Sufficient subscription credits in test accounts
- Access to thirdparty_transaction_log table
- Email notification system configured

---

## Test Cases

| Test Case # | Test Case | Description | Execution Steps | Sample Request Body | API Call | Expected Result |
|-------------|-----------|-------------|-----------------|---------------------|----------|-----------------|
| **CR-001** | **Successful Redemption - Sufficient Credits** | Verify complete flow for redemption with adequate credits | 1. Call Subscription Info API to check credits<br>2. Verify customer has sufficient credits (e.g., 2000)<br>3. Customer selects capsules on POS (worth 500 credits)<br>4. Call Redemption API with credit amount<br>5. Verify redemption success<br>6. Verify remaining credits deducted<br>7. Check logs for both API calls | **Step 1 (Validate):**<br>```json<br>{<br>  "email": "customer@test.com",<br>  "mobile_number": "9173001234"<br>}<br>```<br>**Step 4 (Redeem):**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "uuid123_INV001"<br>}<br>``` | **API 1:** `POST /rest/V1/customer/subscription`<br>**API 3:** `POST /rest/V1/customer/wallet/transactions` | **Step 1 Response:**<br>- HTTP 200<br>- customer_id: 34<br>- plan_id: 110<br>- sub_available_credits: 2000.0<br><br>**Step 4 Response:**<br>- HTTP 200<br>- status_response: "success"<br>- transaction_id: 809<br>- amount: 500.0<br>- type: "negative"<br><br>**Logs:**<br>- 2 records created<br>- Both status = 1<br>- operation_type: VALIDATE, REDEEM<br>- Linked by transaction_reference |
| **CR-002** | **Insufficient Credits** | Verify error handling when customer lacks sufficient credits | 1. Call Subscription Info API<br>2. Verify current credits (e.g., 100)<br>3. Attempt redemption for higher amount (e.g., 500)<br>4. Verify error response<br>5. Check logs | **Step 3 (Redeem):**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "uuid456_INV002"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- HTTP 400/200<br>- status_response: "error"<br>- message: "Insufficient subscription credits"<br><br>**Logs:**<br>- REDEEM: status = 0<br>- external_error_message: "Insufficient subscription credits" |
| **CR-003** | **Redemption Without Prior Validation** | Verify redemption succeeds without calling validation API first | 1. Directly call Redemption API (skip validation)<br>2. Verify redemption processes if data is valid<br>3. Check logs | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "uuid789_INV003"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- HTTP 200<br>- status_response: "success"<br><br>**Logs:**<br>- 1 record (REDEEM only)<br>- No VALIDATE record created |
| **CR-004** | **Redemption With Email Validation** | Verify pre-validation flow when email/mobile provided | 1. Call Redemption API with email in request<br>2. System auto-validates customer first<br>3. Cross-checks customer_id and plan_id<br>4. If match, proceeds to redeem<br>5. Check logs for linked validation | **Request:**<br>```json<br>{<br>  "CustomerId": 34,<br>  "PlanId": 110,<br>  "Email": "customer@test.com",<br>  "CreditAmount": 500.0,<br>  "TransactionReference": "uuid999_INV004"<br>}<br>``` | **API 1 (auto):** `POST /rest/V1/customer/subscription`<br>**API 3:** `POST /rest/V1/customer/wallet/transactions` | **Validation Response:**<br>- customer_id: 34 (matches)<br>- plan_id: 110 (matches)<br><br>**Redemption Response:**<br>- status_response: "success"<br><br>**Logs:**<br>- 2 records linked<br>- VALIDATE log remark: "REDEEM_PRE_VALIDATION"<br>- Both logs have same transaction_reference |
| **CR-005** | **Customer ID Mismatch During Validation** | Verify error when validation returns different customer_id | 1. Call Redemption API with email<br>2. Validation returns different customer_id<br>3. Verify error and no redemption attempted<br>4. Check logs | **Request:**<br>```json<br>{<br>  "CustomerId": 34,<br>  "PlanId": 110,<br>  "Email": "different@test.com",<br>  "CreditAmount": 500.0,<br>  "TransactionReference": "uuid111_INV005"<br>}<br>``` | **API 1 (auto):** `POST /rest/V1/customer/subscription`<br>**API 3:** NOT CALLED | **Response:**<br>- IsSuccess: false<br>- Message: "Customer verification failed: Customer ID does not match"<br><br>**Logs:**<br>- 1 record (VALIDATE only)<br>- status = 1<br>- remark: "Customer ID mismatch: Expected 34, but validation returned 42 [VALIDATION_FAILED]" |
| **CR-006** | **Plan ID Mismatch During Validation** | Verify error when validation returns different plan_id | 1. Call Redemption API with email<br>2. Validation returns different plan_id<br>3. Verify error and no redemption<br>4. Check logs | **Request:**<br>```json<br>{<br>  "CustomerId": 34,<br>  "PlanId": 110,<br>  "Email": "customer@test.com",<br>  "CreditAmount": 500.0,<br>  "TransactionReference": "uuid222_INV006"<br>}<br>``` | **API 1 (auto):** `POST /rest/V1/customer/subscription`<br>**API 3:** NOT CALLED | **Response:**<br>- IsSuccess: false<br>- Message: "Plan verification failed: Plan ID does not match customer's subscription"<br><br>**Logs:**<br>- 1 record (VALIDATE only)<br>- remark: "Plan ID mismatch: Expected 110, but customer has plan 111 [PLAN_MISMATCH]" |
| **CR-007** | **Customer Has No Active Subscription** | Verify error when customer plan_id = 0 or null | 1. Call Redemption API with email of non-subscribed customer<br>2. Validation shows no active plan<br>3. Verify error and no redemption<br>4. Check logs | **Request:**<br>```json<br>{<br>  "CustomerId": 50,<br>  "PlanId": 0,<br>  "Email": "noplan@test.com",<br>  "CreditAmount": 500.0,<br>  "TransactionReference": "uuid333_INV007"<br>}<br>``` | **API 1 (auto):** `POST /rest/V1/customer/subscription` | **Response:**<br>- IsSuccess: false<br>- Message: "Customer does not have an active subscription"<br><br>**Logs:**<br>- VALIDATE: status = 1<br>- remark: "Customer does not have an active subscription [NO_ACTIVE_PLAN]" |
| **CR-008** | **Idempotency - Duplicate Transaction Reference** | Verify system prevents duplicate redemption for same transaction_reference | 1. Complete successful redemption (transaction_reference: "uuid_INV100")<br>2. Immediately retry same request (simulating network timeout retry)<br>3. Verify cached response returned<br>4. Verify no duplicate Magento API call<br>5. Check logs | **Request (repeated):**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "uuid_INV100"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- Same response as first call<br>- Credits NOT deducted again<br><br>**Logs:**<br>- Original log found by transaction_reference + invoice_number<br>- Original log remark appended: "DUPLICATE_ATTEMPT: 2025-12-10 10:30:00"<br>- No new log created<br>- Response time: ~50ms (cached) |
| **CR-009** | **Transaction Reference Splitting** | Verify transaction_reference correctly split into UUID and invoice parts | 1. Call Redemption API with format "uuid_INV001"<br>2. Check log table<br>3. Verify splitting into separate columns | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "a1b2c3d4_INV001"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Logs:**<br>- transaction_reference: "a1b2c3d4"<br>- invoice_number: "INV001"<br>- Correctly split at last underscore |
| **CR-010** | **Transaction Reference Without Underscore** | Verify handling when transaction_reference has no underscore | 1. Call Redemption API with simple invoice number<br>2. Check log splitting | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "INV001"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Logs:**<br>- transaction_reference: null/empty<br>- invoice_number: "INV001"<br>- Entire string used as invoice_number |
| **CR-011** | **Multiple Underscores in Transaction Reference** | Verify splitting at LAST underscore | 1. Call Redemption API with complex reference<br>2. Check log splitting | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "abc_def_ghi_INV001"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Logs:**<br>- transaction_reference: "abc_def_ghi"<br>- invoice_number: "INV001"<br>- Split at LAST underscore |
| **CR-012** | **Invalid Customer ID** | Verify error handling for non-existent customer_id | 1. Call Redemption API with invalid customer_id<br>2. Verify error response<br>3. Check logs | **Request:**<br>```json<br>{<br>  "customer_id": 99999,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "uuid444_INV008"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- HTTP 404/200<br>- status_response: "error"<br>- message: "Customer not found"<br><br>**Logs:**<br>- status = 0<br>- external_error_message: "Customer not found" |
| **CR-013** | **Invalid Plan ID** | Verify error handling for non-existent plan_id | 1. Call Redemption API with invalid plan_id<br>2. Verify error response<br>3. Check logs | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 99999,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "uuid555_INV009"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- status_response: "error"<br>- message: "Invalid plan"<br><br>**Logs:**<br>- status = 0<br>- external_error_message: "Invalid plan" |
| **CR-014** | **Zero Credits Redemption** | Verify validation for credits_amount = 0 | 1. Call Redemption API with credits_amount = 0<br>2. Verify validation error | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 0.0,<br>  "transaction_reference": "uuid666_INV010"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- HTTP 400<br>- Message: "VALID CREDIT AMOUNT IS REQUIRED"<br><br>**Validation Error:** Before API call |
| **CR-015** | **Negative Credits Redemption** | Verify validation for negative credits_amount | 1. Call Redemption API with negative amount<br>2. Verify validation error | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": -500.0,<br>  "transaction_reference": "uuid777_INV011"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- HTTP 400<br>- Message: "VALID CREDIT AMOUNT IS REQUIRED"<br><br>**Validation Error:** Before API call |
| **CR-016** | **Missing Transaction Reference** | Verify validation when transaction_reference is null/empty | 1. Call Redemption API without transaction_reference<br>2. Verify validation error | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": ""<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- HTTP 400<br>- Message: "TRANSACTION REFERENCE IS REQUIRED"<br><br>**Validation Error:** Before API call |
| **CR-017** | **Authentication Error - Invalid Token** | Verify handling when Magento API token is invalid | 1. Invalidate API token<br>2. Call Redemption API<br>3. Verify 401 error handling<br>4. Check error email sent | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "uuid888_INV012"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- HTTP 401<br>- message: "The consumer isn't authorized to access %resources."<br><br>**Logs:**<br>- status = 0<br>- http_response_code: 401<br><br>**Email:**<br>- Error notification sent |
| **CR-018** | **Network Timeout During Redemption** | Verify timeout handling and idempotency protection | 1. Call Redemption API<br>2. Simulate network timeout (no response)<br>3. POS retries same request<br>4. Verify idempotency prevents double deduction<br>5. Check logs | **Request (same twice):**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "uuid999_INV013"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **First Call:**<br>- Times out, but may succeed on Magento<br><br>**Second Call:**<br>- Idempotency check finds existing success<br>- Returns cached response<br><br>**Result:** Credits deducted only once |
| **CR-019** | **Transaction Log - All Fields Populated** | Verify all redemption fields logged correctly | 1. Complete successful redemption<br>2. Query thirdparty_transaction_log<br>3. Verify all fields populated | N/A | **API 3** | **Log Fields Verified:**<br>- app_type: "NESPRESSO_MAGENTO"<br>- operation_type: "REDEEM"<br>- subtype: Full job name<br>- status: 1<br>- transaction_reference: UUID part<br>- invoice_number: Invoice part<br>- request: JSON string<br>- response: JSON string<br>- external_customer_id: Magento customer_id<br>- points_redeemed: 500.0<br>- credits_amount: 500.0<br>- customer_point_balance_start: 2000.0 (from validation) |
| **CR-020** | **Error Email - Redemption Failed** | Verify error email sent when redemption fails | 1. Force redemption to fail (insufficient credits)<br>2. Verify error email sent with details<br>3. Check email content | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 5000.0,<br>  "transaction_reference": "uuid_INV014"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Email Sent:**<br>- Subject: "NESPRESSO_MAGENTO_REDEEM_SUBSCRIPTION_POINTS [FAILED] Reference: INV014_uuid"<br>- Body includes:<br>  - Timestamp<br>  - Request JSON<br>  - Response JSON with error<br>  - Invoice info<br>- Recipients: errors@eleos.com, nespresso team |
| **CR-021** | **Concurrent Redemption Attempts** | Verify handling of simultaneous redemption requests | 1. Create 2 simultaneous requests with same transaction_reference<br>2. Verify only one succeeds<br>3. Second gets cached response<br>4. Check logs | **Concurrent Requests:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 500.0,<br>  "transaction_reference": "uuid_concurrent_INV015"<br>}<br>``` | **API 3 (2 simultaneous calls)** | **Result:**<br>- First request: Processes and succeeds<br>- Second request: Gets cached response<br>- Credits deducted only once<br><br>**Logs:**<br>- Single log created<br>- Remark shows duplicate attempt |
| **CR-022** | **Large Credit Amount** | Verify handling of very large credit amounts | 1. Call Redemption API with large amount<br>2. Verify proper handling (success or insufficient credits) | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 999999.99,<br>  "transaction_reference": "uuid_large_INV016"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- If sufficient: Success<br>- If insufficient: Error message<br><br>**Verification:**<br>- Double values handled correctly<br>- No overflow errors |
| **CR-023** | **Decimal Credit Amount** | Verify handling of decimal credit amounts | 1. Call Redemption API with decimal amount<br>2. Verify precise handling | **Request:**<br>```json<br>{<br>  "customer_id": 34,<br>  "plan_id": 110,<br>  "credits_amount": 123.45,<br>  "transaction_reference": "uuid_decimal_INV017"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- Success<br>- amount: 123.45 (preserved precision)<br><br>**Logs:**<br>- credits_amount: 123.45<br>- No rounding errors |
| **CR-024** | **Mock Mode - Redemption Success** | Verify mock mode returns test data without calling Magento | 1. Enable mock mode in configuration<br>2. Call Redemption API<br>3. Verify mock success returned instantly<br>4. Check log shows MOCK_MODE | **Request:**<br>```json<br>{<br>  "customer_id": 1024,<br>  "plan_id": 2001,<br>  "credits_amount": 10.0,<br>  "transaction_reference": "MOCK_TXN_001"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- status_response: "success"<br>- transaction_id: 809<br>- Mock data returned<br><br>**Logs:**<br>- app_type: "NESPRESSO_MAGENTO_MOCK"<br>- status: 1<br>- external_param1: "MOCK_MODE" |
| **CR-025** | **Mock Mode - Insufficient Credits** | Verify mock mode can simulate failure scenarios | 1. Enable mock mode<br>2. Configure mock to return insufficient credits error<br>3. Call Redemption API<br>4. Verify mock error returned | **Request:**<br>```json<br>{<br>  "customer_id": 1024,<br>  "plan_id": 2001,<br>  "credits_amount": 99999.0,<br>  "transaction_reference": "MOCK_TXN_002"<br>}<br>``` | **API 3:** `POST /rest/V1/customer/wallet/transactions` | **Response:**<br>- status_response: "error"<br>- message: "Insufficient credits" (mock)<br><br>**Logs:**<br>- app_type: "NESPRESSO_MAGENTO_MOCK"<br>- status: 0 |

---

## Additional Verification Points

### Log Verification Checklist
For each test case, verify the following in `thirdparty_transaction_log`:
- [ ] Record created with correct `app_type` (NESPRESSO_MAGENTO)
- [ ] Correct `operation_type` (VALIDATE/REDEEM)
- [ ] `subtype` contains full job name
- [ ] `status` reflects success (1) or failure (0)
- [ ] `request` field contains complete JSON request
- [ ] `response` field contains complete JSON response
- [ ] `transaction_reference` contains UUID part only
- [ ] `invoice_number` contains invoice part only
- [ ] `credits_amount` and `points_redeemed` populated
- [ ] `customer_point_balance_start` from validation API (if validation occurred)
- [ ] For validation: `external_subscription_id` = plan_id
- [ ] For failures: `external_error_message` populated

### Idempotency Verification Checklist
For duplicate transaction tests:
- [ ] Original log found by transaction_reference + invoice_number
- [ ] Original log `status` = 1 (success)
- [ ] Original log `remark` appended with "DUPLICATE_ATTEMPT: timestamp"
- [ ] Same response returned to client
- [ ] Response time significantly faster (~50ms vs ~2000ms)
- [ ] No new Magento API call made
- [ ] Credits deducted only once

### Error Email Verification Checklist
For failure test cases:
- [ ] Email sent only when redemption fails (not validation)
- [ ] Subject contains operation type and reference
- [ ] Body contains timestamp
- [ ] Body contains complete request JSON
- [ ] Body contains complete response JSON with error
- [ ] Body contains invoice number and UUID
- [ ] Sent to correct recipients

### Validation Pre-Check Verification
For redemption with email/mobile:
- [ ] Validation API automatically called first
- [ ] Validation log created with remark "REDEEM_PRE_VALIDATION"
- [ ] Validation and redemption logs linked by transaction_reference
- [ ] customer_id and plan_id cross-checked
- [ ] Redemption only attempted if validation passes
- [ ] Clear error messages for mismatches

---

## Test Data Requirements

### Test Customers
| Customer Email | Magento customer_id | Plan ID | Available Credits |
|----------------|---------------------|---------|-------------------|
| customer@test.com | 34 | 110 | 2000.0 |
| lowcredits@test.com | 42 | 111 | 100.0 |
| noplan@test.com | 50 | 0 | 0.0 |
| different@test.com | 55 | 112 | 1500.0 |

### Test Scenarios by Credit Amount
| Credits Required | Customer Credits | Expected Result |
|-----------------|------------------|-----------------|
| 500.0 | 2000.0 | Success |
| 500.0 | 100.0 | Insufficient credits error |
| 123.45 | 2000.0 | Success (decimal) |
| 0.0 | 2000.0 | Validation error |
| -500.0 | 2000.0 | Validation error |
| 999999.99 | 2000.0 | Insufficient credits error |

### Test Transaction References
| Format | transaction_reference | invoice_number | Notes |
|--------|----------------------|----------------|-------|
| Standard | "a1b2c3d4" | "INV001" | Split from "a1b2c3d4_INV001" |
| No underscore | null/empty | "INV001" | From "INV001" |
| Multiple underscores | "abc_def_ghi" | "INV001" | From "abc_def_ghi_INV001" |

---

## Environment Setup

### Prerequisites
1. **Magento Configuration**
   - API URL configured
   - Valid API token
   - Test customers with active subscriptions
   - Test customers with varying credit balances

2. **Database**
   - `thirdparty_transaction_log` table
   - Indexes on transaction_reference, invoice_number for idempotency checks

3. **Email Configuration**
   - SMTP settings configured
   - Recipient list configured
   - Test email sending works

4. **Mock Mode**
   - Mock mode flag in configuration
   - Mock data handler with various scenarios

---

## Test Execution Notes

### Test Order
1. Run happy path tests first (CR-001, CR-003)
2. Run validation pre-check tests (CR-004 to CR-007)
3. Run idempotency tests (CR-008 to CR-011)
4. Run error validation tests (CR-012 to CR-016)
5. Run network/auth error tests (CR-017 to CR-018)
6. Run logging tests (CR-019 to CR-020)
7. Run edge case tests (CR-021 to CR-023)
8. Run mock mode tests (CR-024 to CR-025)

### Performance Testing
- **Idempotency Check Speed**: Should return cached response in <100ms
- **Normal Redemption**: Should complete in <2000ms
- **Concurrent Requests**: Should handle properly without double deduction

### Known Issues / Edge Cases
- Idempotency relies on unique transaction_reference + invoice_number combination
- Network timeouts during first call may still result in successful redemption on Magento
- Concurrent requests with same reference require database-level locking or idempotency check

### Integration Points
- POS must generate unique transaction_reference for each transaction
- transaction_reference format should be: "{UUID}_{InvoiceNumber}"
- POS should retry on timeout with SAME transaction_reference
- Email notifications are async and should not block response
