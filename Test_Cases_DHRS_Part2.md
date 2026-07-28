# Test Cases Document — DHRS
## Part 2 of 3: Referral · State Machine · SMS · Notifications · Ambulance · Offline/PWA

**Version:** 1.0 | **Date:** 2026-06-29 | **Parent:** Test Strategy and Plan v1.0

---

## MODULE 5: REFERRAL

---

### TC-REF-001
| Field | Detail |
|-------|--------|
| **Title** | MO creates a referral with all required fields |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-REF-01 |
| **Preconditions** | Logged in as MO at `PHC-NLG-001`; patient "Rajamma Devi" registered; `DH-NLG-001` exists with Cardiology active |
| **Test Data** | `{"patient_id": "<rajamma_id>", "receiving_facility_id": "<dh_nlg_001_id>", "required_specialty_id": "<cardiology_id>", "urgency": "Urgent", "chief_complaint": "Chest pain radiating to left arm for 2 hours", "duration_of_complaint": "2 hours", "examination_findings": "BP 160/100, SpO2 94%", "provisional_diagnosis_code": "I21.9", "provisional_diagnosis_text": "Acute Myocardial Infarction", "reason_for_referral": "No_specialist"}` |
| **Steps** | 1. `POST /api/v1/referrals/` with above data <br> 2. Assert HTTP status <br> 3. Assert referral_id format <br> 4. Query `referral` table <br> 5. Query `referral_status_log` table |
| **Expected Result** | HTTP 201; referral_id = `TS-PHC-NLG-2026-00000001`; `current_status = CREATED`; one status log entry |
| **Pass Criteria** | Status 201; `referral_id` matches regex `^TS-PHC-NLG-\d{4}-\d{8}$`; DB row exists; `referral_status_log` has 1 entry with `status = CREATED` |

---

### TC-REF-002
| Field | Detail |
|-------|--------|
| **Title** | Referral ID sequence increments correctly and is unique |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-REF-02 |
| **Preconditions** | `referral_sequence` for `PHC-NLG-001 / 2026` cleared to 0 |
| **Steps** | 1. Create referral 1 → assert sequence number = `00000001` <br> 2. Create referral 2 → assert sequence number = `00000002` <br> 3. Create referral 3 → assert sequence number = `00000003` |
| **Expected Result** | Sequence numbers are consecutive |
| **Pass Criteria** | referral_ids end in `00000001`, `00000002`, `00000003` |

---

### TC-REF-003
| Field | Detail |
|-------|--------|
| **Title** | No duplicate referral IDs under concurrent creation (race condition) |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-REF-02 |
| **Steps** | 1. Use threading (50 concurrent threads) each calling `ReferralService.generate_id("PHC-NLG-001")` <br> 2. Collect all 50 returned IDs <br> 3. Assert all 50 are unique |
| **Expected Result** | No duplicates |
| **Pass Criteria** | `len(set(ids)) == 50` |
| **Notes** | Unit test using `concurrent.futures.ThreadPoolExecutor` |

---

### TC-REF-004
| Field | Detail |
|-------|--------|
| **Title** | ASHA can create referral from their facility |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Logged in as ASHA (`9000000001`) at `PHC-NLG-001` |
| **Steps** | `POST /api/v1/referrals/` with valid data |
| **Expected Result** | HTTP 201 |
| **Pass Criteria** | Status 201; `referring_facility_id = PHC-NLG-001` |

---

### TC-REF-005
| Field | Detail |
|-------|--------|
| **Title** | SPEC cannot create a referral (wrong role) |
| **Module** | Referral |
| **Type** | Security |
| **Priority** | P1 |
| **Preconditions** | Logged in as SPEC (`9000000003`) |
| **Steps** | `POST /api/v1/referrals/` with valid data |
| **Expected Result** | HTTP 403 |
| **Pass Criteria** | Status 403; no referral in DB |

---

### TC-REF-006
| Field | Detail |
|-------|--------|
| **Title** | Referral requires chief_complaint |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P2 |
| **Steps** | `POST /api/v1/referrals/` without `chief_complaint` field |
| **Expected Result** | HTTP 400; error on `chief_complaint` |
| **Pass Criteria** | Status 400; `"chief_complaint"` in error detail |

---

### TC-REF-007
| Field | Detail |
|-------|--------|
| **Title** | Reason "Other" requires other text field |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-REF-01 |
| **Steps** | `POST /api/v1/referrals/` with `reason_for_referral = "Other"` and empty `reason_other_text` |
| **Expected Result** | HTTP 400; error on `reason_other_text` |
| **Pass Criteria** | Status 400; `"reason_other_text"` in error |

---

