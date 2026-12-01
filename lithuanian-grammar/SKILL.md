---
name: lithuanian-grammar
description: "Rules and lookup tables for correct standard Lithuanian (lietuvių kalba). ALWAYS load this skill before you write, translate into, edit or proofread any Lithuanian text, however short - a reply to a user who writes in Lithuanian, an email, a document, UI strings, commit messages, comments - and when asked about Lithuanian grammar (linksniai, linksniavimas, asmenavimas, skaitvardžiai, dalyviai, prielinksniai, skyryba). Typical requests are parašyk, parašyk lietuviškai, išversk į lietuvių kalbą, pataisyk klaidas, patikrink tekstą, ar taisyklingai parašyta. Without it vocatives, case endings, numeral agreement, verb government and word order come out wrong. Covers noun and adjective endings, verb forms, case and preposition choice, numerals, participles, agreement, word formation, word order and punctuation patterns; distilled from the VLKK-approved 2024 Praktinė bendrinės lietuvių kalbos gramatika."
---

# Lithuanian grammar

Reference for producing correct standard Lithuanian (bendrinė lietuvių kalba). The files in `references/` are distilled from *Praktinė bendrinės lietuvių kalbos gramatika* (Balčiūnienė, Drukteinis, Kazlauskaitė, Vaskelienė; Vilnius University Press, 2024; approved by the State Commission of the Lithuanian Language, VLKK). Section headings carry the book's page numbers.

Fluent-sounding Lithuanian is easy to produce and easy to get subtly wrong: the meaning comes through, but an ending, a governed case or a numeral form is off, and a native reader sees it at once. Writing more slowly does not help. What helps is checking the few places where errors concentrate, and looking a form up instead of trusting the first guess.

## Six checks before you send Lithuanian text

Run these on your draft one by one. They catch most mistakes, and each takes seconds.

1. **Use the vocative in direct address** and set it off with commas, as in *Laba diena, Mindaugai,* or *Gerbiama Rasa,*. Choose the form by declension. Compare *Algis → Algi*, *brolis → broli* and *žvėris → žvėrie*. For titles, compare *daktare* and *mokytojau* (pp. 175, 179–182).
2. **Every number fits its noun.** Gender: *du vyrai* but *dvi ataskaitos* (acc *du vyrus, dvi ataskaitas*). Noun form: after 1, 21, 31… singular (*21 darbuotojas*, acc *21 darbuotoją*); after 2–9, 22–29… plural in the same case (*3 sąskaitos*, acc *3 sąskaitas*); after 10–20, 30, 40… 100, 1000 genitive plural (*12 svečių, 30 dienų, 100 eurų*).
3. **Check the case governed by each preposition.** Use *su* + instrumental, *į, per, pas, apie, prieš, pagal* + accusative, and *iš, be, nuo, iki, prie, ant, dėl, tarp* + genitive. In quantity expressions, *apie* and *per* can act as particles and leave the case to the rest of the sentence (pp. 549, 568, 594).
4. **Check each verb’s government.** Direct negation turns an accusative object into a genitive (*neturiu laiko*). Verbs such as *pritarti* keep their dative under negation (*tokiam sprendimui nepritarė*). Use *laukti, ieškoti, norėti, reikėti* + genitive, *padėti, dėkoti* + dative, and *domėtis, džiaugtis* + instrumental. With *tikėti* and *trukdyti*, choose the case by meaning (see Cases below).
5. **Check agreement with the noun.** An adjective, attributive participle or agreeing pronoun follows the noun’s gender, number and case (*gera knyga, gerą knygą*). Possessives *mano, tavo, savo* keep their form. A relative takes its case from its own clause (*knyga, kurią skaitau*).
6. **Every word is a real Lithuanian word**, spelled with its diacritics (ą č ę ė į š ų ū ž). If you are not sure a word or form exists, replace it with a plain common one; never let a Russian, Polish or English word stand in for a Lithuanian one. Usual closings of a letter: *Pagarbiai* or *Su pagarba*; *Geros dienos*; *Iki pasimatymo*.

If a check leaves you unsure, look the point up in the reference files listed at the end instead of guessing.

## How to work

