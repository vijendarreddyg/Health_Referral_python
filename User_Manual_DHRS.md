# User Manual
## Digital Hospital Referral System (DHRS)
### Department of Health, Medical and Family Welfare, Telangana

---

**Document Version:** 1.0
**Date:** June 30, 2026
**Audience:** Healthcare Staff — Medical Officers, ANM/ASHA Workers, Receiving Specialists, Counter Staff, Facility Data Administrators, Medical Superintendents, District Health Officers
**Language:** English (Telugu version to be published separately)

---

## How to Use This Manual

This manual is organized by **role**. Go directly to the section for your role — you do not need to read all sections.

| Your Role | Go To |
|-----------|-------|
| ANM / ASHA Worker | [Section 2](#section-2-anm--asha-worker) |
| Medical Officer (PHC / CHC Doctor) | [Section 3](#section-3-medical-officer) |
| Receiving Specialist / Doctor | [Section 4](#section-4-receiving-specialist) |
| Counter / Front Desk Staff | [Section 5](#section-5-counter--front-desk-staff) |
| Facility Data Administrator | [Section 6](#section-6-facility-data-administrator) |
| Medical Superintendent | [Section 7](#section-7-medical-superintendent) |
| District Health Officer (DHO) | [Section 8](#section-8-district-health-officer) |
| All Users | [Section 1 — Getting Started](#section-1-getting-started-all-users) (read this first) |

---

## Section 1: Getting Started (All Users)

### 1.1 What Is DHRS?

The **Digital Hospital Referral System (DHRS)** is a web-based tool for government healthcare staff across Telangana. It helps you:

- **Find the right facility** for your patient — which nearby government hospital has the specialist your patient needs, has available beds, and is closest to the patient
- **Create a formal digital referral** — instead of a handwritten slip, the system generates a Referral ID and notifies the receiving facility automatically
- **Send an SMS to the patient** — so the patient and their family know exactly where to go, which department to report to, and what their Referral ID is

DHRS is used by **healthcare staff only**. Patients do not log in — they receive information by SMS.

---

### 1.2 What You Need

| Item | Details |
|------|---------|
| **Device** | Any Android or iPhone smartphone, tablet, or desktop/laptop computer |
| **Browser** | Chrome, Firefox, Samsung Internet, or Safari — keep your browser updated |
| **Internet** | 2G/3G or Wi-Fi; the system also works offline for referral forms (see Section 1.6) |
| **Registered mobile number** | Your mobile number must be registered by your System Administrator before you can log in — you cannot self-register |

---

### 1.3 How to Log In

DHRS uses your **mobile number + OTP** to log in. There is no separate username or password.

**Steps:**

1. Open your browser and go to the DHRS web address provided by your District Health Office
2. The login screen appears — enter your **registered mobile number**
3. Tap **"Send OTP"**
4. You will receive an SMS on your mobile with a 6-digit OTP — this is valid for **5 minutes**
5. Enter the OTP in the box shown on screen
6. Tap **"Verify"** — you are now logged in

> **Important:** The OTP is sent only to the mobile number registered in DHRS. If you did not receive an OTP, check that you entered the correct number. If the problem continues, contact your System Administrator.

> **Tip:** You can request a new OTP if it has expired, but you may only request an OTP **3 times per hour** for your mobile number.

---

### 1.4 Your Home Screen

After logging in, you see your home screen. The options visible to you depend on your role:

| What You See | Who Sees It |
|-------------|-------------|
| Find a Facility | ANM, Medical Officer |
| Create Referral | Medical Officer |
| My Referrals | Medical Officer, ANM |
| Incoming Referrals Dashboard | Receiving Specialist, Medical Superintendent |
| Look Up Referral (by ID) | Counter Staff |
| Update Facility Status | Facility Data Administrator |
| District Dashboard | District Health Officer |
| User Management / System Settings | System Administrator only |

---

### 1.5 Changing the Language

DHRS is available in **Telugu and English**.

To change the language:
- Look for the **language toggle** at the top-right corner of any screen
- Tap **"తెలుగు"** to switch to Telugu, or **"English"** to switch back
- The language change applies immediately to all screens

---

### 1.6 Using DHRS Without Internet (Offline Mode)

If your internet connection is slow or unavailable, you can still fill in a referral form:

- DHRS automatically detects when you are offline
- You can open and complete the referral form normally
- When you tap "Submit", the system saves the referral on your device and shows: **"You are offline. Your referral will be sent when the connection is restored."**
- A Referral ID is generated immediately so you can share it with the patient even before it is submitted
- When your internet reconnects, the referral is sent automatically — no action needed from you

> **Note:** The Facility Finder requires internet to search. If you are offline, use any facility name or referral information you already have to fill the form manually.

---

### 1.7 Your Session and Logging Out

- Your session automatically ends after **30 minutes** of inactivity — you will be returned to the login screen
- To log out manually, tap the menu (top-right) and select **"Log Out"**
- Always log out if you are using a shared device

---

### 1.8 Getting Help

| Issue | Who to Contact |
|-------|---------------|
| Cannot log in / OTP not received | Your Facility System Administrator or District IT contact |
| System is down / pages not loading | Helpdesk: [Phone and email — provided by your DHO] |
| Made an error in a referral | Contact the receiving facility to inform them; note the correction in the referral comments if available |
| Training needed | Your District Health Office |

---

## Section 2: ANM / ASHA Worker

### Your Role in DHRS

As an ANM or ASHA worker, you are often the **first point of contact** when a patient in your village or sub-center needs care beyond what you can provide. DHRS helps you:

- Find out which nearby facility is best suited for a patient's condition
- Create a basic referral (or escalate to the PHC Medical Officer to create one)

---

### 2.1 Finding the Right Facility for a Patient

This is the most important thing you will do in DHRS. Use the **Facility Finder** to answer the question: *"Where should I send this patient?"*

**Steps:**

1. Log in to DHRS (see Section 1.3)
2. Tap **"Find a Facility"** on your home screen
3. In the search box, type the patient's condition or symptom — for example:
   - "High-risk pregnancy"
   - "Fracture"
   - "Chest pain"
   - "Convulsions"
4. Select the matching condition from the list that appears
5. Tap **"Search"**

**Reading the results:**

The system shows a list of nearby government facilities that can treat this condition. For each facility, you will see:

| Information | What It Means |
|-------------|--------------|
| Facility name and level | E.g., "CHC Tandur (Level 3)" |
| Distance | How far from the patient's location |
| Specialist available | The relevant specialist is confirmed active |
| Available beds | Beds last reported by the facility (if outdated, a warning is shown) |
| Address | Full address of the facility |
| Contact number | Phone number to call if needed |

> **Tip:** The top result is the recommended facility — nearest with the right capability and available beds. You do not always have to use the first result, but it is the system's best suggestion.

---

### 2.2 When No Facility Is Found in Your District

If no suitable facility is found nearby, the system automatically searches neighboring districts and shows a message:

> *"No suitable facility found in your district. Showing results from nearby districts."*

In this case, advise the patient accordingly, and escalate to the PHC Medical Officer for the formal referral.

---

### 2.3 Creating a Basic Referral

If the PHC Medical Officer is not immediately available and you need to initiate a referral yourself:

1. From the home screen, tap **"Find a Facility"**; complete the search
2. Select the recommended facility; tap **"Create Referral"**
3. You will be asked to register or find the patient (see below)
4. Fill in the basic details:
   - Chief complaint (what the patient's main problem is)
   - Urgency level: **Routine / Urgent / Emergency**
5. Tap **"Submit"** — a Referral ID is generated
6. Advise the patient to go to the selected facility and give them the Referral ID (or send an SMS — tap "Send SMS to Patient" after submission)

> **Note:** For clinical details (diagnosis, examination findings, ICD-10 code), the PHC Medical Officer should create or complete the referral. Escalate whenever possible.

---

### 2.4 Registering a Patient

If the patient is new to DHRS:

1. From the home screen or during referral creation, tap **"Register Patient"**
2. Fill in:
   - Full name
   - Age and sex
   - Village, Mandal, District
   - Mobile number (patient, family member, or your own number if the patient has none)
   - Aadhaar number (optional)
3. Tap **"Save Patient"**

If the patient has been seen before, enter their mobile number — their details will be found and pre-filled automatically.

---

### 2.5 Checking Your Referrals

To see referrals you have created:
1. From the home screen, tap **"My Referrals"**
2. A list of your referrals is shown with their current status:
   - **Created** — submitted; awaiting acknowledgement from the receiving facility
   - **Acknowledged** — receiving facility has accepted
   - **Patient Arrived** — patient has reached the facility
   - **Outcome Recorded** — clinical outcome has been entered by the receiving specialist

---

## Section 3: Medical Officer

### Your Role in DHRS

As a Medical Officer at a PHC or CHC, you are the **primary referrer**. DHRS helps you move away from paper referral slips and guesswork. You can:

- Find the most appropriate nearby facility for any condition
- Create a formal digital referral with clinical details
- Send a bilingual SMS to the patient's family
- Track what happens after the patient leaves your facility

---

### 3.1 The Referral Workflow — Overview

```
Find a Facility  →  Register / Find Patient  →  Create Referral
      →  Send SMS to Patient  →  Track Status  →  View Outcome
```

---

### 3.2 Step 1: Finding the Right Facility

1. Log in and tap **"Find a Facility"**
2. Enter the patient's condition or symptom (e.g., "Orthopaedics", "fracture", "high-risk pregnancy", "burns")
3. Select the matching condition from the dropdown
4. Tap **"Search"**

**Understanding results:**

Each result card shows:

```
┌─────────────────────────────────────────────────────┐
│  CHC Tandur                              Level 3    │
│  Distance: 18 km from Devarakonda Mandal            │
│  Specialties: OBG ✓  General Medicine ✓             │
│  Available Beds: 12  (Updated: Today 8:30 AM)       │
│  Address: Main Road, Tandur, Vikarabad Dist         │
│  Contact: 040-XXXXXXXX                              │
│                           [Create Referral]         │
└─────────────────────────────────────────────────────┘
```

> **Stale data warning:** If a facility's bed data was not updated in the last 12 hours, you will see a warning: *"Bed data may not be current."* The facility can still be selected — use your judgement.

> **No results in district:** If no suitable facility is found in your district, the system will automatically show results from neighboring districts with a note.

**To refer to a specific facility you already know:**
- Tap **"Search by Facility Name"** and type the facility's name directly

---

### 3.3 Step 2: Should You Try Teleconsultation First?

Before creating a physical referral, you have the option to consult a specialist remotely via **eSanjeevani**:

1. With a patient record open, tap **"Consult Specialist First (Teleconsult)"**
2. A teleconsultation session is launched with an available specialist
3. After the call:
   - **If the specialist resolves the case remotely:** Tap "Close Encounter (No Referral Needed)" — enter your notes; no referral is created
   - **If the specialist advises the patient to go in person:** Tap "Convert to Referral" — the teleconsult notes are automatically carried into the referral form

---

### 3.4 Step 3: Registering the Patient

Before creating a referral, the patient must be in the system.

**New patient:**
1. Tap **"Register Patient"** (or this step appears automatically when you create a referral)
2. Enter: Name, Age, Sex, Village, Mandal, District, Mobile Number
3. Aadhaar and ABHA ID are optional — enter if available; Aadhaar is stored and displayed masked
4. Tap **"Save"**

**Returning patient:**
1. Enter the patient's mobile number in the search field
2. If found, their details appear — confirm and proceed

---

### 3.5 Step 4: Creating the Referral

After selecting a facility and confirming the patient:

1. Tap **"Create Referral"** on the facility card
2. The referral form opens with the facility and patient pre-filled
3. Fill in the clinical details:

| Field | What to Enter |
|-------|--------------|
| **Chief Complaint** | The patient's main presenting problem (e.g., "Severe abdominal pain, 36 weeks pregnant") |
| **Clinical Examination Findings** | Key findings from your examination |
| **Provisional Diagnosis** | Select the ICD-10 code or closest symptom category from the dropdown |
| **Reason for Referral** | Why you are referring (e.g., "No OBG at this PHC; patient needs emergency C-section") |
| **Urgency Level** | Select one: **Routine / Urgent / Emergency** (see below) |

**Urgency levels:**

| Level | Use When | What DHRS Does |
|-------|----------|---------------|
| **Routine** | Non-emergency; specialist needed within days | Dashboard + SMS to receiving facility |
| **Urgent** | Condition deteriorating; specialist needed within 24 hours | Dashboard + SMS; DHO alerted if unacknowledged after 1 hour |
| **Emergency** | Life-threatening; immediate care needed | Dashboard alert + SMS + automated voice call to receiving facility; DHO alerted within 15 minutes if unacknowledged |

4. **Attach documents** (optional): Tap "Attach Document" to upload a lab report, X-ray image, or photograph (PDF or image, maximum 10 MB)
5. Tap **"Submit Referral"**

**After submission:**
- A unique **Referral ID** is shown prominently (format: `TS-PHC-NLG-2026-XXXXXXXX`)
- The receiving facility is notified automatically (dashboard + SMS)
- A printable PDF summary is available — tap **"Download PDF"** to print a copy the patient can carry

---

### 3.6 Step 5: Sending the SMS to the Patient

The SMS is **not sent automatically** — you must trigger it after confirming the patient's contact details.

1. After referral submission, tap **"Send SMS to Patient"**
2. The SMS preview is shown — it contains (in both Telugu and English):
   - Referral ID
   - Receiving facility name and full address
   - Department to report to
   - Urgency guidance
   - Facility contact number
3. Confirm the mobile number shown is correct
4. To send to a different number (e.g., ASHA worker's phone, family member): tap **"Send to Alternate Number"** and enter the number
5. Tap **"Send"**

If the SMS fails: the system alerts you and offers to retry, or you can note it as "Verbally Communicated" — this is logged against the referral.

---

### 3.7 Requesting a 108 Ambulance (Emergency Referrals)

For Emergency referrals, a **"Request 108 Ambulance"** button appears on the referral page:

1. Tap the button
2. The system sends the patient's pickup location (your facility address), destination, patient name, and Referral ID to the 108 service automatically
3. The ambulance dispatch status appears in the referral tracking view: Requested → Dispatched → En Route → Arrived

If the 108 service is unreachable: the system displays the **108 helpline number** to call manually.

---

### 3.8 Step 6: Tracking the Referral

From **"My Referrals"**, tap on any referral to see its current status:

| Status | Meaning |
|--------|---------|
| **Created** | Referral submitted; waiting for receiving facility to acknowledge |
| **Acknowledged / Accepted** | Receiving facility has accepted; they are expecting the patient |
| **Deferred** | Receiving facility cannot take the patient now; reason and alternate facility suggestion are shown |
| **Patient Arrived** | Patient has reached the receiving facility |
| **Outcome Recorded** | The treating specialist has entered the clinical outcome |

You will receive **in-app notifications** when the status changes (e.g., when the patient arrives).

---

### 3.9 Common Situations

**The facility I want to refer to is not in the top results:**
Use "Search by Facility Name" to find and select any specific facility.

**I made an error in the referral after submitting:**
Contact the receiving facility directly to inform them of the correction. Add a note in the referral comments section if available. For clinical errors, also update in the form if the referral allows editing (check with your System Administrator).

**The patient has no mobile phone:**
During SMS sending, tap "Send to Alternate Number" and use the ASHA worker's number or the family member's number.

**The patient does not speak Telugu or English:**
Advise the patient verbally and ensure they have the printed PDF referral summary to carry to the facility.

---

## Section 4: Receiving Specialist

### Your Role in DHRS

As a specialist at a CHC, Area Hospital, District Hospital, or Teaching Hospital, you receive referrals from lower-level facilities. DHRS helps you:

- See incoming referrals before the patient arrives
- Accept or manage referrals appropriately
- Record clinical outcomes so referring doctors can learn from them

---

### 4.1 Viewing the Incoming Referrals Dashboard

1. Log in to DHRS
2. Your home screen opens directly to the **Incoming Referrals** view
3. Referrals are organized in tabs:

| Tab | What It Shows |
|-----|--------------|
| **Pending Acknowledgement** | New referrals not yet reviewed |
| **Accepted** | Referrals you have accepted; patients en route |
| **Patient Arrived** | Patients who have been marked as arrived by counter staff |
| **Outcome Recorded** | Referrals where treatment is complete and outcome is documented |

> **Emergency referrals** are highlighted in red at the top of the list.

---

### 4.2 Reviewing and Accepting a Referral

1. Tap any referral in the **"Pending Acknowledgement"** tab to open it
2. You will see: patient details, referring facility, referring doctor, condition, provisional diagnosis, urgency, attached documents (lab reports, images)
3. Choose one of the following actions:

**Accept:**
- Tap **"Accept"**
- The referral moves to the "Accepted" tab
- The referring doctor is notified that you have acknowledged the referral

**Defer:**
- Tap **"Defer"** if you cannot receive the patient now (e.g., specialist on leave, beds full)
- You **must** provide:
  - Reason for deferral (mandatory)
  - Alternate facility suggestion (mandatory)
- The referring doctor is notified with your reason and alternate suggestion so they can re-refer the patient

**Redirect:**
- Tap **"Redirect"** if the patient should go to a different facility for clinical reasons
- Provide: reason and the recommended facility
- The referral is marked as redirected; the referring doctor is notified

---

### 4.3 Recording the Clinical Outcome

After the patient has been treated:

1. Open the referral from the **"Patient Arrived"** tab
2. Tap **"Record Outcome"**
3. Fill in:

| Field | What to Enter |
|-------|--------------|
| **Confirmed Diagnosis** | The final confirmed diagnosis (ICD-10 if possible) |
| **Treatment Summary** | Brief summary of treatment given |
| **Outcome** | Select: Treated and Discharged / Admitted / Referred Further / Deceased |

4. Tap **"Save Outcome"**

The referring doctor can now see this outcome in their referral history — closing the feedback loop that was missing in the paper system.

---

### 4.4 Viewing Attached Documents

When a referral has an attached lab report, X-ray, or photograph:
- Tap the attachment icon or filename on the referral detail screen
- The file opens in your browser for review

---

## Section 5: Counter / Front Desk Staff

### Your Role in DHRS

When a patient arrives at your facility with a referral from another government hospital, DHRS helps you:

- Retrieve the patient's information instantly using their Referral ID
- Register the patient without re-entering details
- Mark the patient as arrived so the referring doctor is notified

---

### 5.1 Looking Up a Referral When a Patient Arrives

1. Log in to DHRS
2. Tap **"Look Up Referral"**
3. The patient tells you their **Referral ID** (they received it via SMS or on a printed slip — format: `TS-PHC-NLG-2026-XXXXXXXX`)
4. Enter the Referral ID in the search box; tap **"Find"**
5. The patient's full record appears:
   - Patient name, age, sex, village, mandal, district
   - Referring facility and referring doctor
   - Condition and provisional diagnosis
   - Urgency level
   - Any attached documents

---

### 5.2 Registering the Patient at OPD

The referral record pre-populates your OPD registration form automatically:

1. Review the patient details displayed — confirm with the patient that the name, age, and other details are correct
2. The patient does **not** need to re-state all their details — just confirm what is shown
3. Assign them to the correct department (shown in the referral as the required specialty)
4. Save the registration

> **Time saved:** The referral data pre-fills the registration form, eliminating re-entry of patient demographics. This is especially important for patients who may not remember their details clearly.

---

### 5.3 Marking the Patient as Arrived

Once the patient is registered:

1. On the referral record, tap **"Mark Patient Arrived"**
2. Confirm — the status updates to "Patient Arrived"
3. The **referring doctor** receives an automatic in-app notification that the patient has reached your facility

This is important — it closes the information gap that the referring doctor otherwise faces.

---

### 5.4 If the Patient Does Not Have a Referral ID

- Ask the patient if they have an SMS on their phone or a printed slip
- If they genuinely have no Referral ID, register them as a walk-in patient through your normal OPD process
- Inform the Medical Superintendent if you receive a patient who claims to be referred but has no ID — this helps identify system adoption gaps

---

## Section 6: Facility Data Administrator

### Your Role in DHRS

As a Facility Data Administrator, you maintain the **accuracy of your facility's information** in the system. The quality of referrals that patients receive depends directly on how up-to-date your data is. Your two key responsibilities are:

1. **Update bed availability twice daily** (morning and evening)
2. **Keep specialty/service status current** (mark unavailable when a specialist is on leave or equipment is down)

---

### 6.1 Updating Bed Availability

You should do this **every morning and every evening**.

1. Log in to DHRS
2. Tap **"Update Facility Status"**
3. Your facility's current bed summary is shown
4. Enter the current numbers:

| Field | What to Enter |
|-------|--------------|
| **Total Beds** | Total bed capacity of the facility (this number rarely changes) |
| **Currently Occupied Beds** | Number of beds currently in use |

5. The system calculates **Available Beds** automatically (Total − Occupied)
6. Tap **"Save"**

> **Why this matters:** When a Medical Officer at a PHC searches for a facility, they see your bed availability. If your data is outdated, patients may be sent to a facility that is actually full. The system warns referring doctors if bed data is more than 12 hours old.

---

### 6.2 Marking a Specialty as Temporarily Unavailable

When a specialist is on leave, or equipment is under maintenance:

1. On the "Update Facility Status" screen, scroll to **"Specialties and Services"**
2. Find the specialty that is unavailable (e.g., "Cardiology")
3. Tap **"Mark Unavailable"**
4. A dialog appears — fill in:
   - **Reason:** e.g., "Specialist attending conference", "MRI machine under maintenance"
   - **Expected Restoration Date:** When the service will be available again
5. Tap **"Save"**

When the specialist returns or equipment is repaired:
1. Go back to the specialty in the list
2. Tap **"Mark Available"**
3. The specialty is active again in the Facility Finder immediately

> **Important:** While a specialty is marked unavailable, your facility will **not appear** in Facility Finder results for conditions that need that specialty. This is intentional — it prevents patients being sent to your facility when they cannot be helped.

---

### 6.3 Bulk Import of Facility Data (Initial Setup)

When your facility is first set up in DHRS, or when a structured data file is available:

1. Navigate to **"Import Facility Data"**
2. Tap **"Download Template"** — an Excel template downloads with all required columns
3. Fill in the template with your facility's service list and bed information
4. Tap **"Upload File"** and select your completed Excel file
5. The system validates each row:
   - Rows with missing mandatory fields are flagged with an error description
   - Rows with unrecognized values are flagged
6. Review the validation summary:
   - Green rows = ready to import
   - Red rows = need correction
7. Correct any errors in the Excel file and re-upload if needed
8. Tap **"Confirm Import"** to load the valid rows
9. An import log is saved automatically

---

### 6.4 What Happens If You Don't Update

If bed data is not updated for more than 12 hours:
- A warning appears on your facility's card in the Facility Finder
- Medical Officers will see that your data may be outdated and may choose a different facility
- A stale-data alert is also sent to the District Health Officer

If a specialty is active in the system but the specialist is actually unavailable:
- Patients may be referred to your facility under the expectation that the specialist is present
- This causes the patient to be turned away after a long journey — exactly the problem DHRS is designed to prevent

---

## Section 7: Medical Superintendent

### Your Role in DHRS

As Medical Superintendent, you oversee the incoming referral workload at your facility. DHRS gives you visibility into all incoming referrals and the tools to manage capacity.

---

### 7.1 The Facility Dashboard

Your home screen shows the **Incoming Referrals Dashboard** for your facility:

- **Pending Acknowledgement** — referrals received but not yet responded to
- **Accepted** — referrals acknowledged; patients expected
- **Patient Arrived** — confirmed arrivals
- **Outcome Recorded** — completed cases

Emergency referrals are highlighted in red. Check this dashboard at the start of each shift.

---

### 7.2 Managing Incoming Referrals

You can accept, defer, or redirect referrals:

**Accepting a referral:**
1. Open the referral; review the patient details, condition, and urgency
2. Tap **"Accept"**
3. The referring doctor is notified; the patient is expected at your facility

**Deferring a referral:**
Use this when your facility genuinely cannot take the patient (e.g., beds full, required specialist unavailable for this patient's condition):

1. Tap **"Defer"**
2. Enter the **mandatory reason** (e.g., "ICU full — cannot take emergency case")
3. Suggest an **alternate facility** — this is mandatory; the referring doctor needs to know where to send the patient next
4. Tap **"Submit"**

> **Use deferral sparingly.** Frequent deferrals without valid reasons will be visible in the DHO's analytics dashboard. A deferral should always be accompanied by a genuine alternate for the patient.

**Redirecting a referral:**
Use when the patient needs to go to a different facility for clinical reasons (e.g., condition requires super-specialty care beyond your facility's capability):

1. Tap **"Redirect"**
2. Select or enter the recommended facility
3. Provide the clinical reason
4. Tap **"Submit"** — both the referring doctor and the receiving facility are notified

---

### 7.3 Escalation Alerts

You will receive SMS and in-app alerts when:
- A **new referral is received** at your facility (dashboard + SMS to your designated contact)
- An **Emergency referral is received** — you will also receive an automated voice call on the emergency contact number registered for your facility

If an Emergency referral is not acknowledged within 15 minutes, the **District Health Officer** is automatically alerted. Ensure Emergency referrals are acted on immediately.

---

### 7.4 Viewing Facility Performance

From your dashboard, you can see:
- Total referrals received this month
- Acceptance vs. deferral vs. redirect breakdown
- Average time from referral receipt to acknowledgement

Use this to monitor workload and identify patterns (e.g., a specialty that is frequently overloaded).

---

## Section 8: District Health Officer

### Your Role in DHRS

As DHO, you have visibility across all referral activity in your district. DHRS provides you with data that was previously unavailable — referral volumes, patterns, facility performance, and outcomes — to support planning and oversight.

---

### 8.1 The DHO Analytics Dashboard

1. Log in to DHRS — your home screen opens to the **DHO District Dashboard**
2. The dashboard shows, for your district:

| Metric | What It Tells You |
|--------|------------------|
| **Referrals by Facility** | Which PHCs and CHCs are generating the most referrals |
| **Referrals by Specialty** | Which specialties are most in demand |
| **Referrals by Condition** | Top conditions driving referrals in your district |
| **Urgency Distribution** | Breakdown of Routine / Urgent / Emergency referrals |
| **Acceptance / Deferral / Redirect Rate** | Which receiving facilities are deferring the most and why |
| **Average Acknowledgement Time** | How quickly receiving facilities are responding |
| **Outcome Summary** | % Discharged / Admitted / Referred Further / Deceased |
| **Stale Bed Data** | Facilities that have not updated bed availability in 12+ hours |

---

### 8.2 Applying Filters

- Use the **date range filter** to view data for a specific period (last 7 days, last month, custom range)
- Filter by **facility tier** (PHC only, CHC only, etc.)
- Filter by **urgency level** or **condition category**

---

### 8.3 Exporting Reports

- Tap **"Export to Excel"** to download a full data export for offline analysis
- Tap **"Export to PDF"** to generate a printable report for meetings or records

---

### 8.4 Escalation Alerts You Will Receive

| Alert | Trigger | Channel |
|-------|---------|---------|
| Emergency referral unacknowledged | Emergency referral not acknowledged by receiving facility within 15 minutes | SMS + in-app |
| Urgent referral unacknowledged | Urgent referral not acknowledged within 1 hour | SMS + in-app |
| Stale bed data | Facility has not updated bed data for 12+ hours | In-app (dashboard warning) |

**When you receive an escalation alert:**
1. Contact the receiving facility directly to prompt acknowledgement
2. If the facility has a genuine capacity issue, work with them to redirect the patient
3. The alert is logged and visible in your dashboard for review

---

### 8.5 Using the Data for Planning

Suggested monthly review questions using the dashboard:
- Which facilities are generating the highest referral volumes? Do they need additional clinical resources?
- Which conditions are being referred most? Is there a gap in specialty services at the CHC level in certain mandals?
- Which receiving facilities have a high deferral rate? Is this a capacity problem or a data/system issue?
- Are any facilities consistently failing to update bed data?
- What is the wrong-facility / redirect rate trending over time?

---

## Appendix A: Referral ID Format

All referrals in DHRS have a unique Referral ID in this format:

```
TS - [FACILITY_CODE] - [YEAR] - [SEQUENCE]

Example: TS-PHC-NLG-2026-00012345
         TS = Telangana State
         PHC = Facility type
         NLG = District code (Nalgonda)
         2026 = Year
         00012345 = Sequential number
```

This ID is used by:
- Patients (to show at the receiving facility)
- Counter staff (to retrieve the patient record)
- Referring doctor (to track referral status)
- DHO (for reporting and escalation tracking)

---

## Appendix B: Urgency Level Quick Reference

| Level | When to Use | DHRS Response |
|-------|------------|---------------|
| **Routine** | Non-emergency; patient stable; specialist needed in days | Notification sent to receiving facility |
| **Urgent** | Patient's condition is worsening; specialist needed within 24 hours | Notification + DHO alerted if unacknowledged > 1 hour |
| **Emergency** | Life-threatening; immediate intervention required | Priority alert + SMS + voice call to receiving facility; 108 ambulance option; DHO alerted if unacknowledged > 15 minutes |

---

## Appendix C: Common Error Messages

| Message | What It Means | What to Do |
|---------|--------------|------------|
| "This mobile number is not registered." | Your number is not in the system | Contact your System Administrator |
| "OTP has expired." | The 5-minute window passed | Tap "Resend OTP" and enter the new OTP quickly |
| "Too many OTP requests." | 3 OTPs requested in the last hour | Wait 1 hour before requesting again; contact admin if urgent |
| "Your session has expired." | 30 minutes of inactivity | Log in again; your data was not lost |
| "You are offline. Referral saved." | No internet connection | Your referral is saved; it will be sent when internet returns |
| "File size exceeds 10 MB limit." | Attachment too large | Compress the file or take a lower-resolution photo |
| "SMS delivery failed." | SMS gateway issue | Tap "Retry"; if it still fails, note as "Verbally Communicated" |
| "No suitable facility found in your district." | No matching facility in district | System will show neighboring district results automatically |

---

## Appendix D: SMS the Patient Receives

When you send an SMS to the patient, they receive a message like this (bilingual — Telugu and English in the same SMS):

---

*[Telugu text]*
రెఫరల్ ID: TS-PHC-NLG-2026-00012345
ఆసుపత్రి: CHC తాండూర్, మెయిన్ రోడ్, తాండూర్, వికారాబాద్ జిల్లా
విభాగం: ప్రసూతి & స్త్రీ వ్యాధులు (OBG)
అత్యవసరత: రొటీన్
ఆసుపత్రి ఫోన్: 040-XXXXXXXX

*[English text]*
Referral ID: TS-PHC-NLG-2026-00012345
Hospital: CHC Tandur, Main Road, Tandur, Vikarabad District
Dept: OBG (Obstetrics & Gynaecology)
Urgency: Routine
Hospital Phone: 040-XXXXXXXX

*— Health Dept Telangana / TGDHRS*

---

> Advise the patient to save this SMS or screenshot it. They will need the Referral ID when they reach the hospital.

---

*End of User Manual*

---

*Version 1.0 — June 30, 2026*
*Department of Health, Medical and Family Welfare, Government of Telangana*
*For support, contact your District Health Office or call the DHRS Helpdesk: [Number TBD]*