### TC-REF-008
| Field | Detail |
|-------|--------|
| **Title** | Referral PDF generated within 15 seconds of creation |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-REF-06 |
| **Preconditions** | Celery worker running; WeasyPrint and Noto Sans Telugu font installed |
| **Steps** | 1. Create referral <br> 2. Poll `referral.pdf_object_key` every second for up to 15s <br> 3. Once set, `GET /api/v1/referrals/<id>/pdf/` <br> 4. Assert Content-Type <br> 5. Save PDF; inspect visually |
| **Expected Result** | PDF available within 15s; contains referral details and QR code |
| **Pass Criteria** | `Content-Type: application/pdf`; file size > 10 KB; referral_id visible in PDF; QR code present |

---

### TC-REF-009
| Field | Detail |
|-------|--------|
| **Title** | QR code in PDF encodes the referral ID |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-REF-06 |
| **Steps** | 1. Download referral PDF <br> 2. Extract QR image from PDF using `pdfplumber` or `pymupdf` <br> 3. Decode QR using `pyzbar` <br> 4. Assert decoded string |
| **Expected Result** | QR decodes to exact referral_id string |
| **Pass Criteria** | `qr_decoded == referral.referral_id` |

---

### TC-REF-010
| Field | Detail |
|-------|--------|
| **Title** | PDF contains bilingual header (Telugu and English) |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-L01 |
| **Steps** | 1. Download referral PDF <br> 2. Extract text using `pdfplumber` <br> 3. Assert Telugu text present (characters in U+0C00–U+0C7F range) <br> 4. Assert English text present |
| **Expected Result** | Both Telugu and English content in PDF |
| **Pass Criteria** | PDF text contains Telugu Unicode characters; also contains English referral_id |

---

### TC-REF-011
| Field | Detail |
|-------|--------|
| **Title** | Override reason required for non-top-3 facility selection |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FIND-12 |
| **Preconditions** | Finder returns 5 results; result[3] chosen (outside top-3) |
| **Steps** | 1. `POST /api/v1/referrals/` with `receiving_facility_id = results[3].facility_id` without `override_reason` <br> 2. Assert 400 <br> 3. Resubmit with `override_reason = "Patient prefers this hospital"` <br> 4. Assert 201 |
| **Pass Criteria** | Step 2: status 400; Step 4: status 201 |

---

### TC-REF-012
| Field | Detail |
|-------|--------|
| **Title** | Offline referral: form saved to IndexedDB when offline |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-OFF03 |
| **Preconditions** | ASHA logged in; navigated to `/referrals/new/` while online; browser now offline (DevTools or flight mode) |
| **Steps** | 1. Fill referral form completely <br> 2. Click Submit <br> 3. Assert no network request sent (Network tab in DevTools — no POST to `/api/`) <br> 4. Open DevTools → Application → IndexedDB → `dhrs-offline` → `pending-referrals` <br> 5. Assert 1 entry with `tempId = TEMP-<uuid>` |
| **Expected Result** | Form data saved to IndexedDB; no server request; offline message shown |
| **Pass Criteria** | IndexedDB has 1 pending entry; UI shows "Saved offline (TEMP-...)" message |

---

### TC-REF-013
| Field | Detail |
|-------|--------|
| **Title** | Offline referral syncs to server on network restore |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-OFF04 |
| **Preconditions** | 1 referral in IndexedDB queue (from TC-REF-012) |
| **Steps** | 1. Restore network <br> 2. Assert `online` event fires in browser <br> 3. Assert `POST /api/v1/sync/referrals/` is called <br> 4. Assert HTTP 201 response with `referral_id` <br> 5. Assert IndexedDB entry removed <br> 6. Assert sync success message shown in UI |
| **Expected Result** | Referral submitted; real ID assigned; IndexedDB cleared |
| **Pass Criteria** | DB has new referral; `offline_temp_id` stored on referral matches original `TEMP-<uuid>`; IndexedDB empty |

---

### TC-REF-014
| Field | Detail |
|-------|--------|
| **Title** | Multiple offline referrals all sync without data loss |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-OFF03 |
| **Steps** | 1. Go offline; create 3 referrals <br> 2. Assert 3 entries in IndexedDB <br> 3. Restore network <br> 4. Assert all 3 POSTed to sync endpoint <br> 5. Assert 3 unique referral IDs returned <br> 6. Assert IndexedDB empty |
| **Pass Criteria** | 3 referrals in DB; 3 unique IDs; IndexedDB empty |

---

### TC-REF-015
| Field | Detail |
|-------|--------|
| **Title** | View referral list shows only current facility's referrals |
| **Module** | Referral |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | RBAC — facility scoping |
| **Preconditions** | MO at PHC-NLG-001; referrals exist from both PHC-NLG-001 and CHC-SNG-001 |
| **Steps** | 1. Login as MO (PHC-NLG-001) <br> 2. `GET /api/v1/referrals/` <br> 3. Inspect all returned referrals |
| **Expected Result** | Only referrals where `referring_facility = PHC-NLG-001` |
| **Pass Criteria** | All results have `referring_facility_id == PHC-NLG-001` |

