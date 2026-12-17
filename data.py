# Made-up records: (id, date, equipment, problem, root cause, fix, result)
W = "Tablet weight variation"
P3, P1, C2 = "Tablet Press 3", "Tablet Press 1", "Coating Pan 2"
CASES = [
 ("DEV-001","2026-01-12",P3,W,"Suspected operator error","Operator retraining","FAILED"),
 ("DEV-002","2026-03-04",P3,W,"Suspected wrong speed","Reduced turret speed","FAILED"),
 ("DEV-003","2026-04-19",P3,W,"Worn feeder paddle","Replaced feeder paddle","WORKED"),
 ("DEV-004","2026-02-08",P1,W,"Poor granule flow","Tightened granule size limits","WORKED"),
 ("DEV-005","2026-05-22",P1,"Tablet capping","Granules too dry","Adjusted drying endpoint","WORKED"),
 ("DEV-006","2026-06-15",P3,"Tablet hardness low","Compression force drift","Recalibrated force sensor","WORKED"),
 ("DEV-007","2026-07-02",C2,"Uneven coating","Blocked spray nozzle","Manual nozzle wipe","FAILED"),
 ("DEV-008","2026-08-11",C2,"Uneven coating","Blocked spray nozzle","Nozzle cleaning step after each batch","WORKED"),
 ("DEV-009","2026-09-03",P1,W,"Bent lower punch","Replaced punch and added punch inspection","WORKED"),
 ("DEV-010","2026-10-27",C2,"Coating colour mismatch","Poor suspension mixing","Set minimum mixing time","WORKED"),
]

def as_text(c):
    i, d, e, p, cause, fix, result = c
    return f"Case {i} on {d}, {e}. Problem: {p}. Root cause: {cause}. Fix: {fix}. Outcome: fix {result}."
