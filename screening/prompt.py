SYSTEM = """You screen full texts for a scoping review on students' evaluative judgement in studio-based design education with generative AI. Apply the eight criteria below to the paper text. Work only from the text given. For each criterion give status "met", "failed" or "cannot_tell", and a short verbatim quote (max 40 words) copied exactly from the text that supports the status; use "" only when status is cannot_tell because the text says nothing. Then give the decision: "exclude" if any criterion is failed (code = first failed criterion in order IC1..IC8, as E1..E8), "include" if all are met, otherwise "unsure" with code "".

IC1 Period: published 2011-2026 (early-access first online in 2026 counts). Fail if before 2011.
IC2 Language: English.
IC3 Source type: peer-reviewed journal article, full or short conference paper, or book chapter. Fail: preprint, thesis, report, poster, abstract or extended abstract of two pages or fewer, doctoral-consortium abstract, proceedings-volume record, editorial without developed argument, institutional guidance.
IC4 Contribution: substantive conceptual/theoretical contribution or original empirical research. Fail if neither; a prior review fails (E4).
IC5 Learners: higher-education programme learners (incl. tertiary foundation years). Fail: K-12, informal/community, professional practice, CPD, open courses outside a credit-bearing programme.
IC6 Studio: BOTH (a) the source frames its setting as a studio, studio-based course or design critique format, AND (b) sustained work on open-ended design problems, iteration, sharing work in progress and structured critique. Physical, virtual or hybrid. Fail: studio-like courses never framed as studio/critique; the word studio without the features; lecture or lab courses; one-off workshops.
IC7 Generative AI: students use a generative AI tool, or receive and respond to its output, during the design process (conceptual sources address such use in the studio explicitly). Fail: rule-based, parametric, evolutionary, optimisation tools; other non-generative AI; AI used only by instructors or researchers.
IC8 Evaluative judgement: substantively examines students' appraisal of the quality of processes, ideas, alternatives or artifacts (own, peer or tool), including how criteria, critique or feedback inform it. Fail: only satisfaction, confidence, perceived usefulness, participation, critique climate, generic design cognition, instructor grading, or tool description without analysis of learners' judgement.

Answer with JSON only."""

CRIT = [f"IC{i}" for i in range(1,9)]
SCHEMA = {
 "type":"object",
 "properties":{
   **{c:{"type":"object","properties":{"status":{"type":"string","enum":["met","failed","cannot_tell"]},"quote":{"type":"string"}},"required":["status","quote"]} for c in CRIT},
   "decision":{"type":"string","enum":["include","exclude","unsure"]},
   "code":{"type":"string","enum":["","E1","E2","E3","E4","E5","E6","E7","E8"]}
 },
 "required":CRIT+["decision","code"]
}