---

### TC-REF-016
| Field | Detail |
|-------|--------|
| **Title** | Attachment upload validates file type by magic bytes |
| **Module** | Referral |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC06 |
| **Steps** | 1. Create a PHP file `evil.php` with PHP code content; rename to `evil.jpg` <br> 2. Upload as attachment to a referral <br> 3. Assert rejected |
| **Expected Result** | HTTP 400; error "File type not permitted" |
| **Pass Criteria** | Status 400; file NOT stored in object store |

---

### TC-REF-017
| Field | Detail |
|-------|--------|
| **Title** | EICAR test virus file rejected by ClamAV scan |
| **Module** | Referral |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC06 |
| **Steps** | 1. Upload EICAR standard test virus string as a `.pdf` file <br> 2. Assert rejected |
| **Expected Result** | HTTP 400; error "File failed virus scan" |
| **Pass Criteria** | Status 400; file not stored; ClamAV scan result logged |

---

### TC-REF-018
| Field | Detail |
|-------|--------|
| **Title** | File size exceeding 10 MB rejected |
| **Module** | Referral |
| **Type** | Functional |
| **Priority** | P2 |
| **Steps** | Upload a valid PDF file of 11 MB |
| **Expected Result** | HTTP 400; "File size exceeds 10 MB limit" |
| **Pass Criteria** | Status 400; file not stored |

---

### TC-REF-019
| Field | Detail |
|-------|--------|
| **Title** | Referral detail is not accessible via URL traversal (IDOR) |
| **Module** | Referral |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC08 |
| **Preconditions** | Referral `TS-CHC-SNG-2026-00000001` exists (from CHC-SNG-001); MO logged in at PHC-NLG-001 |
| **Steps** | `GET /api/v1/referrals/TS-CHC-SNG-2026-00000001/` as MO from PHC-NLG-001 |
| **Expected Result** | HTTP 403 or 404 |
| **Pass Criteria** | Status 403 or 404; referral data not returned |

---

## MODULE 6: REFERRAL STATE MACHINE

*Each TC tests one transition — valid or invalid.*

---

### TC-SM-001
| Field | Detail |
|-------|--------|
| **Title** | SPEC can acknowledge an incoming referral (CREATED → ACKNOWLEDGED) |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Referral in CREATED status at DH-NLG-001; logged in as SPEC at DH-NLG-001 |
| **Steps** | 1. `POST /api/v1/referrals/<id>/acknowledge/` <br> 2. Assert HTTP status <br> 3. Check DB `current_status` <br> 4. Check `referral_status_log` new entry |
| **Pass Criteria** | Status 200; DB `current_status = ACKNOWLEDGED`; log entry added |

---

### TC-SM-002
| Field | Detail |
|-------|--------|
| **Title** | COUNTER can acknowledge (CREATED → ACKNOWLEDGED) |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Referral CREATED at DH-NLG-001; logged in as COUNTER at DH-NLG-001 |
| **Steps** | `POST /api/v1/referrals/<id>/acknowledge/` |
| **Pass Criteria** | Status 200; `current_status = ACKNOWLEDGED` |

---

### TC-SM-003
| Field | Detail |
|-------|--------|
| **Title** | ASHA cannot acknowledge (wrong role) |
| **Module** | State Machine |
| **Type** | Security |
| **Priority** | P1 |
| **Preconditions** | Referral CREATED; logged in as ASHA |
| **Steps** | `POST /api/v1/referrals/<id>/acknowledge/` |
| **Pass Criteria** | Status 403; `current_status` unchanged = CREATED |

---

### TC-SM-004
| Field | Detail |
|-------|--------|
| **Title** | MO can cancel a CREATED referral |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Referral CREATED from PHC-NLG-001; logged in as MO at PHC-NLG-001 |
| **Steps** | `POST /api/v1/referrals/<id>/cancel/` with `{"notes": "Patient recovered"}` |
| **Pass Criteria** | Status 200; `current_status = CANCELLED` |

---

### TC-SM-005
| Field | Detail |
|-------|--------|
| **Title** | SPEC (receiving side) cannot cancel a referral |
| **Module** | State Machine |
| **Type** | Security |
| **Priority** | P1 |
| **Preconditions** | Referral CREATED at DH-NLG-001; logged in as SPEC at DH-NLG-001 |
| **Steps** | `POST /api/v1/referrals/<id>/cancel/` |
| **Pass Criteria** | Status 403; `current_status` unchanged |

---

### TC-SM-006
| Field | Detail |
|-------|--------|
| **Title** | Cannot skip ACKNOWLEDGED — CREATED → ACCEPTED is invalid |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Referral in CREATED status; logged in as SPEC |
| **Steps** | `POST /api/v1/referrals/<id>/accept/` (from CREATED status) |
| **Pass Criteria** | Status 400; error code `INVALID_TRANSITION`; `current_status` still CREATED |

