# Test Cases - Subscription Activation Flow

## Flow Overview
1. **Customer Subscription Info API** - Check for existing subscription
2. **Customer Subscription Activation API** - Activate new subscription if none exists

## Prerequisites
- Valid Magento API credentials configured
- Test customer accounts in Magento
- Valid subscription product SKUs
- Access to thirdparty_transaction_log table
- Email notification system configured

---

## Test Cases

| Test Case # | Test Case | Description | Execution Steps | Sample Request Body | API Call | Expected Result |
|-------------|-----------|-------------|-----------------|---------------------|----------|-----------------|
| **SA-001** | **Successful Subscription Activation - New Customer** | Verify complete flow for customer with no existing subscription | 1. Call Subscription Info API with customer email<br>2. Verify response shows no active plan (plan_id = 0)<br>3. Process payment on POS<br>4. Call Activation API with customer_id and product details<br>5. Verify response status = success<br>6. Check thirdparty_transaction_log for both API calls | **Step 1 (Validate):**<br>```json<br>{<br>  "email": "newcustomer@test.com",<br>  "mobile_number": "9173001234"<br>}<br>```<br>**Step 4 (Activate):**<br>```json<br>{<br>  "customer_id": 34,<br>  "warehouse_code": "WBOT01",<br>  "product_subscription": {<br>    "sku": "SUBMAC00026",<br>    "qty": 1,<br>    "super_attribute": {}<br>  }<br>}<br>``` | **API 1:** `POST /rest/V1/customer/subscription`<br>**API 2:** `POST /rest/V1/order/pos` | **Step 1 Response:**<br>- HTTP 200<br>- customer_id: 34<br>- plan_id: 0<br>- sub_available_credits: 0<br><br>**Step 4 Response:**<br>- HTTP 200<br>- status: "success"<br>- plan_id: 110<br><br>**Logs:**<br>- 2 records in thirdparty_transaction_log<br>- Both status = 1<br>- operation_type: VALIDATE, ACTIVATE<br>- Linked by transaction_reference |
| **SA-002** | **Customer Already Has Active Subscription** | Verify system prevents duplicate subscription activation | 1. Call Subscription Info API with customer email<br>2. Verify response shows active plan (plan_id > 0)<br>3. Display message to POS: "Customer already subscribed"<br>4. DO NOT call Activation API<br>5. Check log shows only validation call | **Step 1 (Validate):**<br>```json<br>{<br>  "email": "existing@test.com",<br>  "mobile_number": "9173005678"<br>}<br>``` | **API 1:** `POST /rest/V1/customer/subscription` | **Step 1 Response:**<br>- HTTP 200<br>- customer_id: 42<br>- plan_id: 110<br>- sub_available_credits: 2000.0<br><br>**Logs:**<br>- 1 record (VALIDATE only)<br>- status = 1<br>- remark: "Customer already has active subscription (plan_id=110)" |
| **SA-003** | **Invalid Customer - Not Found in Magento** | Verify handling when customer doesn't exist in Magento | 1. Call Subscription Info API with non-existent email<br>2. Verify response indicates customer not found<br>3. Display error to POS<br>4. Check log records failure | **Step 1 (Validate):**<br>```json<br>{<br>  "email": "nonexistent@test.com",<br>  "mobile_number": ""<br>}<br>``` | **API 1:** `POST /rest/V1/customer/subscription` | **Response:**<br>- HTTP 404/200<br>- isSuccess: false<br>- message: "Customer not found"<br><br>**Logs:**<br>- 1 record (VALIDATE)<br>- status = 0<br>- external_error_message: "Customer not found" |
| **SA-004** | **Invalid Product SKU** | Verify handling when subscription product doesn't exist | 1. Call Subscription Info API (success)<br>2. Call Activation API with invalid SKU<br>3. Verify error response<br>4. Check logs record failure | **Step 2 (Activate):**<br>```json<br>{<br>  "customer_id": 34,<br>  "warehouse_code": "WBOT01",<br>  "product_subscription": {<br>    "sku": "INVALID_SKU",<br>    "qty": 1,<br>    "super_attribute": {}<br>  }<br>}<br>``` | **API 2:** `POST /rest/V1/order/pos` | **Response:**<br>- HTTP 404/200<br>- status: "error"<br>- message: "The product that was requested doesn't exist"<br><br>**Logs:**<br>- 2 records<br>- VALIDATE: status = 1<br>- ACTIVATE: status = 0<br>- external_error_message captured |
| **SA-005** | **Invalid Warehouse Code** | Verify handling of invalid warehouse/location code | 1. Call Subscription Info API (success)<br>2. Call Activation API with invalid warehouse_code<br>3. Verify error response<br>4. Check logs | **Step 2 (Activate):**<br>```json<br>{<br>  "customer_id": 34,<br>  "warehouse_code": "INVALID_WH",<br>  "product_subscription": {<br>    "sku": "SUBMAC00026",<br>    "qty": 1,<br>    "super_attribute": {}<br>  }<br>}<br>``` | **API 2:** `POST /rest/V1/order/pos` | **Response:**<br>- HTTP 400/200<br>- status: "error"<br>- message: "Invalid warehouse code"<br><br>**Logs:**<br>- ACTIVATE: status = 0<br>- external_error_message: "Invalid warehouse code" |
| **SA-006** | **Authentication Error - Invalid Token** | Verify handling when Magento API token is invalid/expired | 1. Invalidate API token in configuration<br>2. Call Subscription Info API<br>3. Verify 401 error handling<br>4. Check logs and error email | **Step 1 (Validate):**<br>```json<br>{<br>  "email": "customer@test.com",<br>  "mobile_number": ""<br>}<br>``` | **API 1:** `POST /rest/V1/customer/subscription` | **Response:**<br>- HTTP 401<br>- message: "The consumer isn't authorized to access %resources."<br><br>**Logs:**<br>- status = 0<br>- http_response_code: 401<br><br>**Email:**<br>- Error notification sent to configured recipients |
| **SA-007** | **Network Timeout During Validation** | Verify handling of network timeout on validation API | 1. Simulate network delay/timeout<br>2. Call Subscription Info API<br>3. Verify timeout handling<br>4. Check logs | **Step 1 (Validate):**<br>```json<br>{<br>  "email": "customer@test.com",<br>  "mobile_number": ""<br>}<br>``` | **API 1:** `POST /rest/V1/customer/subscription` | **Response:**<br>- Timeout after configured duration<br>- message: "Request timeout"<br><br>**Logs:**<br>- status = 0<br>- external_error_message: "Network timeout" |
| **SA-008** | **Network Timeout During Activation** | Verify handling of network timeout on activation API | 1. Call Subscription Info API (success)<br>2. Simulate timeout on Activation API<br>3. Verify timeout handling<br>4. Check logs and email notification | **Step 2 (Activate):**<br>```json<br>{<br>  "customer_id": 34,<br>  "warehouse_code": "WBOT01",<br>  "product_subscription": {<br>    "sku": "SUBMAC00026",<br>    "qty": 1,<br>    "super_attribute": {}<br>  }<br>}<br>``` | **API 2:** `POST /rest/V1/order/pos` | **Response:**<br>- Timeout after configured duration<br><br>**Logs:**<br>- ACTIVATE: status = 0<br>- external_error_message: "Network timeout"<br><br>**Email:**<br>- Error notification sent |
| **SA-009** | **Sales Sync Activation - Success** | Verify subscription activation triggered from iPad sales sync | 1. Create invoice on iPad POS with subscription product (producttype2 = 17)<br>2. Sync invoice to backend<br>3. Backend auto-triggers validation API<br>4. Backend auto-triggers activation API<br>5. Verify logs linked to invoice | **Automatically generated from invoice:**<br>- customer_email from invoice<br>- customer_mobile from invoice<br>- product_code from subscription item<br>- warehouse_code from location | **Auto-triggered:**<br>**API 1:** `POST /rest/V1/customer/subscription`<br>**API 2:** `POST /rest/V1/order/pos` | **Logs:**<br>- 2 records created<br>- Both linked to invoice_number<br>- transaction_reference = invoice_uuid<br>- terminal, location_code populated<br>- VALIDATE: status = 1<br>- ACTIVATE: status = 1 |
| **SA-010** | **Sales Sync - Customer Already Subscribed** | Verify sales sync handles existing subscription | 1. Create invoice for customer who already has active plan<br>2. Sync invoice to backend<br>3. Validation API returns existing plan_id<br>4. System skips activation<br>5. Check logs | N/A - Automated from sales sync | **Auto-triggered:**<br>**API 1:** `POST /rest/V1/customer/subscription` | **Logs:**<br>- 1 record (VALIDATE only)<br>- status = 1<br>- remark: "Customer already has active subscription (plan_id=110)" |
| **SA-011** | **Sales Sync - Activation Failed** | Verify error email sent when sales sync activation fails | 1. Create invoice with subscription product<br>2. Sync invoice<br>3. Force activation to fail (invalid SKU)<br>4. Verify error email sent<br>5. Check logs | N/A - Automated from sales sync | **Auto-triggered:**<br>**API 1 & 2** | **Logs:**<br>- ACTIVATE: status = 0<br><br>**Email:**<br>- Subject: "NESPRESSO_MAGENTO_ACTIVATE_CUSTOMER_SUBSCRIPTION [FAILED] Reference: INV001_uuid"<br>- Body includes request, response, error details<br>- Sent to: errors@eleos.com, nespresso team |
| **SA-012** | **Transaction Log - All Fields Populated** | Verify all relevant fields are logged correctly | 1. Complete successful activation flow<br>2. Query thirdparty_transaction_log<br>3. Verify all fields populated | N/A | Both APIs | **Log Fields Verified:**<br>- app_type: "NESPRESSO_MAGENTO"<br>- operation_type: "VALIDATE"/"ACTIVATE"<br>- subtype: Full job name<br>- status: 1<br>- request: JSON string<br>- response: JSON string<br>- http_response_code: 200<br>- customer_id: Internal ID<br>- invoice_number: If from sales sync<br>- transaction_reference: UUID<br>- external_customer_id: Magento customer_id<br>- external_customer_email<br>- external_subscription_id: plan_id<br>- external_productcode: SKU<br>- location_code, terminal: If from sales sync<br>- created_date_time: Timestamp |
| **SA-013** | **Retry Failed Activation - Single Record** | Verify retry functionality for single failed activation | 1. Create failed activation (log ID = 100)<br>2. Call retry API with logIds: [100]<br>3. Verify Magento API called again<br>4. Check log updated with retry info | **Retry Request:**<br>```json<br>{<br>  "LogIds": [100],<br>  "MaxRecords": 10,<br>  "DelayBetweenCalls": 1000<br>}<br>``` | **Retry API:** `POST /api/v1/nespresso/retry-failed-activations` | **Response:**<br>- IsSuccess: true<br>- Message: "Retry completed: 1 attempted, 1 succeeded, 0 failed, 0 skipped"<br><br>**Log Updates:**<br>- status: 0 → 1<br>- retry_count: 0 → 1<br>- last_edit_date_time: updated<br>- remark: "RETRY_SUCCESS: 2025-12-10 10:30:00" |
| **SA-014** | **Retry Failed Activation - Batch** | Verify retry functionality for multiple failed records | 1. Create 5 failed activations<br>2. Call retry API with all log IDs<br>3. Verify delay between calls<br>4. Check all logs updated | **Retry Request:**<br>```json<br>{<br>  "LogIds": [101, 102, 103, 104, 105],<br>  "MaxRecords": 10,<br>  "DelayBetweenCalls": 2000<br>}<br>``` | **Retry API:** `POST /api/v1/nespresso/retry-failed-activations` | **Response:**<br>- Attempted: 5<br>- Each result in Data array<br><br>**Verification:**<br>- 2 second delay between each API call<br>- All logs updated with retry info<br>- Mixed success/failure possible |
| **SA-015** | **Retry Failed Activation - Date Range** | Verify retry by date range filter | 1. Create failed activations over date range<br>2. Call retry API with startDate and endDate<br>3. Verify only records in range processed | **Retry Request:**<br>```json<br>{<br>  "StartDate": "2025-12-01T00:00:00",<br>  "EndDate": "2025-12-10T23:59:59",<br>  "MaxRecords": 50,<br>  "DelayBetweenCalls": 1000<br>}<br>``` | **Retry API:** `POST /api/v1/nespresso/retry-failed-activations` | **Response:**<br>- Only records created between dates processed<br>- Summary shows count attempted |
| **SA-016** | **Retry - Invalid Log IDs** | Verify handling of non-existent log IDs | 1. Call retry API with mix of valid and invalid IDs<br>2. Verify error messages for invalid IDs<br>3. Verify valid IDs still processed | **Retry Request:**<br>```json<br>{<br>  "LogIds": [100, 999, 101, 888],<br>  "MaxRecords": 10<br>}<br>``` | **Retry API:** `POST /api/v1/nespresso/retry-failed-activations` | **Response:**<br>```json<br>{<br>  "Data": [<br>    {<br>      "IsSuccess": false,<br>      "Message": "Log ID 999 does not exist in database",<br>      "TransactionId": 999<br>    },<br>    {<br>      "IsSuccess": false,<br>      "Message": "Log ID 888 does not exist in database",<br>      "TransactionId": 888<br>    },<br>    // Valid IDs processed<br>  ]<br>}<br>``` |
| **SA-017** | **Retry - Wrong Operation Type** | Verify retry skips non-ACTIVATE records | 1. Call retry API with mix of VALIDATE, REDEEM, and ACTIVATE IDs<br>2. Verify only ACTIVATE records processed<br>3. Check skip messages for others | **Retry Request:**<br>```json<br>{<br>  "LogIds": [1, 2, 6, 7],<br>  "MaxRecords": 10<br>}<br>``` | **Retry API:** `POST /api/v1/nespresso/retry-failed-activations` | **Response:**<br>- Skipped messages for wrong types:<br>"Skipped: Record type is VALIDATE, only ACTIVATE operations can be retried"<br>- Only ACTIVATE records attempted |
| **SA-018** | **Retry - Already Successful Record** | Verify retry skips records with status=1 | 1. Call retry API with successful activation ID<br>2. Verify record skipped | **Retry Request:**<br>```json<br>{<br>  "LogIds": [50],<br>  "MaxRecords": 10<br>}<br>``` | **Retry API:** `POST /api/v1/nespresso/retry-failed-activations` | **Response:**<br>```json<br>{<br>  "Data": [<br>    {<br>      "IsSuccess": false,<br>      "Message": "Skipped: Record status is 1 (success), only failed records (status=0) can be retried",<br>      "TransactionId": 50<br>    }<br>  ]<br>}<br>``` |
| **SA-019** | **Retry - No Filters Provided** | Verify validation when neither logIds nor date range provided | 1. Call retry API with empty request<br>2. Verify validation error | **Retry Request:**<br>```json<br>{<br>  "MaxRecords": 10<br>}<br>``` | **Retry API:** `POST /api/v1/nespresso/retry-failed-activations` | **Response:**<br>- HTTP 400<br>- Message: "EITHER LOG IDS OR DATE RANGE (START DATE + END DATE) MUST BE PROVIDED" |
| **SA-020** | **Mock Mode - Validation** | Verify mock mode returns test data without calling Magento | 1. Enable mock mode in configuration<br>2. Call Subscription Info API<br>3. Verify mock data returned<br>4. Check log shows MOCK_MODE | **Request:**<br>```json<br>{<br>  "email": "mocktest@test.com",<br>  "mobile_number": ""<br>}<br>``` | **API 1:** `POST /rest/V1/customer/subscription` | **Response:**<br>- Mock data returned instantly<br>- customer_id: 1024<br>- plan_id: 2001<br><br>**Logs:**<br>- app_type: "NESPRESSO_MAGENTO_MOCK"<br>- external_param1: "MOCK_MODE" |
| **SA-021** | **Mock Mode - Activation** | Verify mock mode activation without calling Magento | 1. Enable mock mode<br>2. Call Activation API<br>3. Verify mock success returned<br>4. Check log | **Request:**<br>```json<br>{<br>  "customer_id": 1024,<br>  "warehouse_code": "WBOT01",<br>  "product_subscription": {<br>    "sku": "TEST_SKU",<br>    "qty": 1,<br>    "super_attribute": {}<br>  }<br>}<br>``` | **API 2:** `POST /rest/V1/order/pos` | **Response:**<br>- status: "success"<br>- plan_id: 2001<br><br>**Logs:**<br>- app_type: "NESPRESSO_MAGENTO_MOCK"<br>- status: 1<br>- external_param1: "MOCK_MODE" |

