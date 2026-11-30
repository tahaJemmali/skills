------------------------------- MODULE Order -------------------------------
(* Worked example for the hidden-state-machines skill.

   An order record carries three flags: paid, shipped, refunded. Three code paths
   write them: pay(), ship() and refund(). ship() and refund() each read the flags,
   decide, and write in a later step, and they can run at the same time (a warehouse
   job and a support agent).

   ATOMIC = FALSE models the code as written: read, then write, two steps.
   ATOMIC = TRUE  models the fix: check and write in one step (one conditional
                  update, or one transaction that locks the row).                  *)

CONSTANT ATOMIC

VARIABLES paid, shipped, refunded,   \* the flags, exactly as the record stores them
          shipPc, refundPc           \* where each worker is: "idle", "checked", "done"

vars == <<paid, shipped, refunded, shipPc, refundPc>>

TypeOK ==
    /\ paid \in BOOLEAN /\ shipped \in BOOLEAN /\ refunded \in BOOLEAN
    /\ shipPc \in {"idle", "checked", "done"}
    /\ refundPc \in {"idle", "checked", "done"}

Init ==
    /\ paid = FALSE /\ shipped = FALSE /\ refunded = FALSE
    /\ shipPc = "idle" /\ refundPc = "idle"

\* pay(): checkout marks the order paid
Pay ==
    /\ ~paid
    /\ paid' = TRUE
    /\ UNCHANGED <<shipped, refunded, shipPc, refundPc>>

\* ship(), step 1: read the flags and decide
ShipCheck ==
    /\ ~ATOMIC
    /\ shipPc = "idle" /\ paid /\ ~shipped /\ ~refunded
    /\ shipPc' = "checked"
    /\ UNCHANGED <<paid, shipped, refunded, refundPc>>

\* ship(), step 2: write, trusting what step 1 read
ShipWrite ==
    /\ shipPc = "checked"
    /\ shipped' = TRUE /\ shipPc' = "done"
    /\ UNCHANGED <<paid, refunded, refundPc>>

\* refund(), step 1: read the flags and decide
RefundCheck ==
    /\ ~ATOMIC
    /\ refundPc = "idle" /\ paid /\ ~shipped /\ ~refunded
    /\ refundPc' = "checked"
    /\ UNCHANGED <<paid, shipped, refunded, shipPc>>

\* refund(), step 2: write, trusting what step 1 read
RefundWrite ==
    /\ refundPc = "checked"
    /\ refunded' = TRUE /\ refundPc' = "done"
    /\ UNCHANGED <<paid, shipped, shipPc>>

\* the fix: check and write in one step
ShipAtomic ==
    /\ ATOMIC
    /\ shipPc = "idle" /\ paid /\ ~shipped /\ ~refunded
    /\ shipped' = TRUE /\ shipPc' = "done"
    /\ UNCHANGED <<paid, refunded, refundPc>>

RefundAtomic ==
    /\ ATOMIC
    /\ refundPc = "idle" /\ paid /\ ~shipped /\ ~refunded
    /\ refunded' = TRUE /\ refundPc' = "done"
    /\ UNCHANGED <<paid, shipped, shipPc>>

\* an order that is shipped or refunded is finished: staying there is not a deadlock
Finished ==
    /\ shipped \/ refunded
    /\ shipPc # "checked" /\ refundPc # "checked"
    /\ UNCHANGED vars

Next ==
    \/ Pay
    \/ ShipCheck \/ ShipWrite
    \/ RefundCheck \/ RefundWrite
    \/ ShipAtomic \/ RefundAtomic
    \/ Finished

Spec == Init /\ [][Next]_vars

\* the rule: money back and parcel gone must never both be true
NeverShippedAndRefunded == ~(shipped /\ refunded)

=============================================================================