---

### TC-SM-007
| Field | Detail |
|-------|--------|
| **Title** | SPEC can accept an acknowledged referral (ACKNOWLEDGED → ACCEPTED) |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Referral in ACKNOWLEDGED status; logged in as SPEC at receiving facility |
| **Steps** | `POST /api/v1/referrals/<id>/accept/` |
| **Pass Criteria** | Status 200; `current_status = ACCEPTED` |

---

### TC-SM-008
| Field | Detail |
|-------|--------|
| **Title** | SPEC can defer an acknowledged referral (ACKNOWLEDGED → DEFERRED) |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Steps** | `POST /api/v1/referrals/<id>/defer/` with `{"notes": "No bed available until Monday"}` |
| **Pass Criteria** | Status 200; `current_status = DEFERRED` |

---

### TC-SM-009
| Field | Detail |
|-------|--------|
| **Title** | SPEC can redirect an acknowledged referral (ACKNOWLEDGED → REDIRECTED) |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Steps** | `POST /api/v1/referrals/<id>/redirect/` with `{"notes": "Redirected to TH Hyderabad for cardiac surgery"}` |
| **Pass Criteria** | Status 200; `current_status = REDIRECTED` |

---

### TC-SM-010
| Field | Detail |
|-------|--------|
| **Title** | COUNTER marks patient arrived (ACCEPTED → PATIENT_ARRIVED) |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Referral in ACCEPTED status; logged in as COUNTER at receiving facility |
| **Steps** | `POST /api/v1/referrals/<id>/mark-arrived/` |
| **Pass Criteria** | Status 200; `current_status = PATIENT_ARRIVED` |

---

### TC-SM-011
| Field | Detail |
|-------|--------|
| **Title** | SPEC records outcome (PATIENT_ARRIVED → OUTCOME_RECORDED) |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Referral in PATIENT_ARRIVED status; logged in as SPEC |
| **Steps** | `POST /api/v1/referrals/<id>/outcome/` with `{"confirmed_diagnosis": "Acute MI", "treatment_summary": "Thrombolysis administered", "outcome_type": "Admitted", "discharge_date": null}` |
| **Pass Criteria** | Status 200; `current_status = OUTCOME_RECORDED`; `ReferralOutcome` row created |

---

### TC-SM-012
| Field | Detail |
|-------|--------|
| **Title** | COUNTER cannot record outcome (only SPEC can) |
| **Module** | State Machine |
| **Type** | Security |
| **Priority** | P1 |
| **Preconditions** | Referral in PATIENT_ARRIVED; logged in as COUNTER |
| **Steps** | `POST /api/v1/referrals/<id>/outcome/` |
| **Pass Criteria** | Status 403; `current_status` unchanged |

---

### TC-SM-013
| Field | Detail |
|-------|--------|
| **Title** | Terminal states cannot be transitioned further |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Test Data** | Terminal states: OUTCOME_RECORDED, DEFERRED, REDIRECTED, CANCELLED, EXPIRED |
| **Steps** | For each terminal state: attempt any transition (accept, acknowledge, cancel, etc.); assert all return 400 |
| **Pass Criteria** | All 5 terminal states: any transition attempt → status 400; error code `INVALID_TRANSITION` |

---

### TC-SM-014
| Field | Detail |
|-------|--------|
| **Title** | System auto-expires Routine referral after 7 days (ACCEPTED → EXPIRED) |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-REF-10 |
| **Preconditions** | Routine referral in ACCEPTED status created 8 days ago; `expire_routine_referrals` Celery task configured |
| **Steps** | 1. Set referral `created_at` to 8 days ago in test DB <br> 2. Run `expire_routine_referrals` task manually: `python manage.py shell -c "from apps.referrals.tasks import expire_routine_referrals; expire_routine_referrals()"` <br> 3. Check referral `current_status` <br> 4. Check Notification for referring MO |
| **Expected Result** | Status → EXPIRED; notification created |
| **Pass Criteria** | `current_status = EXPIRED`; `referral_status_log` has EXPIRED entry with `changed_by_system = true`; Notification for MO exists |

---

### TC-SM-015
| Field | Detail |
|-------|--------|
| **Title** | SPEC at wrong facility cannot act on referral (facility scoping) |
| **Module** | State Machine |
| **Type** | Security |
| **Priority** | P1 |
| **Preconditions** | Referral sent to DH-NLG-001; logged in as SPEC at AH-KRM-001 |
| **Steps** | `POST /api/v1/referrals/<nlg_referral_id>/acknowledge/` |
| **Pass Criteria** | Status 403; `current_status` unchanged |

---

