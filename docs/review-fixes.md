# Corrections from the grammar review

The first review of *Praktinė bendrinės lietuvių kalbos gramatika* (2024) covered 166 findings. IDs follow the original review order. Page numbers refer to the printed book, with the cover at page 0. The follow-up review and the fidelity review are recorded below.

## Installer and source tools

| ID | File | Fix |
|---|---|---|
| 001 | [install.sh](../install.sh) | Checked link targets and recorded the origin and contents of each installed copy. Updates and removal preserve foreign paths, legacy installations and locally edited copies. Concurrent runs serialize, and replacements are staged before either destination changes. |
| 008 | [Form checker](../tools/check_forms.py), [phrase checker](../tools/check_phrases.py), [finder](../tools/find_in_book.py) | Used raw PDF text to recover word boundaries. Both checkers require complete words on one page and rejoin words split by line-end hyphens. The finder preserves `plain.txt` line numbers and labels uncertain matches. |
| 027 | [Shared emphasis parser](../tools/book_text.py) | Fixed italic-example detection after bold headings and in both nesting orders. The checkers now read the whole example in `***Jaunystėje** turėjome daugiau pasiryžimo*`. |
| 028 | [check_phrases.py](../tools/check_phrases.py) | Limited the `[+]` exemption to the marked example or phrase piece. Other examples on the same line are still checked. |
| 029 | [fetch-source.sh](../tools/fetch-source.sh) | Downloaded to a private temporary file, checked it with `pdfinfo` and verified its end-of-file marker before publishing it by rename. Interrupted transfers and invalid responses preserve the existing PDF. |
| 030 | [render_page.sh](../tools/render_page.sh) | Keyed page images by the SHA-256 digest of the PDF being rendered. A replacement PDF gets its own cache even when its timestamp is identical. |
| 031 | [render_page.sh](../tools/render_page.sh) | Gave each rendering process a private working directory and published each completed PNG by rename. Concurrent readers can request the same page. |
| 111 | [decode.py](../tools/decode.py) | Treated a terminal form feed as the end of the last physical page. Kept interior and final blank pages, including the divider on printed p. 117. |
| 112 | [render_page.sh](../tools/render_page.sh) | Parsed zero-padded numbers as decimal and checked the physical page range before converting the number. Pages 09 and 010 now render as 9 and 10. |

## Core proofreading rules

The quick checks and detailed rules now use the same examples and qualifications. The entries on *pusė* and countable plural-only nouns also apply to the numeral reference. [Core skill](../lithuanian-grammar/SKILL.md) · [Numerals](../lithuanian-grammar/references/numerals.md)

| ID | Printed pages | Fix |
|---|---|---|
| 002 | 140, 175, 179–182 | Used declension to select the vocative in both quick checks and the noun reference. Distinguished broli from širdie and žvėrie, and gave the common-noun patterns vyre, vairuotojau and broliuk. |
| 003 | 493, 496, 526–527, 535–537 | Limited the genitive of direct negation to an otherwise accusative object. Added dative tokiam sprendimui nepritarė and the accusative sutartį with remote negation. Updated the case index. |
| 004 | 214, 219–220 | Distinguished agreeing pronouns from the fixed possessives mano, tavo and savo and from relatives whose case comes from their own clause. |
| 005 | 575, 589 | Revised the core skill, README and reference explanations of peripheral meanings. A fixed expression such as priėjome prie išvadų can be peripheral because its use is restricted. |
| 006 | 512, 605–606 | Marked the nominative *Vaikai parėjo laimingi* with `[+]` as the supplied correction to the starred *Vaikai parėjo laimingais* on p. 512. The direct object controls the accusative in *duris paliko praviras*. |
| 007 | 685–686, 728–729, 747 | Distinguished an ordinary prenominal participial attribute from a detached phrase giving a reason. Preserved the comma in Išgąsdinti laisvės, mes dar nesuprantame… and restored suręstas in the attribute examples. |
| 013 | 549, 568, 594 | Separated accusative-governing apie and per from their use as quantity particles. Preserved the governed genitive in Per šimto eurų tam nepakaks. |
| 014 | 537, 580 | Added su plus instrumental alongside the bare instrumental for tools and transport, including su pieštuku and su visuomeniniu transportu. |
| 015 | 522 | Added the nominative frequency pattern kas metai alongside accusative kas rytą in the core skill and case index. |
| 016 | 421 | Gave pusė its own row in both numeral tables. It takes genitive singular for part of one unit and genitive plural for part of a group, as in pusė visų dūrinių. |
| 017 | 172–173, 206 | Restricted plural numerals to countable units. Distinguished dveji metai from the mass noun klijai in the core skill, noun notes and numeral reference. |
| 018 | 505 | Kept masculine plural as the usual mixed-subject agreement and added nearest-subject agreement for a preceding predicate, as in nuvalytos ir gatvės, ir šaligatviai. |
| 019 | 242, table 53 | Added the first-conjugation -ia pattern and its stem alternation in verčiu, verti, verčia, verčiame, verčiate. |
| 020 | 563–564 | Extended the account of pas to animals and distinguished the peripheral inanimate location pas krosnį from the main uses. |
| 021 | 272 | Specified the usual personal genitive before dėka for a favourable result and the secondary, non-official order Dėka tėvų. |
| 022 | 687 | Described neutral modifier placement and added attested alternatives with coordinated prepositional, genitive and agreeing modifiers. Qualified the repeated order rules. |
| 023 | 100–101, 733–734 | Allowed a final quantity word for focus, yes/no questions marked by intonation and a final interrogative in Ropę rovė kas? |
| 024 | 631 | Added the dash between a subject clause and a nominal predicate, illustrated by Kas ryžosi pasipriešinti represijoms – didvyriai. |
| 025 | 658 | Distinguished separate explanations from equal attributes with one opening comma. Restored Menkesnius, t. y. antro sėjimo rugius in the detailed guidance. |
| 026 | 660, 697 | Distinguished integrated comparisons from appositive and explanatory readings that admit commas, including Žvėris, kaip vilkas and lyg tarp kitko. |
| 110 | 506–507 | Kept singular adjective or participle agreement as the usual choice for polite jūs addressed to one person. Added the book’s rare plural in Dėde, ar jūs būtumėt norėję… |

## Topic references

### [Address, parentheticals and lists](../lithuanian-grammar/references/address-parentheticals-lists.md)