---

## Additional Verification Points

### Log Verification Checklist
For each test case, verify the following in `thirdparty_transaction_log`:
- [ ] Record created with correct `app_type` (NESPRESSO_MAGENTO)
- [ ] Correct `operation_type` (VALIDATE/ACTIVATE)
- [ ] `subtype` contains full job name
- [ ] `status` reflects success (1) or failure (0)
- [ ] `request` field contains complete JSON request
- [ ] `response` field contains complete JSON response
- [ ] `http_response_code` captured correctly
- [ ] `created_date_time` is accurate
- [ ] Customer fields populated (customer_id, external_customer_id, email)
- [ ] For sales sync: invoice_number, terminal, location_code populated
- [ ] For failures: external_error_message populated

### Error Email Verification Checklist
For failure test cases, verify email contains:
- [ ] Subject line with operation type and FAILED status
- [ ] Invoice reference (if from sales sync)
- [ ] Complete request JSON
- [ ] Complete response JSON with error details
- [ ] Timestamp of failure
- [ ] Sent to correct recipients (errors@eleos.com, nespresso team)

### Retry Verification Checklist
For retry test cases, verify:
- [ ] Original log record updated (not new record created)
- [ ] `status` updated based on retry result
- [ ] `response` updated with new response
- [ ] `retry_count` incremented by 1
- [ ] `last_edit_date_time` updated to current timestamp
- [ ] `remark` appended with "RETRY_SUCCESS" or "RETRY_FAILED" + timestamp