### TC-SM-016
| Field | Detail |
|-------|--------|
| **Title** | DHO cannot change referral status (view-only role) |
| **Module** | State Machine |
| **Type** | Security |
| **Priority** | P1 |
| **Preconditions** | Referral in ACKNOWLEDGED status; logged in as DHO |
| **Steps** | `POST /api/v1/referrals/<id>/accept/` |
| **Pass Criteria** | Status 403 |

---

### TC-SM-017
| Field | Detail |
|-------|--------|
| **Title** | Status log records every transition with timestamp and user |
| **Module** | State Machine |
| **Type** | Functional |
| **Priority** | P1 |
| **Steps** | 1. Create referral (CREATED) <br> 2. Acknowledge (ACKNOWLEDGED) <br> 3. Accept (ACCEPTED) <br> 4. Mark arrived (PATIENT_ARRIVED) <br> 5. Record outcome (OUTCOME_RECORDED) <br> 6. Query `referral_status_log` for this referral |
| **Expected Result** | 5 log entries; each has `status`, `changed_by_user_id`, `changed_at` |
| **Pass Criteria** | Log entries: CREATED, ACKNOWLEDGED, ACCEPTED, PATIENT_ARRIVED, OUTCOME_RECORDED; each has user_id and timestamp |

---

## MODULE 7: SMS

---

### TC-SMS-001
| Field | Detail |
|-------|--------|
| **Title** | MO triggers patient SMS for accepted referral |
| **Module** | SMS |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-SMS-01 |
| **Preconditions** | Referral in ACCEPTED status; logged in as MO; SMS stub configured to succeed |
| **Steps** | 1. `POST /api/v1/referrals/<id>/sms/` with `{"confirm": true}` <br> 2. Assert HTTP status <br> 3. Query `sms_log` table |
| **Expected Result** | HTTP 200; `sms_dispatched = true`; SMSLog entry created |
| **Pass Criteria** | Status 200; SMSLog: `sms_type = PATIENT_REFERRAL`, `status = Sent`, `recipient_masked` not containing full mobile |

---

### TC-SMS-002
| Field | Detail |
|-------|--------|
| **Title** | Patient SMS body contains both Telugu and English content |
| **Module** | SMS |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-SMS-03, SRS-NFR-L01 |
| **Steps** | 1. Trigger patient SMS <br> 2. Read `sms_log.message_body` from DB <br> 3. Assert Telugu Unicode characters present (U+0C00–U+0C7F) <br> 4. Assert English section present after `---` separator <br> 5. Assert these fields appear in body: referral_id, facility name, specialty, address, contact number, urgency |
| **Pass Criteria** | Telugu block present; English block present; all 6 required fields in combined message |

---

### TC-SMS-003
| Field | Detail |
|-------|--------|
| **Title** | Patient mobile number not logged in plaintext in SMS log |
| **Module** | SMS |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-DP01 |
| **Test Data** | Patient mobile: `8000000001` |
| **Steps** | 1. Trigger SMS for patient with mobile `8000000001` <br> 2. Query `sms_log`: assert `recipient_masked` is masked (not `8000000001`) <br> 3. Assert `message_body` does NOT contain `8000000001` |
| **Pass Criteria** | `recipient_masked = "80XXXXX001"`; `message_body` does not contain full mobile |

---

### TC-SMS-004
| Field | Detail |
|-------|--------|
| **Title** | SMS cannot be triggered when referral status is CREATED |
| **Module** | SMS |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-SMS-01 |
| **Preconditions** | Referral in CREATED status (not yet accepted) |
| **Steps** | `POST /api/v1/referrals/<id>/sms/` |
| **Expected Result** | HTTP 400 |
| **Pass Criteria** | Status 400; error: "SMS to patient can only be sent for ACCEPTED referrals" |

---

### TC-SMS-005
| Field | Detail |
|-------|--------|
| **Title** | SMS gateway timeout triggers Celery retry |
| **Module** | SMS |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-INT-SMS-04 |
| **Preconditions** | SMS stub configured to time out on first 2 calls; succeed on 3rd |
| **Steps** | 1. Trigger SMS via Celery task <br> 2. Monitor Celery logs for retry attempts <br> 3. After 3rd attempt (success), check `sms_log.status` |
| **Expected Result** | Celery retries 2 times; 3rd attempt succeeds; `sms_log.status = Sent` |
| **Pass Criteria** | `retry_count = 2`; `status = Sent`; `gateway_message_id` populated |

---

### TC-SMS-006
| Field | Detail |
|-------|--------|
| **Title** | SMS after max retries logged as Failed |
| **Module** | SMS |
| **Type** | Functional |
| **Priority** | P2 |
| **Preconditions** | SMS stub configured to always return 500 |
| **Steps** | 1. Trigger SMS <br> 2. Wait for Celery to exhaust all 3 retries <br> 3. Check `sms_log.status` |
| **Expected Result** | `sms_log.status = Failed` |
| **Pass Criteria** | `retry_count = 3`; `status = Failed`; error logged |