1. Draft the text the way a Lithuanian would say it. Do not carry English sentence structure over word by word.
2. Run the checklist below over the draft before you show it.
3. Whenever you hesitate over a form or a construction, open the matching reference file (table at the end) and copy the pattern. The files are lookup tables: read the one section you need, or search them all for a Lithuanian term or word, for example `grep -rn "šauksmininkas" references/`.
4. When proofreading someone else's text, go sentence by sentence through the same checklist, change only what is wrong, and say what you changed and which rule it follows.

The references use `✗` for a non-standard form, `✓` for its replacement and `[+]` for a supplied standard form or rule. Page citations refer to the printed book. For cases and prepositions, a **peripheral** meaning may be restricted to a fixed expression such as *priėjome prie išvadų*. Follow the usage or register label for that construction (pp. 575, 589).

## Checklist

Check in this order; it follows how often each thing goes wrong.

1. **Case of every noun phrase.** Find what governs it (verb, preposition, another noun, numeral, negation) and confirm the case that governor requires.
2. **Agreement.** Identify the noun that controls each adjective, attributive participle, ordinal or agreeing pronoun. For a relative pronoun, determine case inside its own clause. Check the predicate against its subject.
3. **Numerals.** The numeral decides the form of the noun, and the numeral itself is declined.
4. **Verb forms.** Person endings, the right stem (present, past or infinitive), the place of the reflexive *-si-*.
5. **Participles.** *-damas* versus *-ant / -us* versus *-ęs*.
6. **Word order and English habits.**
7. **Punctuation and typography.**

## Core rules

### Writing conventions

- Write every diacritic: ą č ę ė į š ų ū ž. Do not write stress marks (*à, á, ã, ỹ*…) unless the user asks for accented text; ordinary Lithuanian writing has none.
- Quotation marks are „…“ (U+201E opens, U+201C closes). The dash is – (en dash) with spaces around it; the hyphen joins words without spaces.
- General conventions that are not from the grammar book [+]: months, weekdays, languages and nationalities are lower-case (*sausis, pirmadienis, lietuvių kalba, lietuvis*); a heading capitalises only its first word and proper names; dates are written *2026 m. lapkričio 16 d.* or *2026-11-16*; decimals take a comma (*3,5*) and thousands a space (*10 000*); usual abbreviations are *pvz., t. y., ir t. t., ir kt., ir pan., žr., d., m., val., min., Nr., proc.*

### Cases (linksniai)

| Case | Lithuanian name | Question |
|---|---|---|
| nominative | vardininkas (V.) | kas? |
| genitive | kilmininkas (K.) | ko? |
| dative | naudininkas (N.) | kam? |
| accusative | galininkas (G.) | ką? |
| instrumental | įnagininkas (Įn.) | kuo? |
| locative | vietininkas (Vt.) | kur? kame? |
| vocative | šauksmininkas (Š.) | (address) |

