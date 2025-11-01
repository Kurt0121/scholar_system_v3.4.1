# QR CODE PAYOUT SYSTEM - LOGIC DOCUMENTATION

## Overview
Ang QR code payout system ay designed para sa **ONE-TIME USE** at **DATE-SPECIFIC** na pag-release ng scholarship payout.

## QR Code Format
```
payout_{user_id}_{valid_date}
```
Example: `payout_123_2024-11-02`

## Core Logic

### 1. QR Code Generation (When Grades are Approved)
**File:** `app.py` - `approve_grades()` function (lines 2249-2310)

**Process:**
1. Admin approves student grades
2. System generates payout date = **tomorrow** (next day)
3. Creates QR code with format: `payout_{user_id}_{payout_date}`
4. Saves payout record with:
   - `status = 'pending'`
   - `qr_valid_date = tomorrow's date`
   - `qr_code = filename`
5. Sends QR code to student via message

**Key Features:**
- ✅ Prevents duplicate QR codes (checks if payout already exists for same user/date)
- ✅ QR code is valid ONLY for the specific date (tomorrow)
- ✅ One payout record per user per date per announcement

### 2. QR Code Scanning (Payout Processing)
**File:** `app.py` - `scan_payout_qr()` function (lines 2359-2447)

**Validation Steps:**
1. **Format Check:** Validates QR format is `payout_userid_date`
2. **Date Validation:**
   - QR valid date MUST equal today's date
   - If future date → "Not yet valid"
   - If past date → "Expired"
3. **One-Time Use Check:**
   - Searches for pending payout with matching user_id + valid_date
   - If not found, checks if already completed (used)
   - If already used → Shows when it was scanned
4. **Process Payout:**
   - Marks status as 'completed'
   - Records scan time (`scanned_at`)
   - Records who scanned it (`scanned_by`)

**Security Features:**
- ✅ **Date-specific:** QR only works on the exact date it's valid for
- ✅ **One-time use:** After scanning, status becomes 'completed' and can't be reused
- ✅ **Detailed error messages:** Shows why QR failed (expired, already used, etc.)
- ✅ **Audit trail:** Records who scanned and when

### 3. Scanning Methods Supported
**File:** `templates/payout_scan.html`

Students/Admins can scan QR codes using:
1. **Camera Scan** - Real-time scanning using device camera
2. **Upload Image** - Upload QR code image from gallery
3. **Manual Entry** - Type the QR code text manually

All methods use the same backend validation logic.

## Database Schema

### Payout Table Fields:
```python
- id: Primary key
- application_id: Link to application
- announcement_id: Link to announcement
- amount: Payout amount (₱800.00 default)
- payout_date: Date when payout should be released
- qr_code: Filename of QR code image
- qr_valid_date: Date when QR is valid (SAME as payout_date)
- status: 'pending' or 'completed'
- scanned_at: Timestamp when QR was scanned
- scanned_by: Admin ID who processed the payout
```

## Business Rules

### ONE-TIME USE
- ✅ Once a QR code is scanned and payout is completed, it CANNOT be used again
- ✅ Status changes from 'pending' to 'completed'
- ✅ If someone tries to scan again, system shows "Already used" message

### DATE-SPECIFIC (ONE DAY ONLY)
- ✅ QR code is valid ONLY on the date specified in `qr_valid_date`
- ✅ Cannot use the day before (shows "Not yet valid")
- ✅ Cannot use the day after (shows "Expired")
- ✅ Must scan on EXACT date

### Example Timeline:
```
Nov 1: Grades approved → QR generated for Nov 2
Nov 2: QR is VALID (can scan) ✅
Nov 3: QR is EXPIRED (cannot scan) ❌
```

## Error Messages

### Backend Validation Messages:
1. **"QR code is not yet valid. Valid only on {date}!"**
   - Trying to scan before valid date

2. **"QR code has expired! Valid only on {date}. This QR code can no longer be used."**
   - Trying to scan after valid date

3. **"QR code already used! This payout was completed on {date and time}. QR codes are one-time use only."**
   - Trying to reuse a QR code

4. **"Payout record not found! Please verify the QR code."**
   - Invalid or non-existent QR code

5. **"Invalid QR code format!"**
   - Wrong format (not payout_userid_date)

## Security Considerations

### Preventing Duplicates:
- Check for existing payout before creating new one
- Unique combination of: user_id + qr_valid_date + announcement_id

### Preventing Reuse:
- Status check: Only 'pending' payouts can be processed
- Explicit check for completed payouts
- Database transaction ensures atomicity

### Audit Trail:
- Records who scanned (`scanned_by`)
- Records when scanned (`scanned_at`)
- All logged in activity log

## Testing Scenarios

### ✅ Valid Scenarios:
1. Scan QR on valid date → Success
2. Upload QR image on valid date → Success
3. Manually enter QR code on valid date → Success

### ❌ Invalid Scenarios:
1. Scan QR before valid date → "Not yet valid"
2. Scan QR after valid date → "Expired"
3. Scan same QR twice → "Already used"
4. Scan invalid format → "Invalid format"
5. Scan non-existent QR → "Record not found"

## Flow Diagram

```
[Grades Approved]
        ↓
[Generate QR Code for Tomorrow]
        ↓
[Create Payout Record (status=pending)]
        ↓
[Send QR to Student]
        ↓
[Student Presents QR on Valid Date]
        ↓
[Admin Scans QR]
        ↓
[Backend Validates:]
  - Format ✓
  - Date = Today ✓
  - Status = Pending ✓
        ↓
[Mark as Completed]
        ↓
[Record Scan Time & Admin]
        ↓
[SUCCESS - Cannot Reuse]
```

## Summary

**Key Points:**
- 🔒 **Security:** QR codes are single-use and date-restricted
- 📅 **Date-Specific:** Only works on the designated day
- ✅ **One-Time Use:** Cannot be reused after scanning
- 🔍 **Auditable:** Full tracking of who scanned when
- 🚫 **Duplicate Prevention:** No duplicate QR codes for same user/date
- 📱 **Multiple Methods:** Camera, upload, or manual entry

This ensures fair distribution and prevents fraud or abuse of the payout system.