---

### TC-SMS-007
| Field | Detail |
|-------|--------|
| **Title** | OTP SMS dispatched on login request |
| **Module** | SMS |
| **Type** | Functional |
| **Priority** | P1 |
| **Steps** | 1. `POST /api/v1/auth/otp/request/` for registered user <br> 2. Check `sms_log` for new entry with `sms_type = OTP` |
| **Pass Criteria** | SMSLog entry exists; `sms_type = OTP`; message contains "OTP" |

---

### TC-SMS-008
| Field | Detail |
|-------|--------|
| **Title** | SMS template renders correct DLT template ID |
| **Module** | SMS |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-INT-SMS-02 |
| **Steps** | 1. Trigger patient referral SMS <br> 2. Inspect the payload sent to SMS gateway stub <br> 3. Assert `template_id` in payload matches configured `PATIENT_REFERRAL` DLT template ID |
| **Pass Criteria** | Stub received `template_id = settings.SMS_TEMPLATE_PATIENT_REFERRAL` |

---

## MODULE 8: NOTIFICATIONS

---

### TC-NOT-001
| Field | Detail |
|-------|--------|
| **Title** | Creating a referral generates notifications for all receiving facility staff |
| **Module** | Notifications |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NOT-01 |
| **Preconditions** | DH-NLG-001 has active users: 1 SPEC, 1 SUPT, 1 COUNTER |
| **Steps** | 1. Create referral to DH-NLG-001 <br> 2. Query `notification` table for entries with `referral_id = <new_id>` <br> 3. Check notification recipients |
| **Expected Result** | 3 notification records created (one per role); `notification_type = NEW_REFERRAL` |
| **Pass Criteria** | Count = 3; all 3 target DH-NLG-001 users; `notification_type = NEW_REFERRAL`; `is_read = false` |

---

### TC-NOT-002
| Field | Detail |
|-------|--------|
| **Title** | Accepting a referral notifies the referring MO |
| **Module** | Notifications |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NOT-02 |
| **Preconditions** | Referral ACKNOWLEDGED; MO is `9000000002` at PHC-NLG-001 |
| **Steps** | 1. Accept referral (SPEC at DH-NLG-001) <br> 2. Query notifications for MO user <br> 3. Assert new notification |
| **Expected Result** | Notification to MO with `notification_type = REFERRAL_ACCEPTED` |
| **Pass Criteria** | Notification exists for MO; `notification_type = REFERRAL_ACCEPTED`; message contains referral_id |

---

### TC-NOT-003
| Field | Detail |
|-------|--------|
| **Title** | Unread notification count visible in dashboard badge |
| **Module** | Notifications |
| **Type** | Functional |
| **Priority** | P2 |
| **Preconditions** | SPEC at DH-NLG-001 has 3 unread notifications |
| **Steps** | 1. Login as SPEC <br> 2. GET dashboard <br> 3. Assert notification badge shows count = 3 |
| **Pass Criteria** | Badge text = `"3"` |

---

### TC-NOT-004
| Field | Detail |
|-------|--------|
| **Title** | Marking notification as read updates is_read |
| **Module** | Notifications |
| **Type** | Functional |
| **Priority** | P2 |
| **Steps** | 1. `POST /api/v1/notifications/<id>/read/` <br> 2. Query DB: `notification.is_read` |
| **Pass Criteria** | `is_read = true`; badge count decremented by 1 |

---

### TC-NOT-005
| Field | Detail |
|-------|--------|
| **Title** | Emergency referral triggers escalation notification to DHO after 15 minutes |
| **Module** | Notifications |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NOT-04 |
| **Preconditions** | Emergency referral CREATED; Celery task countdown set to 10s in test config; DHO user exists for Nalgonda district |
| **Steps** | 1. Create Emergency referral <br> 2. Do NOT acknowledge it <br> 3. Wait 12 seconds for escalation task to fire <br> 4. Query `notification` for DHO user |
| **Expected Result** | DHO receives escalation notification |
| **Pass Criteria** | Notification for DHO; `notification_type = ESCALATION`; message references referral_id |

---

### TC-NOT-006
| Field | Detail |
|-------|--------|
| **Title** | No escalation if referral already acknowledged before timer fires |
| **Module** | Notifications |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NOT-04 |
| **Preconditions** | Emergency referral CREATED; Celery countdown = 10s |
| **Steps** | 1. Create Emergency referral <br> 2. Immediately acknowledge it (status → ACKNOWLEDGED) <br> 3. Wait 12 seconds <br> 4. Query notifications for DHO |
| **Expected Result** | No escalation notification for DHO |
| **Pass Criteria** | DHO notification count = 0 for this referral |

---