| ID | Printed pages | Fix |
|---|---|---|
| 032 | 643 | Restored Ak tu šelme and explained why tu belongs to the address with first-person nelaukiau. |
| 033 | 652 | Restored masculine accusative patį to agree with karštį. |
| 034 | 656–657 | Restored vos keletą and neįskaitant kelionės laiko tarp uostų in the example and case note. Used priešingai nei as printed in the examples on p. 657. |
| 035 | 660 | Restored plural kokie to agree with aštrūs spygliai. |
| 036 | 657 | Identified močiute and mama as instrumental and both duration phrases as accusative. Explained the internal genitive minučių. |
| 113 | 643 | Restored mielieji in both examples, Ei jūs as two words, and the full form priekyje. |
| 114 | 645 | Restored Apytiksliais duomenimis in the source-attribution example. |
| 115 | 648 | Separated the two words in the species name gulbė giesmininkė. |
| 116 | 651 | Separated na na in both the interjection list and its punctuation example. |
| 117 | 654 | Restored the single numeral šešiasdešimt in the distance example. |
| 118 | 658 | Restored antro sėjimo and explained the single opening comma in the equal-attribute reading. |
| 119 | 665 | Restored lininių in the example about linen and woollen threads. |

### [Adjective and adverb formation](../lithuanian-grammar/references/word-formation-adjectives-adverbs.md)

| ID | Printed pages | Fix |
|---|---|---|
| 093 | 394 n. 207, 428 | Restored the adjective maželis with short e in the diminutive synonym list. |
| 094 | 430–432 | Sorted the adjectives by the book’s meanings. Dievotas and skubotas now illustrate internal qualities, while dramblotas and grūdėtas illustrate resemblance. |
| 095 | 431 n. 327 | Limited the dictionary note to the attested -inuotas examples kalkiniuotas, minklinuotas and riebalinuotas. |
| 096 | 449 | Distinguished the collective suffix -tas in ketvertas from -etas in trejetas and aštuonetas. |
| 097 | 452 n. 373 | Removed the author’s phrase iš tikrųjų from the list of fused adverbs. |
| 098 | 437 nn. 340, 342–343 | Distinguished rare prie-/pro- adjectives from uncharacteristic pa- derivatives and attached the dictionary labels to the individual forms. |
| 155 | 430 | Identified kalbėti as the verb behind kalbus and contrasted its unchanged root with the vowel change in atsparus. |
| 156 | 441 n. 349 | Translated the compound’s possible second element as a verb stem without a suffix. |

### [Adjectives](../lithuanian-grammar/references/adjectives.md)

| ID | Printed pages | Fix |
|---|---|---|
| 037 | 192 | Separated masculine and feminine relational-adjective vocatives, including feminine gintarinė → gintarine. |
| 038 | 191–192 | Explained neuter predicates as general assessments, including Medus – skanu, and removed the restriction against nouns in the clause. |

### [Adverbs, particles and conjunctions](../lithuanian-grammar/references/adverbs-particles-conjunctions.md)

| ID | Printed pages | Fix |
|---|---|---|
| 039 | 291 | Rebuilt the quantity and degree cell from table 77, removing mažkone and the unrelated entries. |
| 120 | 290 | Restored tu tartum as the source for tartum alongside tu tarsi for tarsi. |
| 121 | 292–293 | Assigned comparative daugiau nei to nei and retained the negation examples under ne. |
| 122 | 295 | Restored the attached imperative tebūna beside tebūnie. |

### [Agreement](../lithuanian-grammar/references/agreement.md)

| ID | Printed pages | Fix |
|---|---|---|
| 040 | 510 | Identified the genitive nouns parduotuvių and fragmentų as the source of predicate gender. |
| 041 | 515 | Distinguished the three women named from the mixed comparison group underlying masculine darbuotojai. |
| 123 | 506 | Joined the prefix and stem in įvertindami. |

### [Case usage](../lithuanian-grammar/references/case-usage.md)

| ID | Printed pages | Fix |
|---|---|---|
| 042 | 532, 604 | Explained that deverbal nouns can change the governed case, using mylėti savo šalį and meilė savo šaliai. |
| 043 | 539 | Identified nešina, vedinas and velkinas as deverbal adjectives. |
| 124 | 524 | Restored the two-word institutional name „Meno genas“. |
| 125 | 528 | Highlighted genitive Valandų in Valandų valandomis. |
| 126 | 542–544 | Restored the printed forms sveikom kojom, kišenėse, naujoje eilutėje and Pirmoje nakties pusėje. |

### [Direct speech, quotations and text](../lithuanian-grammar/references/direct-speech-and-text.md)

| ID | Printed pages | Fix |
|---|---|---|
| 044 | 702 | Distinguished the dash between quoted turns in running text from the opening dash of a new-line dialogue turn and allowed a narrator-led opening. |
| 045 | 709–710 | Replaced the quotation containing a comma between subject and predicate with the book’s Kaip jo pasakyta example. |
| 046 | 718, 726, 731 | Restored the printed word boundaries in per šventes, ne pirmieji and su skaudančia širdimi. |
| 047 | 720 | Distinguished a single dash introducing a final afterthought from paired dashes around an internal addition. |
| 048 | 728–729 | Separated genuinely condensed attributes with understood būdamas from full participial phrases such as Užkalbinti, vaikai … . |
| 127 | 708 | Qualified the statement about conjunction placement when a quotation supplies a subordinate clause. |
| 128 | 103, 105–106 | Allowed the theme to be implicit and illustrated a rheme-only utterance with Patrauklus karininkas! |
| 129 | 721 | Identified išrinktasis as a definite passive participle within the broader category of adjective-like words. |
| 130 | 722, 724 | Kept bet and tačiau under adversative conjunctions and moved the be to example to additive parentheticals. |
| 131 | 731 | Removed the spurious combination irgi ir and distinguished unexpanded particle constructions from condensation. |
| 132 | 732 | Attributed regular instrumental government to nouns and explained the adjectival instrumental through the understood noun. |

### [Noun formation](../lithuanian-grammar/references/word-formation-nouns.md)

| ID | Printed pages | Fix |
|---|---|---|
| 012 | 341, 383 | Reconciled the noun and stem guides. Both now show retention in mokymasis and apsipirkimas and loss in įkurtuvės. |
| 102 | 182 Table 14, 383 | Classified feminine nouns such as užduotis as i-stems, with genitive užduoties, in accordance with the declension table. |
| 103 | 387–388, 404 | Distinguished agent pairs with feminine -a, including -tojas/-toja, from those with feminine -ė, including -ininkas/-ininkė. |
| 104 | 359 | Documented the place-denoting suffix -ovė with ramovė, šventovė and tvirtovė. |
| 160 | 407 n. 246 | Defined ražiena as a harvested field with stubble and marked it as the exception to the usual -iena gloss. |
| 161 | 425–426 | Corrected the surname example to show two masculine names, Bložė and Bložys, yielding one feminine form, Bložytė. |