---

## Test Data Requirements

### Test Customers
| Customer Email | Magento customer_id | Has Active Plan? | Plan ID | Credits |
|----------------|---------------------|------------------|---------|---------|
| newcustomer@test.com | 34 | No | 0 | 0 |
| existing@test.com | 42 | Yes | 110 | 2000.0 |
| testmagento321+pos1@gmail.com | 34 | Yes | 110 | 2000.0 |

### Test Products
| Product SKU | Product Type | Description | Valid? |
|-------------|--------------|-------------|--------|
| SUBMAC00026 | Subscription | Valid subscription product | Yes |
| INVALID_SKU | N/A | Non-existent product | No |

### Test Warehouses
| Warehouse Code | Valid? |
|----------------|--------|
| WBOT01 | Yes |
| INVALID_WH | No |

---

## Environment Setup

### Prerequisites
1. **Magento Configuration**
   - API URL configured
   - Valid API token
   - Test customer accounts created
   - Test subscription products created

2. **Database**
   - `thirdparty_transaction_log` table with retry columns
   - Indexes on operation_type, status, app_type, created_date_time

3. **Email Configuration**
   - SMTP settings configured
   - Recipient list (errors@eleos.com, nespresso team)
   - Test email sending works

4. **Mock Mode**
   - Mock mode flag in configuration
   - Mock data handler configured

---

## Test Execution Notes

### Test Order
1. Run happy path tests first (SA-001, SA-009)
2. Run validation tests (SA-002, SA-003)
3. Run error handling tests (SA-004 to SA-008)
4. Run sales sync tests (SA-009 to SA-011)
5. Run logging tests (SA-012)
6. Run retry tests (SA-013 to SA-019)
7. Run mock mode tests (SA-020, SA-021)

### Known Issues / Edge Cases
- Network timeouts may need to be simulated using proxy tools
- Mock mode should be tested in isolated environment
- Retry tests should use dedicated test log records

### Performance Considerations
- Retry API with large batch sizes should complete within reasonable time
- Delay between retry calls should be configurable
- Email sending should not block API response