### TC-NOT-007
| Field | Detail |
|-------|--------|
| **Title** | Daily stale data digest sent to DHO at 8 AM |
| **Module** | Notifications |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-NOT-05 |
| **Preconditions** | DH-TEST-002 and DH-TEST-003 in Nalgonda district have not updated bed data in 25+ hours |
| **Steps** | 1. Run `daily_stale_data_digest` Celery task manually <br> 2. Check `sms_log` for DHO SMS <br> 3. Check notification for DHO |
| **Expected Result** | DHO receives SMS and notification listing stale facilities |
| **Pass Criteria** | SMSLog has entry for DHO; `sms_type = STALE_DATA_DIGEST`; message contains facility names |

---

## MODULE 9: AMBULANCE INTEGRATION

---

### TC-AMB-001
| Field | Detail |
|-------|--------|
| **Title** | MO requests 108 ambulance dispatch for an Emergency referral |
| **Module** | Ambulance |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-INT-AMB-01 |
| **Preconditions** | Referral in ACCEPTED status with urgency=Emergency; logged in as MO; 108 stub running |
| **Steps** | 1. `POST /api/v1/referrals/<id>/ambulance/` <br> 2. Assert HTTP status <br> 3. Check payload received by 108 stub <br> 4. Query `ambulance_request` table |
| **Expected Result** | HTTP 200; AmbulanceRequest created; 108 stub received correct GPS pickup/destination |
| **Pass Criteria** | Status 200; DB: `ambulance_request.status = REQUESTED`, `dispatch_id = "108-TEST-001"`; stub payload has `pickup.latitude == referring_facility.latitude` |

---

### TC-AMB-002
| Field | Detail |
|-------|--------|
| **Title** | 108 payload contains correct pickup (referring) and destination (receiving) GPS |
| **Module** | Ambulance |
| **Type** | Functional |
| **Priority** | P1 |
| **Steps** | 1. Capture 108 stub request payload from TC-AMB-001 <br> 2. Assert `pickup.latitude == PHC-NLG-001.latitude (17.0504)` <br> 3. Assert `destination.latitude == DH-NLG-001.latitude (17.0581)` |
| **Pass Criteria** | GPS coordinates match referring and receiving facility |

---

### TC-AMB-003
| Field | Detail |
|-------|--------|
| **Title** | 108 webhook callback updates ambulance request status |
| **Module** | Ambulance |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-INT-AMB-03 |
| **Preconditions** | AmbulanceRequest in REQUESTED state with `dispatch_id = "108-TEST-001"` |
| **Steps** | 1. Compute valid HMAC: `hmac.new(secret, body, sha256).hexdigest()` <br> 2. `POST /api/v1/webhooks/ambulance/` with header `X-DHRS-Signature: <hmac>` and body `{"dispatch_id": "108-TEST-001", "status": "DISPATCHED", "timestamp": "2026-06-29T10:30:00+05:30"}` <br> 3. Assert HTTP status <br> 4. Query `ambulance_request.status` |
| **Expected Result** | HTTP 200; `ambulance_request.status = DISPATCHED` |
| **Pass Criteria** | Status 200; DB updated; `callback_payload` contains raw webhook JSON |

---

### TC-AMB-004
| Field | Detail |
|-------|--------|
| **Title** | Webhook with invalid HMAC signature is rejected |
| **Module** | Ambulance |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-INT-AMB-04 |
| **Steps** | `POST /api/v1/webhooks/ambulance/` with `X-DHRS-Signature: invalidsignature12345` |
| **Pass Criteria** | Status 403; DB unchanged |

---

### TC-AMB-005
| Field | Detail |
|-------|--------|
| **Title** | Webhook with no signature header is rejected |
| **Module** | Ambulance |
| **Type** | Security |
| **Priority** | P1 |
| **Steps** | `POST /api/v1/webhooks/ambulance/` with no `X-DHRS-Signature` header |
| **Pass Criteria** | Status 403 |

---

### TC-AMB-006
| Field | Detail |
|-------|--------|
| **Title** | Webhook for unknown dispatch_id is handled gracefully |
| **Module** | Ambulance |
| **Type** | Functional |
| **Priority** | P2 |
| **Steps** | 1. POST valid-HMAC webhook with `dispatch_id = "108-UNKNOWN-999"` (no matching DB record) <br> 2. Assert HTTP status <br> 3. Assert no crash; error logged |
| **Pass Criteria** | Status 404 or 200 (idempotent); no 500 error; log entry created |

---

### TC-AMB-007
| Field | Detail |
|-------|--------|
| **Title** | 108 API failure is handled gracefully with error response |
| **Module** | Ambulance |
| **Type** | Functional |
| **Priority** | P2 |
| **Preconditions** | 108 stub configured to return HTTP 500 |
| **Steps** | `POST /api/v1/referrals/<id>/ambulance/` |
| **Expected Result** | HTTP 502 or 503; error message; AmbulanceRequest created with status=FAILED |
| **Pass Criteria** | No 500 unhandled error; `ambulance_request.status = FAILED`; user-friendly error in response |