### [Noun forms](../lithuanian-grammar/references/nouns.md)

| ID | Printed pages | Fix |
|---|---|---|
| 009 | 181 | Replaced the blanket second-declension vocative rule with mama and ponia unchanged, bitė → bite and marti → marčia. |
| 051 | 179–181 | Assigned elni and its corpus count to elnias, separately from velnie and velniau for velnias. |
| 052 | 167–168 n. 49 | Recorded the standard masculine agreement of amplua and attributed the feminine recommendation to the textbook cited in note 49. |

### [Participles](../lithuanian-grammar/references/participles.md)

| ID | Printed pages | Fix |
|---|---|---|
| 053 | 156, 262 | Moved miegamasis under present passive derivatives and identified iškviesta as the past participle accompanying the substantivized adjective greitoji. |
| 054 | 264 | Replaced the statement that pusdalyvis is uninflected with its actual distribution by gender, number and case. |
| 055 | 268 | Distinguished the separate-agent adverbial pasirašius from shortened feminine pasirašiusi in the book’s same-subject example. |
| 133 | 253–254 | Clarified that the politician performs the participle’s action of taking the bribe and undergoes the main action of detention. |

### [Preposition forms and cases](../lithuanian-grammar/references/prepositions.md)

| ID | Printed pages | Fix |
|---|---|---|
| 136 | 275 | Corrected the accusative count to more than twenty prepositions. |
| 137 | 273, 280 | Distinguished the attested vietoje jo on p. 273 from the stricter order in table 72 on p. 280. |

### [Prepositions from anot to paskui](../lithuanian-grammar/references/preposition-usage-1.md)

| ID | Printed pages | Fix |
|---|---|---|
| 056 | 549 | Restored atsisakė in the approximate-quantity example and identified the verb as the governor of the genitive. |
| 057 | 564–565 | Added the missing manner sense of paskui and paskum, its two source examples and the cross-reference to po with genitive. |
| 134 | 551 | Restored the three-word parenthetical Be kita ko. |
| 135 | 562 | Restored pagal žmoną in the example comparing the man with his wife. |

### [Sentence parts](../lithuanian-grammar/references/sentence-parts.md)

| ID | Printed pages | Fix |
|---|---|---|
| 058 | 667 | Restored accusative-plural Kasdienines and šventadienines in both versions of the example. |
| 059 | 678, 726 | Removed Visi išvažiavo from the omitted-subject examples. Explained how predicate person identifies the subject in Imsiu ir nueisiu and cited the book’s explicit account of subject omission. |
| 060 | 681 | Restored the second-person plural verb buvote in the question addressed to Jūs. |
| 061 | 516, 680–681 | Identified esanti as the participial copula and sena jų svajonė as the nominal part. |
| 062 | 681, 688 | Kept buvo kompaktiškų apimčių as the genitive predicate and kept vidutinio ūgio žmogus under attributes. |
| 063 | 511, 671, 681 | Distinguished a neuter predicate from an impersonal sentence and identified viskas as the subject of viskas buvo gražu. |
| 064 | 515 | Replaced the claim of missing guidance with the temporary-role instrumental, the example šeimininke, ir aukle and the reference to p. 515. |
| 065 | 682 | Separated infinitives used as nominal predicates from the modal perception constructions namai matyti and garsai girdėti. |
| 066 | 671–672, 684 | Distinguished genitive passive agents such as šalnų from the genitive of quantity and the genitive of absence. |
| 067 | 685, 688 | Distinguished a citation-form name following a generic noun from a standalone title inflected as an object, using „Padangos tau“ and „Tris paršiukus“. |
| 068 | 694 | Restored feminine Gręžiodamasi with the subject ji and removed the repeated faulty example from the punctuation note. |
| 069 | 695 | Restored the full anniversary in Pažymint precedento neturintį karalienės valdymo 70-metį and removed the duplicate truncated example. |
| 070 | 695 | Separated the abstract purpose genitive from concrete pirštinių, whose purpose infinitive is understood. |
| 071 | 693 | Restored plural Aptarę to agree with the first-person plural verb sėdome. |
| 072 | 695 | Contrasted sentence-initial adverbial groups with a comma against the attested comma-free Gyvendamas plačiai ir išlaidžiai example. |
| 138 | 675 | Restored plural lentynas in the infinitive subject example. |
| 139 | 677 | Separated the two words of the quoted idiom „Nešti kudašių“. |
| 140 | 676 | Restored Miegoti palapinių miesteliuose … – tikra dievo dovana as the dash example and kept Rašyti atsiminimus with its own predicate. |
| 141 | 687 | Restored the diacritic in the infinitive ištekėti. |
| 142 | 691 | Separated be barzdos in the example and its punctuation note. |
| 143 | 692 | Kept namie under adverbs of place and Miške under the locative. |
| 144 | 694 | Classified daug and the two-word expression antra tiek as adverbial expressions of quantity. Restored the word boundary in the source example. |
| 145 | 695 | Identified pamatęs as the past active participle introducing the postverbal group. |

### [Sentence types](../lithuanian-grammar/references/sentence-types.md)

| ID | Printed pages | Fix |
|---|---|---|
| 073 | 611 | Joined the prefix to the optative verb in Teateinie and Terašai, while retaining the separate particle in Te dangus prapliumpa. |
| 074 | 619, 623 | Defined a one-member sentence by its single main constituent and distinguished impersonal predicates from nominative sentences such as Vakaras. |
| 075 | 623 | Assigned genitive to the quantified expression and retained the attested predicate forms daug and keletas. |
| 076 | 631 | Distinguished a hypothetical subjunctive condition from the indicative future in jeigu bus pasodinti. |
| 077 | 638 | Removed the fused spelling and retained vis dėlto in the conjunction list and examples. |
| 146 | 634 | Restored the idiom lyg mietą prarijęs. |

### [Special cases of government](../lithuanian-grammar/references/government-special.md)

| ID | Printed pages | Fix |
|---|---|---|
| 049 | 592 | Labelled the recipient’s change from dative to accusative and the gift’s change from genitive to instrumental. |
| 050 | 145 n. 31, 605 | Restored medžiotų in Vyrai renkasi medžiotų. Attributed the syntax chapter’s rare-use label and the morphology chapter’s description of the supine as obsolete in modern standard usage. |

### [Spelling](../lithuanian-grammar/references/spelling.md)