- **Direct object.** Compare affirmative *skaitau knygą* with negative *neskaitau knygos*. The genitive is also usual with a dependent infinitive (*nenoriu skaityti knygos*). A more distant negation allows an accusative object, as in *Nėra sunku bandyti pakeisti sutartį* (pp. 527, 535–536).
- **Absence**: genitive — *laiko nėra, mamos nėra namie*.
- **Indefinite amount, and after quantity words and measures**: genitive — *nusipirkau duonos, atėjo svečių; daug žmonių, keletas dienų, litras pieno, dalis lėšų*.
- **Verbs that take the genitive**: *laukti, ieškoti, norėti, reikėti, trūkti, bijoti, siekti, tikėtis, pasiilgti, atsisakyti, vengti, laikytis; klausti ko, prašyti ko, linkėti ko*.
- **Verbs that take the dative** include *duoti, sakyti, padėti, patikti, pritarti, prieštarauti, vadovauti, atstovauti, kenkti, priklausyti, dėkoti kam (už ką)*.
- **Verbs that take the instrumental** include *domėtis, džiaugtis, didžiuotis, žavėtis, stebėtis, rūpintis, pasitikėti, abejoti, naudotis, remtis, vadovautis, skųstis, sirgti, prekiauti*. Use the instrumental also for what one becomes or works as (*tapo mokytoju, dirba vadybininku*).
- **With *tikėti***, use the accusative for an object of faith (*Tikiu Dievą*, p. 535) and the instrumental for words or stories one believes (*Negalima tikėti jo žodžiais*, p. 537).
- **With *trukdyti***, use the accusative for the person whose time one takes up (*trukdyti direktorių*) and the dative for the person one hinders (*Garsi muzika trukdo man knygą skaityti*, p. 598).
- **Tool or vehicle.** Both the bare instrumental (*skristi lėktuvu*, p. 537) and *su* + instrumental (*su pieštuku*, *su visuomeniniu transportu*, p. 580) can express the means. Prefer the bare instrumental in formal prose because the construction with *su* is better suited to informal styles [+]. [VLKK consultation 7596](https://www.vlkk.lt/konsultacijos/7596-dirbti-kompiuteriu)
- **Time.** Use accusative for a point (*pirmadienį, trečią valandą, kitą savaitę, vasarą*) or duration (*visą dieną*). For recurrence, *kas* occurs with accusative (*kas rytą*) and nominative (*Kas metai atvažiuodavo*, p. 522). A part of the day or period can take locative (*ryte, vakare, jaunystėje, devynioliktame amžiuje*). For “during”, use *pamokos metu*.
- **Place**: where — locative (*mieste, namuose*); where to — *į* + accusative (*į miestą*).
- **Purpose, "for X"**: dative (*vaistai vaikams, medžiagos namui statyti*); with verbs of motion a genitive (*atėjau knygos*).
- **Possessor or attribute.** A genitive usually precedes its noun (*mokyklos direktorius, Lietuvos sostinė*). Coordinated modifiers can take other positions (p. 687).
- **Address.** Common *-as* patterns include *draugas → drauge*, *mokytojas → mokytojau* and the short diminutive *broliukas → broliuk*. Many personal names take *-ai* (*Jonas → Jonai*). Compare first-declension *brolis → broli* with third-declension *širdis → širdie, žvėris → žvėrie*. Other patterns include *Stasys → Stasy, sūnus → sūnau, Eglė → Egle, mama → mama* (pp. 140, 175, 179–182).

Full inventory of meanings per case: `references/case-usage.md` (it opens with a meaning → case index).

### Noun and adjective endings

- **t → č, d → dž** before endings that begin with *i* + a back vowel (*-io, -iui, -iu, -iai, -ių…*): *medis → medžio, medžiui, medžiai, medžių* but *medį, medyje*; *žodis → žodžio*; *katė → kačių*; *platus → plačiam, plačių*.
- **Nouns in -is are of two kinds**: masculine like *brolis* (*brolio, broliui*) and third-declension like *širdis, dantis* (*širdies, danties*). Third-declension genitive plural is *-ių* for most (*akių, širdžių, šalių, dalių, sričių, minčių*) but *-ų* in *dantų, naktų, moterų, žuvų, durų, ausų, debesų*.
- **Consonant stems**: *vanduo → vandens, vandeniui, vandenį, vandeniu, vandenyje*; *akmuo → akmens*; *sesuo → sesers*; *duktė → dukters*; *šuo → šuns, šuniui, šunį, šuniu*; *mėnuo → mėnesio*. *Žmogus → žmogaus*, plural *žmonės, žmonių, žmonėms, žmones, žmonėmis*.
- **Nouns in -us / -ius**: *sūnus → sūnaus, sūnui, sūnų, sūnumi*, plural *sūnūs*; *skaičius → skaičiaus*, plural *skaičiai, skaičių, skaičiams*.
- **Adjectives differ from nouns** in the masculine dative singular *-am* (*geram vyrui*), locative singular *-ame* (*gerame name*), nominative plural *-i* (*geri vyrai*) and dative plural *-iems* (*geriems vyrams*).
- **Definite forms** (*gerasis, geroji*) are used in terms and names of kinds (*mobilusis telefonas, viešoji kalba*) and for an item already known.
- **Degrees**: *-esnis, -iausias*. Do not replace the one-word comparative with *labiau* + adjective: ✗ *labiau modernus* → ✓ *modernesnis*.

Tables: `references/nouns.md`, `references/adjectives.md`, `references/pronouns.md`.

### Numerals

| Last word of the numeral | Noun | Example |
|---|---|---|
| *vienas, viena* (1, 21, 101…) | singular, same case | *vienas euras, dvidešimt viena diena* |
| *du…devyni, dvi…devynios* (2–9, 22–29…) | plural, same case | *du eurai, penkios dienos, su trimis draugais* |
| *dešimt, vienuolika…devyniolika*, tens, *šimtas, tūkstantis, milijonas* | genitive plural | *dešimt eurų, dvylika dienų, šimtas žmonių* |
| decimal or *pusantro* with a singular unit of measure | genitive singular | *2,5 litro, pusantro metro* |
| *pusė* | genitive of the whole being divided, singular or plural | *pusė metro, pusė visų dūrinių* (p. 421) |

- Numerals 1–9 take the gender of the noun: *du mėnesiai, dvi savaitės*.
- Use plural numerals *vieni, dveji, treji, ketveri…* with **countable** plural-only nouns (*dveji metai, treji marškiniai, vienos durys*). A mass noun such as *klijai* requires a countable unit if a number is needed (pp. 172–173, 206).
- In a compound ordinal only the last word is an ordinal: *dvidešimt pirmas amžius*. The day of the month is feminine, agreeing with *diena*: *lapkričio šešiolikta diena*, "on the 16th" *lapkričio šešioliktą dieną*.

Details: `references/numerals.md`.

### Agreement

- Coordinated subjects of different genders usually take a masculine plural predicate adjective or participle (*Gatvė ir šaligatvis nuvalyti*). A preceding predicate can agree with the nearest subject (*nuvalytos ir gatvės, ir šaligatviai*, p. 505).
- With polite *jūs* for one person, use a plural verb. An adjective or participle usually takes the singular and the addressee’s gender (*Ar jūs esate pasiruošusi?*). Plural agreement also occurs, rarely (*Dėde, ar jūs būtumėt norėję…*, pp. 506–507).
- With *tai, viskas, kas* the predicate adjective is neuter: *Tai svarbu. Viskas aišku.*
- A secondary predicate adjective agrees with the noun it describes. A subject can give nominative (*Vaikai parėjo laimingi*[+], p. 512), and a direct object can give accusative (*duris paliko praviras*, pp. 605–606).
- Relative *kuris* takes gender and number from the noun it refers to, and case from its role in its own clause: *knyga, kurią skaitau; žmonės, su kuriais dirbu*.
- When the possessor is the subject of the clause, the possessive is *savo* for every person: *Aš myliu savo šeimą* (not *mano šeimą*).

Special cases (quantity words, indeclinable nouns, titles of women): `references/agreement.md`.

### Verbs

- A verb is known by three forms — infinitive, 3rd person present, 3rd person past: *rašyti, rašo, rašė*; *eiti, eina, ėjo*; *duoti, duoda, davė*. The present and past stems cannot be guessed from the infinitive.
- **Present tense.** First conjugation includes both *nešu, neši, neša, nešame, nešate* and *verčiu, verti, verčia, verčiame, verčiate*. The latter has *t* in the second-person singular and *č* in the other forms. The second conjugation has *-iu, -i, -i, -ime, -ite* (*tikiu, tiki*), the third *-au, -ai, -o, -ome, -ote* (*rašau, rašai, rašo*) (p. 242).
- Past: *-o* → *-au, -ai, -o, -ome, -ote* (*dirbau, dirbo*); *-ė* → *-iau, -ei, -ė, -ėme, -ėte* (*rašiau, rašei, rašė*).
- The 3rd person is the same in singular and plural.
- Future: infinitive stem + *-siu, -si, -s, -sime, -site* (*rašysiu, rašys*). Note *būti → bus, lyti → lis*; *nešti → neš, vežti → veš*.
- Subjunctive: *-čiau, -tum, -tų, -tume, -tumėte* (*rašyčiau, rašytų*). Imperative: *-k, -kime, -kite* (*rašyk, rašykite*; *bėgti → bėk*).
- Reflexive *-si*: at the end of an unprefixed form (*mokausi, mokaisi, mokosi, mokomės, mokotės; mokytis*); right after the prefix or *ne-* otherwise (*nesimoko, pasimokyti, neprisimenu*).
- When an outside agent performs the action, use the passive, not the reflexive: *Parduotuvė uždaroma 19 val.*
- Subjectless sentences take no dummy subject: *Lyja. Šalta. Man šalta. Reikia eiti. Galima pradėti.*
- A subject pronoun can be omitted when the verb ending identifies the person (p. 726), as in *Imsiu ir nueisiu* (p. 678). An explicit pronoun can carry emphasis, as in *Aš pats moku* (p. 676).

Tables: `references/verbs.md`.

### Participles

| Situation | Form | Example |
|---|---|---|
| same subject, at the same time | *-damas, -dama, -dami, -damos* (agrees with the subject) | *Užmiegu galvodamas apie darbą.* |
| same subject, earlier | *-ęs, -usi, -ę, -usios* (agrees) | *Grįžęs namo, paskambinau.* |
| different subject (in the dative), or no personal subject | *-ant / -int*, *-us* (uninflected) | *Seseriai grįžus, jis nurimo. Prieš valgant reikia nusiplauti rankas.* |
| attribute of a noun | full participle, agrees like an adjective | *skaitantis žmogus, parašytas laiškas* |

Reflexive forms: *remdamasis, remdamasi, remdamiesi, remdamosi*; uninflected *remiantis*. Details: `references/participles.md`.

### Prepositions

- **+ genitive**: *ant, be, dėl, iki, iš, nuo, prie, tarp, šalia, greta, netoli, arti, virš, vietoj, link, anot, pasak*; *už* (behind, beyond), *po* (after).
- **Accusative** follows *į, per, pro, prieš, pas, apie, aplink, pagal, palei, paskui*, as well as *už* for an exchange or support and *po* for distribution or movement around an area. In quantities, *apie* (“about”) and *per* (“over”) can modify an independently governed phrase. Compare *apie du šimtai / apie du šimtus* and *Per šimto eurų tam nepakaks* (pp. 549, 568, 594).
- **+ instrumental**: *su, ties, sulig*; *po* (under).
- *Pas* commonly marks someone’s location or a visit to a person or animal (*pas gydytoją, pas gyvulius*). The book also records peripheral uses for a location by an object (*pas krosnį*, pp. 563–564).
- For a favourable result, *dėka* normally follows the genitive of a person or people (*draugų dėka*). Outside official prose, preposed *Dėka tėvų* is a secondary variant (p. 272).
- Cause: *dėl* for an outside, objective cause (*dėl blogo oro*); *iš* for a cause inside the person (*iš džiaugsmo*); *nuo* for the outside cause of a state (*nuo šalčio*).
- Direction versus location: *einu į mokyklą* but *esu mokykloje*.

Inventory: `references/prepositions.md`; every meaning of every preposition: `references/preposition-usage-1.md` (*anot*–*paskui*), `references/preposition-usage-2.md` (*per*–*virš*).

### Word order

- Neutral order is subject – verb – object. Known information comes first, new or important information last; move a phrase to the end to make it the point of the sentence.
- In neutral order, an agreeing adjective or a genitive attribute usually precedes the noun (*naujas mokyklos direktorius*), and a prepositional attribute usually follows it (*knyga apie karą*). Coordinated modifiers also allow *bekryptį, be tikslo, be pabaigos judėjimą* and *skepetėlę, žalią, plono šilko* (p. 687).
- A quantity word usually precedes its genitive (*daug žmonių*) and can stand last for focus. *Ne* normally comes before the element it negates. Yes/no questions can use intonation alone (*Tu eini namo?*). An interrogative word often opens the question and can also come last (*Ropę rovė kas?*, pp. 100–101, 733–734).

Details: `references/word-order.md`.

### Punctuation

- Subordinate clauses ordinarily take commas, including a closing comma when embedded (*Knyga, kurią skaitau, yra įdomi*). When the clause serves as the subject of a nominal predicate, a dash can mark the boundary (*Kas ryžosi pasipriešinti represijoms – didvyriai*, p. 631).
- A comma stands before *o, bet, tačiau*. No comma before a single *ir, ar, arba* that joins two words or phrases. Repeated *ir… ir…, nei… nei…* take commas.
- Parenthetical words are set off: *žinoma, deja, beje, be abejo, pavyzdžiui, vadinasi, mano nuomone, anot…, pasak…*. Modal words usually are not: *galbūt, turbūt, tikriausiai, greičiausiai, iš tikrųjų, vis dėlto, pagaliau*.
- Address is set off: *Laba diena, Jonai, kaip sekasi?*
- Set off a clarification read as a separate explanation. With two coequal attributes joined by *t. y.*, the opening comma can stand alone (*Menkesnius, t. y. antro sėjimo rugius reikės pjauti vėliau*, p. 658).
- Set off an expanded participial attribute following its noun (*laiškas, parašytas vakar, dingo*). Before its noun an ordinary attribute takes no comma (*vakar parašytas laiškas dingo*). An independent causal reading can take a comma (*Išgąsdinti laisvės, mes dar nesuprantame…*, pp. 728–729, 747).
- An integrated comparison takes no comma (*elgiasi kaip vaikas, daugiau kaip penki kilogramai*). An explanatory or appositive comparison can be set off (*Žvėris, kaip vilkas, visada išlaiko…*). The reading can also make commas optional around *lyg tarp kitko* (pp. 660, 697).
- Direct speech: *„Ateisiu rytoj“, – pasakė jis.* In dialogue: *– Ateisiu rytoj, – pasakė jis.*

Details: `references/address-parentheticals-lists.md`, `references/sentence-types.md`, `references/sentence-parts.md`, `references/direct-speech-and-text.md`.

## Reference files

| Question | File |
|---|---|
| Noun endings, gender, plural-only nouns, vocative | `references/nouns.md` |
| Adjective endings, degrees, definite forms | `references/adjectives.md` |
| Numerals, the noun after a numeral, dates | `references/numerals.md` |
| Pronoun forms, *savo*, *tas pats*, *kuris* | `references/pronouns.md` |
| Conjugation, reflexive verbs, moods, compound tenses, passive | `references/verbs.md` |
| Participles, *-damas*, *-ant / -us* | `references/participles.md` |
| Stem alternations (t → č, d → dž), order of prefixes and *-si-* | `references/stems-and-affixes.md` |
| Spelling of vowels, *i* as a softness mark, double consonants | `references/spelling.md` |
| Which case expresses which meaning | `references/case-usage.md` |
| Which case a preposition takes | `references/prepositions.md` |
| Meanings of each preposition | `references/preposition-usage-1.md`, `references/preposition-usage-2.md` |
| Government in tricky spots: verbal nouns, *vienas kitą*, sense-dependent verbs | `references/government-special.md` |
| Agreement in special cases | `references/agreement.md` |
| Sentence types, subjectless sentences, clause conjunctions | `references/sentence-types.md` |
| Subject, predicate, attributes, adverbials, comparisons | `references/sentence-parts.md` |
| Address, parenthetical and modal words, clarifications, lists | `references/address-parentheticals-lists.md` |
| Direct and indirect speech, quotations, cohesion | `references/direct-speech-and-text.md` |
| Word order | `references/word-order.md` |
| Adverbs, particles, conjunctions | `references/adverbs-particles-conjunctions.md` |
| Building words: stems, linking vowels, competing variants | `references/word-formation-basics.md` |
| Derived nouns (*-imas / -ymas*, *-tojas / -ėjas*, diminutives, surnames) | `references/word-formation-nouns.md` |
| Derived adjectives and adverbs (*-inis / -iškas*, *-ai / -iai*) | `references/word-formation-adjectives-adverbs.md` |
| Derived verbs, meanings of verb prefixes | `references/word-formation-verbs.md` |

## Limits

The grammar describes the system of the standard language; it is not a dictionary and it says little about individual words, loan translations or style. Where it gives no rule, follow careful educated usage. Stress placement is outside this skill. Punctuation guidance here reflects the patterns in the book's examples, not the full official punctuation rules.
