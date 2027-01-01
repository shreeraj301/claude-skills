Target: Password reset flow
User: Locked-out customer
Goal: Regain account access within 60 seconds
Stage: flow

## Blocking
- **Observe:** After requesting a reset link, the screen does not state which email address was sent the link or offer a Resend action. **Impact:** Users with multiple work emails do not know which inbox to check. **Option:** Display a masked email address and a 30-second Resend control.

## Open questions
- Does security policy allow showing a masked address on unauthenticated screens?
