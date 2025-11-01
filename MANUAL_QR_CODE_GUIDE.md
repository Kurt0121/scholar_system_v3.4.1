# 📝 MANUAL QR CODE ENTRY GUIDE

## Format ng QR Code

Ang QR code ay may ganitong format:

```
payout_USERID_DATE
```

### Breakdown:
- **payout** = Keyword (laging ganito)
- **_** = Underscore (separator)
- **USERID** = Student's User ID (number lang)
- **_** = Underscore (separator ulit)
- **DATE** = Payout date sa format YYYY-MM-DD

---

## ✅ TAMANG FORMAT - Examples

### Example 1:
```
payout_123_2024-11-02
```
- User ID: **123**
- Date: **November 2, 2024**

### Example 2:
```
payout_456_2024-12-15
```
- User ID: **456**
- Date: **December 15, 2024**

### Example 3:
```
payout_1_2025-01-10
```
- User ID: **1**
- Date: **January 10, 2025**

---

## ❌ MALI - Common Mistakes

### Mali: Walang underscore
```
❌ payout123_2024-11-02
❌ payout_1232024-11-02
```

### Mali: Wrong date format
```
❌ payout_123_11-02-2024  (dapat YYYY-MM-DD, hindi MM-DD-YYYY)
❌ payout_123_2024/11/02  (dapat hyphen -, hindi slash /)
❌ payout_123_02-11-2024  (dapat YYYY-MM-DD)
```

### Mali: May spaces
```
❌ payout _123_2024-11-02  (may space)
❌ payout_123 _2024-11-02  (may space)
❌ payout_ 123_2024-11-02  (may space)
```

### Mali: Wrong separator
```
❌ payout-123-2024-11-02  (dapat underscore _, hindi hyphen -)
❌ payout.123.2024-11-02  (dapat underscore _, hindi period .)
```

---

## 📋 Paano Gamitin ang Manual Entry

### Step 1: Kunin ang User ID
- Tingnan ang student's profile o application
- Halimbawa: User ID = **123**

### Step 2: Kunin ang Valid Date
- Tingnan ang payout date sa QR message
- Halimbawa: **November 2, 2024** = **2024-11-02**

### Step 3: I-type ang Code
Sa Manual Entry field, i-type exactly:
```
payout_123_2024-11-02
```

### Step 4: Click "Process Code"
- System will validate kung:
  - ✓ Tamang format ba?
  - ✓ Valid pa ba yung date? (dapat TODAY lang)
  - ✓ Ginagamit na ba before? (one-time use lang)

---

## 🗓️ Date Format Guide

### Paano Iconvert ang Date:

**November 2, 2024** → `2024-11-02`
- Year: **2024**
- Month: **11** (November)
- Day: **02**

**December 25, 2024** → `2024-12-25`
- Year: **2024**
- Month: **12** (December)  
- Day: **25**

**January 5, 2025** → `2025-01-05`
- Year: **2025**
- Month: **01** (January)
- Day: **05**

### IMPORTANTE:
- Month at Day ay dapat **dalawang digits** (01, 02, 03... hindi lang 1, 2, 3)
- Format: **YYYY-MM-DD** (Year-Month-Day)

---

## 🔍 How to Find User ID

### Method 1: From Message
Kung may QR code message ang student, nakasulat doon ang QR code text.

### Method 2: From Profile
1. Admin dashboard
2. View student profile
3. Check URL or profile details
4. User ID = number sa profile

### Method 3: From Application List
1. Payout list or application list
2. User ID column
3. Copy the number

---

## ⚠️ IMPORTANTE - Rules

### 1. Date Must Be TODAY
- Kung valid date ng QR ay **Nov 2**, pwede lang gamitin sa **Nov 2**
- Pag **Nov 1** pa → "Not yet valid"
- Pag **Nov 3** na → "Expired"

### 2. One-Time Use Only
- Pag na-scan na once = TAPOS NA
- Hindi na pwede ulitin
- Kahit same day pa

### 3. Exact Format Required
- Dapat EXACT ang format
- Case-sensitive sa "payout"
- Dapat lowercase ang "payout"

---

## 💡 Tips for Manual Entry

1. **Copy-Paste kung pwede**
   - Kung naka-type na sa message, i-copy na lang
   - Avoid typos

2. **Double-check bago i-submit**
   - Check user ID
   - Check date format
   - Check underscores

3. **Use today's date**
   - System checks kung today ba yung date
   - Kung hindi, rejected

4. **Keep records**
   - Note kung sino na-process
   - Para iwas duplicate attempts

---

## 🎯 Quick Reference

### Template:
```
payout_[USERID]_[YYYY-MM-DD]
```

### Real Example Today (Nov 2, 2024):
```
payout_123_2024-11-02
```

### Parts:
1. `payout` - keyword
2. `_` - underscore
3. `123` - user ID
4. `_` - underscore
5. `2024-11-02` - date (YYYY-MM-DD)

---

## 🆘 Troubleshooting

### "Invalid QR code format"
- Check kung may "payout_" sa umpisa
- Check kung may dalawang underscore
- Check kung tamang date format

### "QR code expired"
- Date ay past na
- Valid lang sa specific date na nakalagay
- Hindi na pwede gamitin

### "QR code already used"
- Na-scan na before
- One-time use lang
- Check payout history

### "Not yet valid"
- Date ay future pa
- Maghintay ng valid date
- System rejects early scanning

---

## 📞 Need Help?

Kung may problema pa rin:
1. Check console logs (F12 sa browser)
2. Verify user ID sa database
3. Check kung correct ang date
4. Try upload or camera scan instead

Remember: **Manual entry is backup lang kung hindi gumana ang scan!**
