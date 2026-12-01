---------------------------- MODULE BookRequest ----------------------------
(* A reader asks the library app for a book it does not have. The app answers
   "we'll tell you when it arrives". That sentence is the promise.

   The model keeps two truths side by side: the row the server stores (req) and
   what the reader is shown (sees). A journey breaks when the two drift apart
   and no move brings them back together.

   FIXED = FALSE is the app as first written, FIXED = TRUE has the two fixes. *)

CONSTANT FIXED

VARIABLES req,    \* the server row:       "none" | "open" | "arrived" | "declined"
          sees,   \* what the reader sees: "nothing" | "waiting" | "ready" | "sorry"
          push    \* the one notification: "unsent" | "sent" | "lost"

vars == <<req, sees, push>>

TypeOK == /\ req  \in {"none", "open", "arrived", "declined"}
          /\ sees \in {"nothing", "waiting", "ready", "sorry"}
          /\ push \in {"unsent", "sent", "lost"}

Init == req = "none" /\ sees = "nothing" /\ push = "unsent"

(* ---- the reader ---- *)

U_Ask == /\ req = "none"
         /\ req' = "open" /\ sees' = "waiting"
         /\ UNCHANGED push

\* The "My requests" screen. As first written it only loads requests that are
\* still open, so an answered request shows nothing new.
U_OpenMyRequests ==
    /\ req # "none"
    /\ sees' = IF req = "open" THEN "waiting"
               ELSE IF ~FIXED THEN sees
               ELSE IF req = "arrived" THEN "ready" ELSE "sorry"
    /\ UNCHANGED <<req, push>>

(* ---- someone else: the librarian ---- *)

O_LibrarianGetsIt == /\ req = "open" /\ req' = "arrived" /\ UNCHANGED <<sees, push>>
O_LibrarianSaysNo == /\ req = "open" /\ req' = "declined" /\ UNCHANGED <<sees, push>>

(* ---- the system on its own ---- *)

S_Notify == /\ req \in {"arrived", "declined"} /\ push = "unsent"
            /\ push' = "sent"
            /\ sees' = IF req = "arrived" THEN "ready" ELSE "sorry"
            /\ UNCHANGED req

(* ---- things going wrong ---- *)

\* The notification is sent once and never retried.
X_PushLost == /\ req \in {"arrived", "declined"} /\ push = "unsent"
              /\ push' = "lost"
              /\ UNCHANGED <<req, sees>>

\* The book is pulled after it arrived. As first written nobody tells the reader.
X_BookWithdrawn == /\ req = "arrived"
                   /\ req' = "declined"
                   /\ sees' = IF FIXED THEN "sorry" ELSE sees
                   /\ UNCHANGED push

(* ---- honest ends: the promise was kept, or the reader was told it won't be ---- *)

End_Kept == req = "arrived"  /\ sees = "ready" /\ UNCHANGED vars
End_Told == req = "declined" /\ sees = "sorry" /\ UNCHANGED vars

Next == \/ U_Ask \/ U_OpenMyRequests
        \/ O_LibrarianGetsIt \/ O_LibrarianSaysNo
        \/ S_Notify
        \/ X_PushLost \/ X_BookWithdrawn
        \/ End_Kept \/ End_Told

Spec == Init /\ [][Next]_vars

(* ---- what the reader must never be shown ---- *)

NoLie == sees = "ready" => req = "arrived"
=============================================================================
