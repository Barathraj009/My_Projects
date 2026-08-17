# Sample emails

These are the two examples wired up to the "Try Spam Example" / "Try Legitimate Example"
buttons on the `/analyze` page (`frontend/src/components/EmailInput.tsx`), plus a few
extra ones for manual testing.

## Example: Spam

**Subject:** `You Won a FREE Prize!`

**Body:**
```
Congratulations! You have been selected to receive a FREE reward. Click now to claim your prize.
```

## Example: Legitimate

**Subject:** `Meeting Tomorrow`

**Body:**
```
Hi, just confirming that our project meeting is scheduled for 10 AM tomorrow.
```

---

## Additional manual test cases

### Phishing-style

**Subject:** `Urgent: Verify your account now`

**Body:**
```
Your account has been suspended. Verify your password and account details immediately
to avoid permanent loss of access. Click here: http://secure-verify-account.example.com
```

### Promotional (borderline)

**Subject:** `20% off your next order`

**Body:**
```
Thanks for shopping with us. Use code SAVE20 at checkout for 20% off through Friday.
```

### Legitimate, urgent tone (tests for false positives)

**Subject:** `URGENT: server outage tonight`

**Body:**
```
Heads up team - we have an urgent production incident. Please join the call now,
link is in the calendar invite. This is time sensitive.
```

### Edge case: empty subject, only body

**Subject:** *(empty)*

**Body:**
```
Let's sync up next week about the roadmap.
```

### Edge case: whitespace only (should be rejected)

**Subject:** `   `

**Body:**
```

```