---

## MODULE 10: OFFLINE / PWA

---

### TC-PWA-001
| Field | Detail |
|-------|--------|
| **Title** | Service worker registers and activates on first page load |
| **Module** | Offline / PWA |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-OFF01 |
| **Steps** | 1. Open Chrome browser; navigate to DHRS URL <br> 2. Open DevTools → Application → Service Workers <br> 3. Assert `sw.js` listed; status = "activated and running" <br> 4. Check DevTools → Cache Storage <br> 5. Assert `/referrals/new/` cached <br> 6. Assert `/static/css/main.css` cached <br> 7. Assert Noto Sans Telugu font cached |
| **Pass Criteria** | Service worker active; all 3 assets in cache |

---

### TC-PWA-002
| Field | Detail |
|-------|--------|
| **Title** | Referral form loads from cache when offline |
| **Module** | Offline / PWA |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-OFF02 |
| **Steps** | 1. Login; navigate to `/referrals/new/` (while online; page now cached) <br> 2. DevTools → Network → set to "Offline" <br> 3. Navigate away to `/dashboard/` (will fail as not cached) <br> 4. Navigate back to `/referrals/new/` <br> 5. Assert page loads from cache |
| **Expected Result** | Referral form accessible offline |
| **Pass Criteria** | Page renders; "from ServiceWorker" in Network tab; offline banner visible |

---

### TC-PWA-003
| Field | Detail |
|-------|--------|
| **Title** | Offline banner appears when network is lost |
| **Module** | Offline / PWA |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-OFF06 |
| **Steps** | 1. Login; go online <br> 2. Assert no offline banner <br> 3. Set browser to Offline <br> 4. Assert orange "You are offline" banner appears |
| **Pass Criteria** | Banner appears within 1 second of going offline; banner dismisses when back online |

---

### TC-PWA-004
| Field | Detail |
|-------|--------|
| **Title** | Offline queue entry survives browser close and reopen |
| **Module** | Offline / PWA |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-OFF04 |
| **Steps** | 1. Go offline; create 1 referral (stored in IndexedDB) <br> 2. Close browser completely <br> 3. Reopen browser; navigate to DHRS <br> 4. Check IndexedDB: Application → IndexedDB → `dhrs-offline` → `pending-referrals` |
| **Expected Result** | Pending referral still in IndexedDB |
| **Pass Criteria** | 1 entry in `pending-referrals` store; `tempId` matches original |

---

### TC-PWA-005
| Field | Detail |
|-------|--------|
| **Title** | Auto-sync fires when network is restored |
| **Module** | Offline / PWA |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-OFF05 |
| **Preconditions** | 1 referral in IndexedDB queue |
| **Steps** | 1. Enable network (browser goes online) <br> 2. Monitor Network tab in DevTools <br> 3. Assert `POST /api/v1/sync/referrals/` fires automatically <br> 4. Assert response HTTP 201 with `referral_id` <br> 5. Assert IndexedDB `pending-referrals` store is now empty <br> 6. Assert "Sync complete" notification or banner |
| **Pass Criteria** | Network request sent automatically; 201 received; IndexedDB empty; user informed |

---

### TC-PWA-006
| Field | Detail |
|-------|--------|
| **Title** | Sync endpoint correctly maps offline_temp_id to permanent referral_id |
| **Module** | Offline / PWA |
| **Type** | Functional |
| **Priority** | P1 |
| **Steps** | 1. `POST /api/v1/sync/referrals/` with `offline_temp_id = "TEMP-550e8400-e29b-41d4-a716-446655440000"` and valid referral data <br> 2. Assert response contains `offline_temp_id` echoed back <br> 3. Query DB: `SELECT offline_temp_id FROM referral WHERE referral_id = '<returned_id>'` |
| **Pass Criteria** | Response: `"offline_temp_id": "TEMP-550e8400-e29b-41d4-a716-446655440000"`; DB column `offline_temp_id` matches |

---

### TC-PWA-007
| Field | Detail |
|-------|--------|
| **Title** | PWA app can be installed (Add to Home Screen) on Android Chrome |
| **Module** | Offline / PWA |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-NFR-OFF01 |
| **Steps** | 1. Open DHRS in Android Chrome <br> 2. Check Chrome shows "Add to Home Screen" prompt <br> 3. Install app <br> 4. Open from home screen <br> 5. Assert app opens in standalone mode (no browser URL bar) |
| **Pass Criteria** | App installs; opens standalone; service worker still active |

---

*Continued in Part 3: RBAC & Security · Analytics · Administration · Non-Functional · UAT*