| ID | Printed pages | Fix |
|---|---|---|
| 010 | 66, 177, 188 | Replaced the blanket ban on final -ns with the history of kęs and gręš, and gave the standard genitives vandens and šuns. |
| 078 | 54–56, 59 | Exempted inherently soft j from the written softness marker and illustrated the hard/soft contrast before a back vowel with lapų and lapių. |
| 079 | 60–61 | Described vowel fronting after soft l or r as a pronunciation change and preserved the written ia in apeliantas and distiliatas. |
| 080 | 73–75, 94 | Replaced the pronunciation-based spelling instruction with the attested written j and v in rytoj, Vilniuj and sudiev. |
| 081 | 54, 59–61, 91, 93–94 | Limited final devoicing to paired voiced obstruents before a pause and distinguished voiced sonorants and connected speech. |
| 082 | 86–87 | Gave the joined compound spellings, including puoddangtis and dobillaukis, and removed the unsupported addition markers on iššokti and užžymėjo. |
| 083 | 63, 83 | Added ordinary native inflections with affricates, including svečių and gaidžio, alongside expressive words, their derivatives and loans. |
| 084 | 42–43, 167 | Restricted the -ė guidance to final long [eː] and gave tango and taksi as other indeclinable loans. |
| 147 | 59–62, 91–92 | Moved išdavė and užtarė to the voicing examples and retained rūpesčiai under place of articulation. |
| 148 | 87 | Included all three following consonants, s, t and d, in the rule for possible omission of p or b after m in speech. |
| 149 | 86–87 | Added the careful or emphatic pronunciation with a lengthened or doubled consonant, especially rr in keturratis and kontrrevoliucija. |
| 150 | 87, 139 | Identified the simplified double consonants in verb forms as occurring where a root meets a suffix. |
| 151 | 95–96 | Distinguished spoken syllable divisions such as lais-tau and o-a-zė from line-end hyphenation. |

### [Stems and affixes](../lithuanian-grammar/references/stems-and-affixes.md)

| ID | Printed pages | Fix |
|---|---|---|
| 085 | 133–134, 361, 386 | Restored į- in įteigti and įtaiga. Read diagram 5 by root family, grouping kančia with kenčia and kęsti, and mąstyti with mena, minti and mįslė. |
| 086 | 147 | Corrected the feminine necessity participle to -tina and supplied the pair keltinas, keltina. |
| 087 | 151, 437–438 | Qualified the part-of-speech rule and included the adjective bespalvis from the noun spalva. |
| 088 | 233–234 | Distinguished reflexive uses that make a verb intransitive from actions done for oneself that retain an object, such as pirktis namą. |
| 152 | 136 | Replaced “alleles” with the linguistic term “allomorphs” for ves-, ved- and vad-. |
| 153 | 147, 264, 266 | Named padalyvis the indeclinable adverbial participle and pusdalyvis the half-participle. |
| 154 | 156 | Restored feminine greitoji as the shortened form of greitoji pagalba ‘ambulance’. |

### [Verb formation](../lithuanian-grammar/references/word-formation-verbs.md)

| ID | Printed pages | Fix |
|---|---|---|
| 105 | 459–460 | Showed that boksuotis, giminiuotis and mėgautis acquire a reflexive marker when formed from boksas, giminė and mėgti. |
| 106 | 466–467 | Replaced unchanged vowels with attested alternations, including lenkti → lankstyti and riekti → raikyti. |
| 162 | 475, 479–480 n. 446 | Separated prefixation of already-reflexive keltis and peštis from the simultaneous formation illustrated by nusičiaudėti and prisivalgyti. |
| 163 | 478 n. 443 | Attached the usage-dictionary referral specifically to perpinti and retained the attested meaning “weave again”. |

### [Verb forms](../lithuanian-grammar/references/verbs.md)

| ID | Printed pages | Fix |
|---|---|---|
| 089 | 225–227 | Restricted structural stability to the relevant derivatives and supplied the book’s variable-suffix example raityti, raito, raitė. |
| 090 | 234–235 | Restricted the reflexive-only pattern to certain prefixed derivatives of intransitive verbs. |
| 091 | 238 | Restored kaip savo ausis to the future-tense example so that the quoted idiom supports the negative gloss. |
| 092 | 239 n. 73, 295 n. 96 | Attributed the authors’ tentative assessment of lai as a secondary standard variant to note 96. Reconciled the earlier dialectal label in both references and the summary. |

### [Word formation](../lithuanian-grammar/references/word-formation-basics.md)

| ID | Printed pages | Fix |
|---|---|---|
| 011 | 335–336, 373, 377 | Limited linking-vowel variation to attested forms across the three references and distinguished dienoraštis ‘diary’ from dienraštis ‘daily newspaper’. |
| 099 | 332, Table 3 | Separated the adjoining PDF table entries into the noun žol-ia-pjovė and the adjective vien-spalvis. |
| 100 | 337, 410 | Corrected the fifth-declension nominative to duktė, preserving dukter- in derivatives. |
| 101 | 371 n. 139, 377 | Marked puskvailis and pusžilis as LKŽe forms, qualified the table heading, and supplied the corresponding labels in the adjective examples. |
| 157 | 349–351 | Restored krovė as the base for krūva and explained that vowel pairs run from base to derivative, while the word examples list each derivative first. |
| 158 | 335 n. 55 | Gave both bases of naktipiečiai and located t → č in the second one, pietūs. |
| 159 | 353 n. 111 | Removed riešutmedis from the linking-vowel examples because its two variants differ in stress. |

### [Word order](../lithuanian-grammar/references/word-order.md)

| ID | Printed pages | Fix |
|---|---|---|
| 107 | 734, 737, 746 | Restored ne rytoj, nei prašomi, nei varomi and Ne šiemet in the word-order examples. |
| 108 | 658, 746 | Distinguished the quoted attested punctuation from the book’s prescribed closing comma in aukštaičių, arba rašto, kalbą. Marked the supplied correction and distinguished equal attributes on p. 658. |
| 109 | 738–739, 748 | Distinguished closely joined short appositions from short explanatory ones that take commas, including after pronouns. |
| 164 | 735 | Moved the emphasis to the sentence-final verbs in the two relevant examples and identified the separate adjective-focus pattern. |
| 165 | 629–630 | Replaced the claim that the book lacked clause-order guidance with a cross-reference to the discussion of subordinate-clause position on p. 629. |
| 166 | 738 | Added modifier scope as a reason for placing a genitive before an agreeing modifier and retained the compound-name exception. |

## Verification of the first review

All 29 regression tests passed. Run them with `python3 -I -m unittest discover -s tests`. The suite uses temporary homes for installer checks and local PDFs for extraction, rendering and download failures. It also checks nested Markdown emphasis and phrase matching with and without the raw extract. In a separate local transfer, interrupting a refetch at 131,072 bytes preserved the SHA-256 digest of the 6,347,273-byte source PDF.

