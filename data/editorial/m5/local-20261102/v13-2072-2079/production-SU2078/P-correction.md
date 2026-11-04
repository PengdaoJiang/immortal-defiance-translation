# SU2078 P source-patch evidence correction

Producer /root/draft_unit_2075; 2026-11-04 UTC. This is a correction to my factual evidence statement, not a translation revision or adjudication. The original P/P2 artifacts remain unchanged.

I acknowledge that my SU2078 producer.md statement, “All 60 paragraph patch arrays individually empty,” is false. I have recorded the correction here. The source-verification.json originally delivered checks decoded object equality only; it does not report empty patch arrays and cannot support that statement.

I have now individually checked all60 paragraph patch arrays in the recovered source extraction and compared P49 to the formal retained generated source in data/source/history/paragraphs-BFB1F7BD9B4C.jsonl. P49 is the sole patch-bearing paragraph. The other59 arrays are empty. P49 has PATCH-PUNCT-0002, adding the closing dialogue quote immediately after 走…… and before 王林眼中的泪水. Recovered and formal P49 objects are exactly equal.

Exact P49 source:
- Diplomatic SHA256 A038AE541C65F9E64900B62D9C6A40EB0FA019F3D0320CC1C3E52364859B1CDF.
- Critical SHA256 2D9A0EFFB9583D028C0AC5BC3352AD90C087D00CF67039ED50E2AD5CE644BD1E.
- Source line126881.
- Diplomatic: “婉儿，我是王林，我们是夫妻，让我来带你走……王林眼中的泪水，更多了，他望着李慕婉，他等了数千年，只为这一天。
- Critical: “婉儿，我是王林，我们是夫妻，让我来带你走……”王林眼中的泪水，更多了，他望着李慕婉，他等了数千年，只为这一天。

The P and P2 English already close the quotation after “Let me take you away...” and then narrate Wang Lin's tears and gaze. They correctly follow the critical boundary. P49's segment is identical in original P and current P2. No translation change is needed or made; P2 retains SHA256 FD28C24A32E3D220B427FCDFFEF2083B97191AF8A3D1EFA75201D8E220AB9083. Unit critical binding A50A83BD91349CAB09868CE9C57B167FC4B697BC73CCD0FE795247AF21549B08 remains correct.

This correction also supersedes my later SU2079 producer.md shorthand “Unlike2075–78, this unit has paragraph patches” insofar as it falsely includes2078 as patch-free. SU2079's own P67/P84 patch findings remain correct and unchanged. I am not asserting a new patch inventory for2075–77 in this addendum.

Original SU2078 producer.md remains byte-for-byte unchanged, SHA256 3D08E481E1AC84283157BF6EEA2819FB7D415E8924CEFDC6C5081CAFFC495329. Original source-verification.json remains SHA256 49DE1A7E351A22E48736B1BEAA35346550F70F2F8B7DAFB80D770CAC0E38763B. Original SU2079 producer.md remains SHA256 A4695E6B08EF0C8F77AC05DE289E286637B4B33EC0FB3FC97CEE1D0099CE45CE.

For subsequent factual reporting I will inspect paragraph patch arrays directly, rather than infer their contents from the unit-level array or object-equality result. No formal repository changes, Chinese source changes, P2 prose changes, acceptance decisions or new role claims were made. Root may retain this addendum alongside the original evidence for independent A consumption.