The rebuilt extracts span all 758 physical pages. The word and phrase checkers ran on all 24 references. Every reference had zero stress marks. The word checker flagged all seven previously accepted fusions. On line 31272 of `plain.txt`, the finder confirmed *atskaitomybę sakė jis* and rejected *atskaitomybę sakė ji*.

The final checker run listed 2,390 word entries and 1,151 excerpts for human review. English table labels, morphemes printed separately, shortened quotations and excerpts that span two pages can all produce flags. The page images preserve the original typography for these checks.

## Follow-up review

The item numbers below refer to the follow-up report.

| Item | Fix |
|---|---|
| 1 | Gave Codex its own install in `$CODEX_HOME/skills` (default `~/.codex/skills`). An upgrade checks the former shared location. A pi-only operation moves a verified old Codex install while preserving its link or copied contents. If configured directories resolve to the same location, the installer identifies the conflict before making changes. [Installer](../install.sh) |
| 2 | Updated the quick checks and case index. *Tikėti* takes an accusative for an object of faith (p. 535) and an instrumental for words or stories one believes (p. 537). *Trukdyti* takes an accusative for someone whose time one takes up and a dative for someone one hinders (p. 598). [Core skill](../lithuanian-grammar/SKILL.md) · [Case index](../lithuanian-grammar/references/case-usage.md) |
| 3 | The phrase checker and finder compare raw words with their position in the layout. They give a page to inspect when a possible match crosses columns or extraction obscures a cell. On p. 204, *devynis* ends the masculine column before *vieną* and *dvi* start the feminine column. [Phrase checker](../tools/check_phrases.py) · [Finder](../tools/find_in_book.py) |
| 4 | A failed installer operation attempts rollback at every changed target. It reports the initiating error, identifies backups that need recovery, and cleans temporary directories where recovery succeeded. [Installer tests](../tests/test_install.py) |
| 5 | Cited p. 211 for the emphatic pronoun *pats* and p. 676 for the compound-subject example *Aš pats moku*. The subject-omission rule cites p. 726 and its example *Imsiu ir nueisiu* comes from p. 678. [Subject and predicate](../lithuanian-grammar/references/sentence-parts.md) |
| 6 | Added `--previous-checkout DIR` to update or remove verified copies and links after a checkout moves. A skipped target gives a recovery instruction and a nonzero exit status. [Installation instructions](../README.md#install) |
| 7 | Two-word examples with *be*, *to*, *a* or *it* now reach book lookup. The regression test flags *it vėjas* when absent, accepts *it buldogas* when present (book p. 267), and skips the English gloss *it is*. The verbs reference marks the two imperative endings *-im* and *-it* (p. 240) separately so the checker treats each as an ending. [Checker tests](../tests/test_book_checkers.py) |
| 8 | Extraction publishes all five products together. The checkers pin one generation and verify SHA-256 digests for its files and the available source PDF. A legacy extract remains readable during migration, and a rebuild can repair a damaged product. [Extraction](../tools/extract.sh) · [Book provenance](../tools/book_source.py) |
| 9 | Gave the PDF fixture letter spacing that distinguishes default and raw extraction. The renderer test pauses after a partial PNG write, checks the public path and compares every reader’s final bytes with a known complete render. [Source-tool tests](../tests/test_source_tools.py) |
| 10–11 | Added concise installer errors for an unset or unusable home directory and loops encountered while resolving an installation path. [Installer](../install.sh) |
| 12 | Both reference checkers report unreadable files and invalid UTF-8. The finder validates numeric line bounds and their order. [Checker tests](../tests/test_book_checkers.py) |
| 13 | The Markdown parser opens a code span only when another backtick run of the same length closes it. Italic examples following an unmatched run remain visible to the checkers. [Markdown parser](../tools/book_text.py) |
| 14 | Added the source ranges to the headings for competing adjective formations (pp. 428–437) and the quick case index (pp. 522–546). [Adjective formations](../lithuanian-grammar/references/word-formation-adjectives-adverbs.md) · [Case meanings](../lithuanian-grammar/references/case-usage.md) |

### Printed-page checks

All 36 distinct excerpts that the old checker accepted without an exact finder match were inspected on their 27 printed pages. Another 96 distinct excerpts flagged by the layout check were also compared with page images. These confirmed *Petrai, Kazlauskai* in one vocative cell (p. 180), *būdavau matytas* wrapped within one verb cell (p. 249), and lists of forms within individual participle cells (pp. 255, 261). The nouns reference now presents *mama* and *ponia* as separate examples from adjacent columns and explains the stress shift (pp. 181–182). [Nouns](../lithuanian-grammar/references/nouns.md)

The book illustrates the bare instrumental for a means on p. 537 and gives *su pieštuku* and *su visuomeniniu transportu* on p. 580. The cross-reference at the end of that paragraph marks the two constructions as synonymous for this use (p. 590). The skill marks only the register advice with `[+]`. It comes from VLKK, which says the construction with *su* is better suited to “free styles” (*laisviesiems stiliams*). [VLKK consultation 7596](https://www.vlkk.lt/konsultacijos/7596-dirbti-kompiuteriu)

### Follow-up verification

All 61 offline regression tests passed. The five rebuilt extracts span 758 physical pages each and match their manifest. Both checkers ran on all 24 references. Every reference had zero stress marks. The phrase checker reported 1,161 excerpts without a contiguous match, including shortened quotations and groups of morphemes. It separately reported 142 occurrences of the 131 distinct excerpts checked against page images.

With pi 1.6.0 and Codex 0.172.0, a Codex-only copy appeared solely in Codex. Installing all three copies gave pi one skill with zero collision warnings. A pi-only uninstall then removed the skill from pi while Codex still loaded its copy.

## Fidelity review

This review compared the core skill and all 24 references with the printed pages. The standard: each rule, its strength, its example and its page must match the book. The review recorded 343 findings, 11 of them high severity. The tables below list the corrections by file.

Three kinds of change run through all the files:

- Quotations have the book’s words and word order again. `...` marks an omission.
- Rules have the book’s own strength, such as “usually”, “often”, “sometimes” or “may be used”.
- Statements and examples that the book does not print are marked `[+]` or replaced by printed ones.

### High-severity findings

| File | Printed pages | Fix |
|---|---|---|
| [Noun forms](../lithuanian-grammar/references/nouns.md) | 164–165 | Separated a person of unknown sex, for whom both forms can be given, from a post named in the generic sense, which takes the masculine. |
| [Case usage](../lithuanian-grammar/references/case-usage.md) | 176 | Added the rule for the illative. It can serve vividness or precision in public communication and occurs in fixed phrases. Official documents use *į* plus accusative in free combinations (*į universitetą*). |
| [Prepositions from anot to paskui](../lithuanian-grammar/references/preposition-usage-1.md) | 558 | Restored *iš keliasdešimt savanorių*. |
| [Prepositions from per to virš](../lithuanian-grammar/references/preposition-usage-2.md) | 568, 572 | Restored *nė per aguonos grūdelį* and *po keliasdešimt centimetrų*. |
| [Sentence parts](../lithuanian-grammar/references/sentence-parts.md) | 746 | Added the book’s rule for the dash that marks an omitted copula. The file had said that the book gives no such rule. |
| [Address, parentheticals and lists](../lithuanian-grammar/references/address-parentheticals-lists.md) | 666 | Restored *proteguojame*. |
| [Direct speech, quotations and text](../lithuanian-grammar/references/direct-speech-and-text.md) | 731 | Limited the rule of no punctuation to parts joined by a connective conjunction. |
| [Word order](../lithuanian-grammar/references/word-order.md) | 743, 747 | Restored *neseniai atsikėlusį kaimyną* and *Be kepurės, lengvu švarku*. |
| [Adjective and adverb formation](../lithuanian-grammar/references/word-formation-adjectives-adverbs.md) | 354 | Replaced a supposed pattern of linking vowels with the book’s statement that this is a tendency, not a rule. |

### Other corrections

| File | Printed pages | Fix |
|---|---|---|
| [Core skill](../lithuanian-grammar/SKILL.md) | 175–182, 546, 643 | Replaced invented greetings and names with printed vocatives, such as *Pone Petrauskai* and *Mielas drauge*. |
| [Core skill](../lithuanian-grammar/SKILL.md) | 202–210, 501, 520–524, 532, 587, 685 | Replaced the invented numeral examples. Gave *pusantro* and decimal fractions separate rows, worded as in the numeral reference. |
| [Core skill](../lithuanian-grammar/SKILL.md) | 234 | Limited the passive in place of a reflexive verb to an action that cannot happen by itself and that only others can perform. |
| [Core skill](../lithuanian-grammar/SKILL.md) | 511 | Listed *tai, visa, visa tai, viskas* as the subjects that take a neuter predicate. The book does not list *kas*. |
| [Core skill](../lithuanian-grammar/SKILL.md) | 526–527, 536 | Added the peripheral accusative beside the genitive when an infinitive depends on a negated auxiliary verb. |
| [Core skill](../lithuanian-grammar/SKILL.md) | 649–650, 736 | Stated that commas around modal words are optional and that a sentence of existence typically puts the verb first. |
| [Noun forms](../lithuanian-grammar/references/nouns.md) | 163, 166, 168, 171, 179 | Made paired nouns agree with the noun they refer to. Described where dual relics occur and when inanimate nouns take a vocative. Restored the accusative *nedidelę ateljė*. |
| [Noun forms](../lithuanian-grammar/references/nouns.md) | 183–188 | Described the mixed nouns in *-is*, the recommended older genitive and instrumental forms, and the difference between the genders in the dative singular. |
| [Adjectives](../lithuanian-grammar/references/adjectives.md) | 191 n. 57, 195, 200 | Stated when the neuter is used. Allowed *blaivas* and *smailas* in free styles, with the u-stem forms preferred in official language. Named the *aukštėlesnysis* degree. |
| [Numerals](../lithuanian-grammar/references/numerals.md) | 173, 203–209, 216, 501, 523, 556 | Separated the book’s agreement rule for 1–9 from the supplied rule for compounds. Limited plural numerals to countable units and added the pronoun forms *keleri* and *abeji*. |
| [Pronouns](../lithuanian-grammar/references/pronouns.md) | 211–219, 511, 671, 692 | Completed the list of indefinite pronouns. Corrected the notes on *tamsta*, *pats* and *manas*. Replaced the relative-clause examples with printed ones. |
| [Verb forms](../lithuanian-grammar/references/verbs.md) | 224, 232–239, 244, 247, 250, 506 | Added the condition for avoiding a reflexive verb and the reported mood that some studies describe. Corrected the notes on *lai*, *tebūnie*, *būtumėt* and *dirbsimas*. |
| [Participles](../lithuanian-grammar/references/participles.md) | 156, 224, 250–254, 267, 531, 705 | Added the case of the subject of a *padalyvis*. Limited the *-ius-* suffix to the *sakyti* type. Described shortened endings as a tendency of speech. |
| [Stems and affixes](../lithuanian-grammar/references/stems-and-affixes.md) | 128–129, 135–138, 141, 148 n. 38, 150–152, 157–158 | Corrected the labels for metathesis, suppletion and the present-tense markers. Replaced the examples of adjectives in *-tin-* with printed ones. |
| [Spelling](../lithuanian-grammar/references/spelling.md) | 43, 66, 83–87, 135, 177 | Added the consonant changes that are written. Corrected the notes on nasal letters, contracted forms and shortened locatives. |
| [Case usage](../lithuanian-grammar/references/case-usage.md) | 518, 522–546, 589 | Restored the quotations. Placed each cross-reference with the example or meaning it belongs to. Stated what the book counts as peripheral. |
| [Preposition forms and cases](../lithuanian-grammar/references/prepositions.md) | 272, 275 n. 84, 276, 280–287, 549, 552, 568 | Corrected the conditions for *dėka*, *pusiau*, *viršum*, *arčiau* and quantity phrases with *apie* and *per*. Stated where *viduj, vidur, abigaliai* still occur. |
| [Prepositions from anot to paskui](../lithuanian-grammar/references/preposition-usage-1.md), [from per to virš](../lithuanian-grammar/references/preposition-usage-2.md) | 548–590 | Restored the quotations, headings and cross-references. Removed advice to consult usage notes that the table does not have. |
| [Special cases of government](../lithuanian-grammar/references/government-special.md) | 535, 594–606 | Corrected *apie* before a number, verbs of wearing, reciprocal pairs after *prašyti*, the government of international words, and adjunction (*noras tobulėti*). |
| [Agreement](../lithuanian-grammar/references/agreement.md) | 503–519 | Corrected the strength of agreement with the nearest noun, with quantity words and with polite *jūs*. Separated what the book calls systemic from what it leaves open for the instrumental. |
| [Sentence types](../lithuanian-grammar/references/sentence-types.md) | 611–614, 618–626, 630–637 | Corrected the accounts of incomplete commands, impersonal and nominative sentences, and comparative, attributive and added clauses with *kuris*. |
| [Sentence parts](../lithuanian-grammar/references/sentence-parts.md) | 670, 677–697, 747 | Corrected the accounts of the objective infinitive, participle predicates, appositions after the noun, concessive *kad ir* and *nors ir*, and detached phrases of reason or condition. |
| [Address, parentheticals and lists](../lithuanian-grammar/references/address-parentheticals-lists.md) | 643–661 | Separated inserted remarks (*įspraudai*) from other parentheticals. Tied the punctuation of explanatory parts to the type of introducing word. Restored the optional commas as printed. |
| [Direct speech, quotations and text](../lithuanian-grammar/references/direct-speech-and-text.md) | 702–718, 726–731, 748 | Corrected the accounts of a separate author sentence, quotations without an introductory verb, and the two layouts for a phrase that can be a parenthetical. |
| [Word order](../lithuanian-grammar/references/word-order.md) | 733–748 | Marked which positions are only partly fixed. Corrected the accounts of adverbials, appositions, moved explanatory parts and dashes. |
| [Adverbs, particles and conjunctions](../lithuanian-grammar/references/adverbs-particles-conjunctions.md) | 289–303 | Completed the conjunction pairs. Corrected the notes on *gi*, *nei*, *vos ne vos*, fillers, swear words and onomatopoeic words. |
| [Word formation](../lithuanian-grammar/references/word-formation-basics.md) | 338, 341–342, 349, 372–378 | Moved unlabelled variants out of the table of standard forms and marked forms cited from LKŽe. |
| [Noun formation](../lithuanian-grammar/references/word-formation-nouns.md) | 385–388, 395–406, 416–426 | Corrected the status of *-iškis*, *-iena*, *-(i)ukas*, *-(i)uvienė* and *brolėnas*, and the notes on compounds and foreign first elements. |
| [Adjective and adverb formation](../lithuanian-grammar/references/word-formation-adjectives-adverbs.md) | 428–438, 445–452 | Corrected the bases of *-ėtas*, *-iškas* and *-ingas*, the endings after prefixes, and the list of foreign prefixes. |
| [Verb formation](../lithuanian-grammar/references/word-formation-verbs.md) | 151, 290, 457–480 | Stated the position of *-si-* after a prefix. Corrected the accounts of prefixes that mark only a limit and of verbs missing from the dictionaries. |

### Misprints and contradictions in the book

The references keep the book’s statement and add a short note where a printed form is an apparent misprint or two pages disagree.

| Printed pages | In the book | Noted in |
|---|---|---|
| 66; 177, 188 | Word-final *-ns* is called impossible, yet *vandens* and *šuns* end in it. | [Spelling](../lithuanian-grammar/references/spelling.md) |
| 151; 437–438 | A prefix is said to make words only within one part of speech, yet *bespalvis* comes from *spalva*. | [Stems and affixes](../lithuanian-grammar/references/stems-and-affixes.md) |
| 183; 188 | The genders differ only in the dative singular, or in the genitive plural too. | [Noun forms](../lithuanian-grammar/references/nouns.md) |
| 187 | *o kamieno* for the a-stem | [Noun forms](../lithuanian-grammar/references/nouns.md) |
| 193, 197 | *šlapiuose* in the row of *didesnis*; *elemantaresnis* | [Adjectives](../lithuanian-grammar/references/adjectives.md) |
| 209; 449 n. 367 | *milijonasis* is called very rare, then quite frequent. | [Adjective and adverb formation](../lithuanian-grammar/references/word-formation-adjectives-adverbs.md) |
| 216 | *tiedvi* and *šiedvi* are listed both as preferred and as secondary forms. | [Pronouns](../lithuanian-grammar/references/pronouns.md) |
| 239 n. 73; 295 n. 96 | *lai* is called dialectal, then a secondary variant. | [Verb forms](../lithuanian-grammar/references/verbs.md) |
| 243 | *kartinio* for *dažninio* | [Verb forms](../lithuanian-grammar/references/verbs.md) |
| 282 | *aplink* “in meaning 3”, although the table does not number its meanings | [Preposition forms and cases](../lithuanian-grammar/references/prepositions.md) |
| 383, 402 n. 235, 404 | *ia kamieno* for nouns in *-tis*; *estas* among forms in *-is*; *dėdžiuvienė* under nouns in *-(i)us* | [Noun formation](../lithuanian-grammar/references/word-formation-nouns.md) |
| 480 n. 449 | *nužmogėti* is defined from LKŽe, then said to be missing there. | [Verb formation](../lithuanian-grammar/references/word-formation-verbs.md) |
| 503; 517 | Agreement with a personal pronoun is allowed, then limited to nouns. | [Agreement](../lithuanian-grammar/references/agreement.md) |
| 511 | *Visai tai* for *Visa tai* | [Agreement](../lithuanian-grammar/references/agreement.md) |
| 522, 525, 528 | cross-references to instrumental 15 and 16; *atsisakyto* for *atsisakyti* | [Case usage](../lithuanian-grammar/references/case-usage.md) |
| 541, 549 | a cross-reference to *apie* 1 (place) for a topic; the last meaning of *apie* numbered 1 instead of 5 | [Case usage](../lithuanian-grammar/references/case-usage.md), [Prepositions from anot to paskui](../lithuanian-grammar/references/preposition-usage-1.md) |
| 551 | the number 1.2 used twice under *dėka* | [Prepositions from anot to paskui](../lithuanian-grammar/references/preposition-usage-1.md) |
| 595 | *skardžiai* for *skradžiai* | [Special cases of government](../lithuanian-grammar/references/government-special.md) |
| 630 | *Darželio gėlės, kad gausiai žydėtų…* listed under cause | [Sentence types](../lithuanian-grammar/references/sentence-types.md) |
| 656 | *priešingai negu / ne* for *negu / nei* | [Address, parentheticals and lists](../lithuanian-grammar/references/address-parentheticals-lists.md) |
| 677 | All cardinal numerals are said to agree with their nouns. | [Sentence parts](../lithuanian-grammar/references/sentence-parts.md) |

### Verification of the fidelity review

All 61 tests passed. Both checkers ran on the core skill and all 24 references. Every reference had zero stress marks. Excerpts without a contiguous match in the book fell from 1,161 to 875 in the references and from 136 to 81 in the core skill. The rest are mostly lists of forms, endings and shortened quotations. Newly flagged sentences were looked up on their pages.

A script compared each finding, altered quotation and invented example with the corrected files. The word-level diff was then read in full. Two forms, *šaukiantis* and *šaukianti*, lost their `[+]` because p. 252 prints them. The other earlier additions keep the mark.

Low-severity findings had one reader. The long tables of case and preposition meanings (pp. 522–590) were compared with the extracted text, and only a few of their pages were viewed as images.

## Follow-up to the December 23 review

The follow-up checked 17 content findings against the printed pages of the 2024 edition. Ten corrections follow directly from the text or table layout. The age example applies the book’s rule to a new number and carries `[+]`.

| File | Printed pages | Correction |
|---|---|---|
| [Core skill](../lithuanian-grammar/SKILL.md) | 228–229, 525–526, 670, 683 | Limited the switch under direct negation to accusative objects. Kept the governed cases in *ieškoti pirštinių* and *rūpintis tėvais*. |
| [Core skill](../lithuanian-grammar/SKILL.md) | 527, 529, 535–536, 679 | Distinguished subject and object infinitives under negation. The peripheral case is accusative for the former and genitive for the latter. |
| [Core skill](../lithuanian-grammar/SKILL.md) | 178–180 | Specified the full vocative of *a*-stem proper names and included the short form *Vytuk*. |
| [Nouns](../lithuanian-grammar/references/nouns.md) | 180, 183–184 | Separated *ligonis* from the general plural pattern. It normally follows declension I in both numbers. |
| [Numerals](../lithuanian-grammar/references/numerals.md) | 173, 205–206, 620 | Moved the age example to plural numerals. For age 22, ✗ *dvidešimt dviejų metų* → ✓ *dvidešimt dvejų metų* [+]. Table 29 supplies *dvejų*. The printed compound example is age 75. |
| [Spelling](../lithuanian-grammar/references/spelling.md) | 84, 86 | Distinguished contraction in *nėra* from elision in *nesu*, *nesti*, *neiti* and *amžinatilsį*. |
| [Sentence parts](../lithuanian-grammar/references/sentence-parts.md) | 685–686, 688 | Restricted the punctuation rule to expanded agreeing attributes and added the unpunctuated infinitive example from p. 688. |
| [Lists](../lithuanian-grammar/references/address-parentheticals-lists.md) | 654–655 | Restored the end of the committee example. A colon can introduce a list within a continuing sentence. Dashes mark a parenthetical presentation. |
| [Text](../lithuanian-grammar/references/direct-speech-and-text.md) | 731, 748 | Described semicolons as a frequent choice for longer numbered items in running text. |
| [Prepositions, part 1](../lithuanian-grammar/references/preposition-usage-1.md) | 552–553, 590 | Returned the *apie* 2 synonym marker to the end of the first *dėl* 3 paragraph. |
| [Prepositions, part 2](../lithuanian-grammar/references/preposition-usage-2.md) | 573, 585, 590 | Matched the two *ties* 1.1 cross-references to their paragraphs. The *prie staliuko* paragraph stands alone. |

### Findings reconsidered

Four suggestions were optional clarifications. The numbered infinitive entries already distinguish the two constructions, the *ir* example follows the narrower usage on pp. 664 and 731, the ending for *palikuonis* matches DLKŽ on p. 183, and the historical account of dissimilation follows p. 83.

Two apparent inconsistencies originate in the book. Footnote 57 on p. 191 mentions the absence of a noun, yet its examples contain nouns and p. 192 gives *medus – skanu*. Page 563 points from *pagal* 8 to instrumental 11, while instrumental 13 points back on p. 541. The skill retains the printed readings.

### Review tools and tests

- [Batch edits](../tools/apply_edits.py) stage complete files and roll back earlier replacements on failure. Deletions require the full expected line. The [pipeline guide](pipeline.md#repeat-the-fidelity-review) explains the new format and recovery limits.
- [Quotation checks](../tools/check_findings.py) use the cited lines only. A quotation can cross a page break if it overlaps the named page.
- [Excerpt comparison](../tools/compare_excerpts.py) flags uncertain table order for visual review, gives attached citations precedence over heading ranges, and checks standalone words and headings. Earlier excerpt counts reflect the narrower scan used at the time.

All 86 tests passed with the book available. In a clean copy without the book, 85 passed and the printed-page check skipped. The [content tests](../tests/test_skill_content.py) protect 14 selected examples, including their punctuation. The form and phrase checkers ran on the core and all 24 references. Every reference had zero stress marks. The changed passages flagged for review matched the spellings on p. 86 and the wrapped table entry on p. 553.

## Proofreading with GPT-6-Luna

On revision `9206d4b`, Luna made all six grammar decisions correctly in two passes. It capitalised an age fragment and added a full stop twice. Two explanations used Lithuanian when the prompt requested English. Two of six citations pointed to unsupported pages.

- [The skill](../lithuanian-grammar/SKILL.md) now asks the proofreader to compare the result with the original, preserve fragment boundaries and explain only actual changes in the requested language. A worked example uses the negative form on p. 228.
- The lookup instructions resolve files relative to the installed skill. The reference entries now distinguish examples of verb government (pp. 519, 525, 593, 683), negation (pp. 228, 526), time (p. 535), means (p. 580) and modifiers (pp. 685–688, 747). The agent should cite the filename and page from the same entry.
- The quick checks and numeral reference distinguish *dviejų* and *trijų* (Table 28, p. 203) from *dvejų* and *trejų* (Table 29, p. 206). The [content tests](../tests/test_skill_content.py) check these table cells and 26 example locations. The [live test procedure](pipeline.md#check-proofreading-behavior) scores exact text, explanations and sources separately.

All 87 local tests passed. In a GPT-6-Luna run at medium reasoning effort, all 18 texts matched exactly and all explanations were in English. The six original citation checks passed. Of 12 responses with requested citations, 11 had fully supported explanations. In one additional case Luna preserved *dvejų metų* but said the numeral followed the noun. The numeral comes first. Results varied across revisions, so this run measures the tested prompts only.

### Word order in explanations

The final proofreading check now separates case and agreement from word order. It asks the agent to read the exact phrase from left to right before describing a position. In five fresh GPT-6-Luna sessions, three repeats preserved the age phrase and two direct questions placed the numeral before *metų*. One reply capitalised the filename `numerals.md` incorrectly. The printed page was correct.

### Reference filenames

The skill now asks agents to copy filenames exactly, including case and hyphens. A new test checks filenames in the skill and its references against the files on disk. It caught the shorthand `-2.md` in the case guide, which now spells out `preposition-usage-2.md`.

In three fresh sessions with the same age prompt, Luna preserved *dvidešimt dvejų metų* [+], explained the genitive and cited `numerals.md`, p. 206, every time. All 88 regression tests passed with the book available. Without it, 87 passed and the printed-page check skipped.
