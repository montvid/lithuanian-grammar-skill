---
name: lithuanian-grammar
description: "Rules and lookup tables for correct standard Lithuanian (lietuvių kalba). ALWAYS load this skill before you write, translate into, edit or proofread any Lithuanian text, however short - a reply to a user who writes in Lithuanian, an email, a document, UI strings, commit messages, comments - and when asked about Lithuanian grammar (linksniai, linksniavimas, asmenavimas, skaitvardžiai, dalyviai, prielinksniai, skyryba). Typical requests are parašyk, parašyk lietuviškai, išversk į lietuvių kalbą, pataisyk klaidas, patikrink tekstą, ar taisyklingai parašyta. Without it vocatives, case endings, numeral agreement, verb government and word order come out wrong. Covers noun and adjective endings, verb forms, case and preposition choice, numerals, participles, agreement, word formation, word order and punctuation patterns; distilled from the VLKK-approved 2024 Praktinė bendrinės lietuvių kalbos gramatika."
---

# Lithuanian grammar

Reference for producing correct standard Lithuanian (bendrinė lietuvių kalba). The files in `references/` are distilled from *Praktinė bendrinės lietuvių kalbos gramatika* (Balčiūnienė, Drukteinis, Kazlauskaitė, Vaskelienė; Vilnius University Press, 2024; approved by the State Commission of the Lithuanian Language, VLKK). Section headings carry the book's page numbers.

## Proofreading

- **Edit in place.** Start with the user's exact text and replace only errors. Preserve valid wording, capitalisation, punctuation and line breaks. Keep a fragment as a fragment. Do not capitalise it or add a full stop just because it stands alone.
- **Check the meaning and register** in the detailed entry before changing a form. Preserve valid variants. A label such as “rare” or “peripheral” alone is insufficient grounds for a correction.
- **Keep the languages separate.** The proofread text stays in Lithuanian. Write the entire explanation in the language the user requested. If they ask for English, this includes the reason for leaving a sentence unchanged.

## Finding and citing a rule

Resolve `references/` beside this installed `SKILL.md`. Start in that directory even when the user's working directory is elsewhere.

1. Search all reference files for a distinctive word copied from the text or its correction. For example, from the skill directory run `grep -inF -- 'šauksmininkas' references/*.md`. If nothing matches, try another word or the English topic from the index below.
2. Read the matching entry. Check object cases and the punctuation of modifiers in `sentence-parts.md`. For a participle's tense, use `participles.md`.
3. Copy the full filename exactly as it appears on disk, including case and hyphens. Reference filenames stay lower-case even at the start of a sentence, as in `numerals.md`.
4. Take the printed page from the same entry. Prefer a citation attached to the matching example. If only a section range is available, cite the range. For a supplied example marked `[+]`, cite the underlying rule. If a lookup fails, retry from the skill directory before reporting that a source could not be verified.

## Six checks before you send Lithuanian text

Run these on your draft one by one. They catch most mistakes, and each takes seconds.

1. **Use the vocative in direct address** and set it off with commas, as in *Pone Petrauskai, pakartokite klausimą* (p. 546) or *Mielas drauge, likimo broli, rašau Tau jau trečią laišką* (p. 643). Choose the form by declension. Compare *brolis → broli* (and so *Algis → Algi* [+]) with *žvėris → žvėrie*. For titles, compare *direktorė → direktore* (p. 546) and *pranešėjas → pranešėjau* (p. 643; see also pp. 175, 179–182).
2. **Every number fits its noun.** Check gender, as in *penkis eurus* (p. 587) and *penkias knygas* (p. 685). In a compound, check the last word.
   - Ordinary count nouns take the singular after 1, 21, 31… (*vienas euras*, p. 202, *aštuoniasdešimt vieno euro*, p. 205) and the plural in the same case after 2–9, 22–29… (*keturios knygos*, p. 501, *trims dienoms*, p. 532). After 10–20, 30, 40… 100, 1000 use the genitive plural (*keturiolika namų, dvidešimt klausytojų*, p. 501, *šimtas metrų*, p. 523).
   - **Age in years.** *Metai* is plural-only (p. 173). A separate units word for 2–9 takes a plural numeral, as in *septyniasdešimt penkerių metų vyras* (p. 206). With *metų*, check the spelling of *dvejų* (no `i`) and *trejų* (Table 29, p. 206, `numerals.md`). Ordinary count nouns use *dviejų* and *trijų* in the genitive (Table 28, p. 203).
3. **Check the case governed by each preposition.** Use *su* + instrumental, *į, per, pas, apie, prieš, pagal* + accusative, and *iš, be, nuo, iki, prie, ant, dėl, tarp* + genitive. In quantity expressions, *apie* and *per* can act as particles and leave the case to the rest of the sentence (pp. 549, 568, 594).
4. **Check each verb’s government.** Direct negation turns an accusative object into a genitive (*Jis neturi priešų*, p. 526). Verbs such as *pritarti* keep their dative under negation (*tokiam sprendimui nepritarė*, p. 496). Use *laukti, ieškoti, norėti, reikėti* + genitive, *padėti, dėkoti* + dative, and *domėtis, džiaugtis* + instrumental. With *tikėti* and *trukdyti*, choose the case by meaning (see Cases below).
5. **Check agreement with the noun.** An adjective, attributive participle or agreeing pronoun follows the noun’s gender, number and case (*tam geram vyrui*, p. 192). Possessives *mano, tavo, savo* keep their form. A relative takes its case from its own clause (*Namas, kurį ketino pirkti, pasirodo, jau parduotas*, p. 671).
6. **Every word is a real Lithuanian word**, spelled with its diacritics (ą č ę ė į š ų ū ž). If you are not sure a word or form exists, replace it with a plain common one; never let a Russian, Polish or English word stand in for a Lithuanian one. Usual closings of a letter [+]: *Pagarbiai* or *Su pagarba*; *Geros dienos*; *Iki pasimatymo*.

If a check leaves you unsure, look the point up in the reference files listed at the end instead of guessing.

## How to work

1. Draft the text the way a Lithuanian would say it. Do not carry English sentence structure over word by word.
2. Run the checklist below over the draft before you show it.
3. Whenever you hesitate over a form or construction, use the index below and follow the pattern in the relevant entry.

The references use `✗` for a non-standard form, `✓` for its replacement and `[+]` for a supplied standard form or rule. Page citations refer to the printed book. For cases and prepositions, a **peripheral** meaning may be restricted to a fixed expression such as *priėjome prie išvadų*. Follow the usage or register label for that construction (pp. 575, 589). Examples in this file are printed in the book unless marked `[+]`; single inflected forms such as *rašysiu* or *skaičių* are built from its tables and may not be printed there.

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

- Write every diacritic: ą č ę ė į š ų ū ž. Do not write stress marks (*à, á, ã, ỹ*…) unless the user asks for accented text; ordinary Lithuanian writing has none [+].
- Quotation marks and dashes [+]: quotation marks are „…“ (U+201E opens, U+201C closes). The dash is – (en dash) with spaces around it; the hyphen joins words without spaces.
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

- **Direct object.** Check the case the verb governs, as in *ieškoti pirštinių* and *rūpintis tėvais* (p. 683, `sentence-parts.md`). Direct negation changes an accusative object to the genitive (*rašau knygą* → *nerašau knygos*, p. 228, `verbs.md`).
- **Infinitives under negation.** With a negated auxiliary, check whose action the infinitive describes (p. 679).
  - A **subject infinitive** describes the subject’s action. The genitive is usual (*Gal nepamiršiu pratęsti žurnalo prenumeratos*, p. 527). The accusative is peripheral (*Jau antra savaitė neprisirengiu parašyti laišką*, p. 536).
  - An **object infinitive** describes the object’s action. Here the genitive is peripheral (*Niekas nepriminė parašyti prašymo*, p. 529).
  - More distant negation allows the accusative (*Nėra sunku bandyti pakeisti sutartį*, p. 535).
- **Absence**: genitive — *Mamos nėra namie* (p. 526).
- **Indefinite amount, and after quantity words and measures**: genitive — *atsiriekė duonos, ateina svečių* (p. 526); *daug žmonių, litras pieno* (p. 502); *dalis lėšų* (p. 562).
- **Verbs that take the genitive**: *laukti, ieškoti, norėti, reikėti, trūkti, bijoti, siekti, tikėtis, pasiilgti, atsisakyti, vengti, laikytis; klausti ko, prašyti ko, linkėti ko*.
- **Verbs that take the dative** include *duoti, sakyti, padėti, patikti, pritarti, prieštarauti, vadovauti, atstovauti, kenkti, priklausyti, dėkoti kam (už ką)*.
- **Verbs that take the instrumental** include *domėtis, džiaugtis, didžiuotis, žavėtis, stebėtis, rūpintis, pasitikėti, abejoti, naudotis, remtis, vadovautis, skųstis, sirgti, prekiauti*. Use the instrumental also for what one becomes or works as (*jis tapo gydytoju*, p. 516; *dirbo generaliniu direktoriumi*, p. 539).
- **With *tikėti***, use the accusative for an object of faith (*Tikiu Dievą*, p. 535) and the instrumental for words or stories one believes (*Negalima tikėti jo žodžiais*, p. 537).
- **With *trukdyti***, use the accusative for the person whose time one takes up (*trukdyti direktorių*) and the dative for the person one hinders (*Garsi muzika trukdo man knygą skaityti*, p. 598).
- **Tool or vehicle.** Both the bare instrumental (*skristi lėktuvu*, p. 537) and *su* + instrumental (*su pieštuku*, *su visuomeniniu transportu*, p. 580) can express the means. Prefer the bare instrumental in formal prose because the construction with *su* is better suited to free styles [+]. [VLKK consultation 7596](https://www.vlkk.lt/konsultacijos/7596-dirbti-kompiuteriu)
- **Time.** Use accusative for a point (*pirmadienį, trečią valandą, kitą dieną, vasarą*) or duration (*visą dieną*). For recurrence, *kas* occurs with accusative (*Kas vakarą*, p. 536) and nominative (*Kas metai atvažiuodavo*, p. 522). A part of the day or period can take locative (*ryte, vakare, jaunystėje, devynioliktame amžiuje*). For “during”, use *pamokos metu*.
- **Place**: where — locative (*Namuose visada jaučiuosi saugus*, p. 543); where to — *į* + accusative (*Einu į muziejų*, p. 282).
- **Purpose, "for X"**: dative (*Vaistai sužeistiesiems*, *medžiagų namui statyti*, p. 533); with verbs of motion a genitive (*Nueik dalgio*, p. 527).
- **Possessor or attribute.** A genitive usually precedes its noun (*poezijos įvairovė*, p. 686). Coordinated modifiers can take other positions (p. 687).
- **Address.** Common *-as* patterns include *draugas → drauge*, *vairuotojas → vairuotojau* and the short diminutive *broliukas → broliuk*. The full singular vocative of an *a*-stem proper name takes *-ai* (*Petras → Petrai*). A short form such as *Vytuk* is also possible (pp. 178–180). Compare first-declension *brolis → broli* with third-declension *širdis → širdie* and *žvėris → žvėrie*. Other patterns include *lokys → loky*, *sūnus → sūnau*, *bitė → bite* and *mama → mama* (pp. 140, 175, 179–182, 643). Personal names follow these patterns [+] (*Algis → Algi, Stasys → Stasy, Eglė → Egle* [+]).

Full inventory of meanings per case: `references/case-usage.md` (it opens with a meaning → case index).

### Noun and adjective endings

- **t → č, d → dž** before endings that begin with *i* + a back vowel [+] (*-io, -iui, -iu, -iai, -ių…*): *medis → medžio, medžiui, medžiai, medžių* but *medį, medyje*; *žodis → žodžio*; *katė → kačių*; *platus → plačiam, plačių*.
- **Nouns in -is are of two kinds**: masculine like *brolis* (*brolio, broliui*) and third-declension like *širdis, dantis* (*širdies, danties*). Third-declension genitive plural is *-ių* for most (*akių, širdžių, šalių, dalių, sričių, minčių*) but *-ų* in *dantų, naktų, moterų, žuvų, durų, ausų, debesų* [+].
- **Consonant stems**: *vanduo → vandens, vandeniui, vandenį, vandeniu, vandenyje*; *akmuo → akmens*; *sesuo → sesers*; *duktė → dukters*; *šuo → šuns, šuniui, šunį, šuniu*; *mėnuo → mėnesio*. *Žmogus → žmogaus*, plural *žmonės, žmonių, žmonėms, žmones, žmonėmis*.
- **Nouns in -us / -ius**: *sūnus → sūnaus, sūnui, sūnų, sūnumi*, plural *sūnūs*; *skaičius → skaičiaus*, plural *skaičiai, skaičių, skaičiams*.
- **Adjectives** decline like gendered pronouns, with some noun-like endings (*tam geram vyrui*, *tuo geru vyru*, p. 192). They differ from nouns [+] in the masculine dative singular *-am* (*geram vyrui*), locative singular *-ame* (*gerame name*), nominative plural *-i* (*geri vyrai*) and dative plural *-iems* (*geriems vyrams*).
- **Definite forms** (*gerasis, geroji*) are used in terms and names of kinds (*mobilusis telefonas, viešoji kalba*) and for an item already known.
- **Degrees**: *-esnis, -iausias*. Do not replace the one-word comparative with *labiau* + adjective: ✗ *labiau modernus* → ✓ *modernesnis*.

Tables: `references/nouns.md`, `references/adjectives.md`, `references/pronouns.md`.

### Numerals

Numerals 1–9 agree with the noun; 10 and up govern the genitive (pp. 203–205). That a compound follows its last word is a standard rule the book only illustrates [+].

| Last word of the numeral | Noun | Example |
|---|---|---|
| *vienas, viena* (1, 21, 101…) | singular, same case | *vienas euras* (p. 202), *aštuoniasdešimt vieno euro* (p. 205) |
| *du…devyni, dvi…devynios* (2–9, 22–29…) | plural, same case | *du eurai* (p. 524), *penkias knygas* (p. 685), *trims dienoms* (p. 532) |
| *dešimt, vienuolika…devyniolika*, tens, *šimtas, tūkstantis, milijonas* | genitive plural | *dešimt eurų, dvidešimt automobilių* (p. 520), *keturiolika namų* (p. 501), *šimtas metrų* (p. 523) |
| *pusantro* | genitive | *pusantro kilogramo miltų* (p. 209) |
| decimal fraction | genitive singular of the unit of measure [+] | *2,5 metro, 0,5 litro* [+] |
| *pusė* | genitive singular for part of one unit, genitive plural for part of a group [+] | *nuo pusės metro iki metro* (p. 739), *pusė visų dūrinių* (p. 421) |

- Numerals 1–9 take the gender of the noun: *penki kilometrai* (p. 523), *keturios knygos* (p. 501).
- Use plural numerals *vieni, dveji, treji, ketveri…* with **countable** plural-only nouns (*trisdešimt ketverios kelnės ir trisdešimt treji marškiniai*, p. 206). A mass noun such as *klijai* requires a countable unit if a number is needed (pp. 172–173, 206).
- In a compound ordinal only the last word is an ordinal: *dvidešimt šeštas* (p. 209), *trisdešimt devintas* (p. 210). The day of the month is feminine, agreeing with *diena* [+]: *lapkričio šešiolikta diena*, "on the 16th" *lapkričio šešioliktą dieną*.

Details: `references/numerals.md`.

### Agreement

- Coordinated subjects of different genders usually take a masculine plural predicate adjective or participle (*Gatvė ir šaligatvis nuvalyti*, p. 508). A preceding predicate often agrees with the nearest subject (*nuvalytos ir gatvės, ir šaligatviai*, p. 505).
- With polite *jūs* for one person, use a plural verb. An adjective or participle usually takes the singular and the addressee’s gender (*Teta, ar jūs esate stebėjusi koridą?*, p. 506). Plural agreement also occurs, rarely (*Dėde, ar jūs būtumėt norėję…*, pp. 506–507).
- With *tai, visa, visa tai, viskas* the predicate adjective or participle is neuter: *Man čia viskas gražu, atnaujinta* (p. 511).
- A secondary predicate adjective agrees with the noun it describes. A subject can give nominative (*Turistai sugrįžo pavargę, bet laimingi*, p. 512; *Vaikai parėjo laimingi*[+]), and a direct object can give accusative (*duris paliko praviras*, pp. 605–606).
- Relative *kuris* takes gender and number from the noun it refers to, and case from its role in its own clause: *Namas, kurį ketino pirkti, pasirodo, jau parduotas* (p. 671); *nacionalinis turtas, kuriuo reikia ne tik didžiuotis, bet ir rūpintis* (p. 707).
- When the possessor is the subject of the clause, the possessive is *savo* for every person [+]: *Retas nenori pasigirti savo vaikais* (p. 537); *Aš myliu savo šeimą*, not *mano šeimą* [+].

Special cases (quantity words, indeclinable nouns, titles of women): `references/agreement.md`.

### Verbs

- A verb is known by three forms — infinitive, 3rd person present, 3rd person past: *rašyti, rašo, rašė*; *eiti, eina, ėjo*; *duoti, duoda, davė*. The present and past stems cannot be guessed from the infinitive.
- **Present tense.** First conjugation includes both *nešu, neši, neša, nešame, nešate* and *verčiu, verti, verčia, verčiame, verčiate*. The latter has *t* in the second-person singular and *č* in the other forms. The second conjugation has *-iu, -i, -i, -ime, -ite* (*tikiu, tiki*), the third *-au, -ai, -o, -ome, -ote* (*rašau, rašai, rašo*) (p. 242).
- Past: *-o* → *-au, -ai, -o, -ome, -ote* (*dirbau, dirbo*); *-ė* → *-iau, -ei, -ė, -ėme, -ėte* (*rašiau, rašei, rašė*).
- The 3rd person is the same in singular and plural.
- Future: infinitive stem + *-siu, -si, -s, -sime, -site* (*rašysiu, rašys*). Note *būti → bus, lyti → lis* [+]; *nešti → neš, vežti → veš* [+].
- Subjunctive: *-čiau, -tum, -tų, -tume, -tumėte* (*rašyčiau, rašytų*). Imperative: *-k, -kime, -kite* (*rašyk, rašykite*; *bėgti → bėk* [+]).
- Reflexive *-si*: at the end of an unprefixed form (*mokausi, mokaisi, mokosi, mokomės, mokotės; mokytis*); right after the prefix or *ne-* otherwise (*nesimoko, pasimokyti, neprisimenu*).
- When an action cannot happen by itself and only others can perform it, use the passive, not the reflexive: *Parduotuvė uždaroma devynioliktą valandą* (p. 234).
- Subjectless sentences take no dummy subject [+]: *Aušta. Lyja. Jau vakaroja. Temsta.* and *Man liūdna* (p. 619).
- A subject pronoun can be omitted when the verb ending identifies the person (p. 726), as in *Imsiu ir nueisiu* (p. 678). The pronoun *pats* adds emphasis (p. 211), as in *Aš pats moku* (p. 676).

Tables: `references/verbs.md`.

### Participles

| Situation | Form | Example |
|---|---|---|
| same subject, at the same time | *-damas, -dama, -dami, -damos* (agrees with the subject) | *Užmiegu galvodamas apie moterį* (p. 263) |
| same subject, earlier | *-ęs, -usi, -ę, -usios* (agrees) | *Bičiulis įkūrė verslą, įdarbinęs tik kelis darbuotojus* (p. 254) |
| different subject (in the dative), or no personal subject | *-ant / -int*, *-us* (uninflected) | *Seseriai pagaliau grįžus iš užsienio, jis pajuto palengvėjimą* (p. 265). *Prieš valgant reikia nusiplauti rankas* (p. 267) |
| attribute of a noun | full participle, agrees like an adjective | *raminantys žodžiai* (p. 253), *matytas vaikinas* (p. 250) |

Reflexive forms [+]: *remdamasis, remdamasi, remdamiesi, remdamosi*; uninflected *remiantis*. Details: `references/participles.md`.

### Prepositions

- **+ genitive**: *ant, be, dėl, iki, iš, nuo, prie, tarp, šalia, greta, netoli, arti, virš, vietoj, link, anot, pasak*; *už* (behind, beyond), *po* (after).
- **Accusative** follows *į, per, pro, prieš, pas, apie, aplink, pagal, palei, paskui*, as well as *už* for an exchange or support and *po* for distribution or movement around an area. In quantities, *apie* (“about”) and *per* (“over”) can modify an independently governed phrase. Compare *apie du šimtai / apie du šimtus* and *Per šimto eurų tam nepakaks* (pp. 549, 568, 594).
- **+ instrumental**: *su, ties, sulig*; *po* (under).
- *Pas* commonly marks someone’s location or a visit to a person or animal (*pas gydytoją, pas gyvulius*). The book also records peripheral uses for a location by an object (*pas krosnį*, pp. 563–564).
- For a favourable result, *dėka* normally follows the genitive of a person or people (*Tų žmogelių dėka*). Outside official prose, preposed *Dėka tėvų* is a secondary variant (p. 272).
- Cause: *dėl* for an outside, objective cause (*dėl blogo oro*); *iš* for a cause inside the person (*iš džiaugsmo*); *nuo* for the outside cause of a state (*nuo šalčio*).
- Direction versus location: *einu į mokyklą* (p. 272) but *Prie manęs tokių keistų dalykų mokykloje nebūdavo* (p. 574).

Inventory: `references/prepositions.md`; every meaning of every preposition: `references/preposition-usage-1.md` (*anot*–*paskui*), `references/preposition-usage-2.md` (*per*–*virš*).

### Word order

- Neutral order is subject – verb – object. A sentence that states existence typically puts the verb first (*Atėjo ruduo*, p. 736). Known information comes first, new or important information last; move a phrase to the end to make it the point of the sentence.
- In neutral order, an agreeing adjective or a genitive attribute usually precedes the noun (*garbanotos bangų keteros*, p. 738), and a prepositional attribute usually follows it (*vėliavą su raudonu sparnuotu liūtu*, p. 737). Coordinated modifiers also allow *bekryptį, be tikslo, be pabaigos judėjimą* and *skepetėlę, žalią, plono šilko* (p. 687).
- A quantity word usually precedes its genitive (*daug žmonių*) and can stand last for focus. *Ne* normally comes before the element it negates. Yes/no questions can use intonation alone (*Tu eini namo?*). An interrogative word often opens the question and can also come last (*Ropę rovė kas?*, pp. 100–101, 733–734).

Details: `references/word-order.md`.

### Punctuation

- Subordinate clauses ordinarily take commas, including a closing comma when embedded (*Žmonės, kurie stovėjo prie gatvės, pasitraukė kiek tolėliau*, p. 632). When the clause serves as the subject of a nominal predicate, a dash can mark the boundary (*Kas ryžosi pasipriešinti represijoms – didvyriai*, p. 631).
- A comma stands before *o, bet, tačiau*. No comma before a single *ir, ar, arba* that joins two words or phrases. Repeated *ir… ir…, nei… nei…* take commas.
- Parenthetical words are set off: *žinoma, deja, beje, be abejo, pavyzdžiui, vadinasi, mano nuomone, anot…, pasak…*. Commas around modal words are optional: *galbūt, turbūt, tikriausiai, greičiausiai, iš tikrųjų, vis dėlto, pagaliau*. The book prints *šokis(,) anaiptol(,) nėra poilsis* (pp. 649–650).
- Address is set off: *Ne tau, Martynai, mėlynas dangus* (p. 293).
- Set off a clarification read as a separate explanation. With two coequal attributes joined by *t. y.*, the opening comma can stand alone (*Menkesnius, t. y. antro sėjimo rugius reikės pjauti vėliau*, p. 658).
- Set off an expanded participial attribute following its noun (*laivelių, padarytų iš rožinio ar balto alebastro*, p. 728). Before its noun an ordinary attribute takes no comma (*Nespėtas nuvalyti sniegas gulėjo gatvėje*, p. 736). An independent causal reading can take a comma (*Išgąsdinti laisvės, mes dar nesuprantame…*, pp. 728–729, 747).
- An integrated comparison takes no comma (*elgiasi kaip vaikas*, *nešti daugiau kaip penkis kilogramus*). An explanatory or appositive comparison can be set off (*Žvėris, kaip vilkas, visada išlaiko…*). The reading can also make commas optional around *lyg tarp kitko* (pp. 660, 697).
- Direct speech: *„Labai gaila, kad ... nors jis buvo labai paprastas“, – pastebėjo vitražų meistras.* In dialogue: *– O rasi tos žemės pirmiau prancūzams ir priklausė, – paabejoja Anskis.* (p. 701)

Details: `references/address-parentheticals-lists.md`, `references/sentence-types.md`, `references/sentence-parts.md`, `references/direct-speech-and-text.md`.

## Reference files

| Question | File |
|---|---|
| Noun endings, gender, plural-only nouns, vocative | `references/nouns.md` |
| Adjective endings, degrees, definite forms | `references/adjectives.md` |
| Numerals, the noun after a numeral, dates | `references/numerals.md` |
| Pronoun forms, *savo*, *tas pats*, *kuris* | `references/pronouns.md` |
| Conjugation, reflexive verbs, moods, compound tenses, passive | `references/verbs.md` |
| Participle forms and tenses, *-damas*, *-ant / -us* | `references/participles.md` |
| Stem alternations (t → č, d → dž), order of prefixes and *-si-* | `references/stems-and-affixes.md` |
| Spelling of vowels, *i* as a softness mark, double consonants | `references/spelling.md` |
| Which case expresses which meaning | `references/case-usage.md` |
| Which case a preposition takes | `references/prepositions.md` |
| Meanings of each preposition | `references/preposition-usage-1.md`, `references/preposition-usage-2.md` |
| Government in tricky spots: verbal nouns, *vienas kitą*, sense-dependent verbs | `references/government-special.md` |
| Agreement in special cases | `references/agreement.md` |
| Sentence types, subjectless sentences, clause conjunctions | `references/sentence-types.md` |
| Subject, predicate, object cases, commas with attributes and participial phrases, adverbials, comparisons | `references/sentence-parts.md` |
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

## Final check when proofreading

Compare your result with the user's original text word for word. Check the first letter and final punctuation separately. For a fragment such as ✗ *nestatau namą* [+] → ✓ *nestatau namo* (p. 228, `verbs.md`), only the noun ending changes. Keep the lower-case opening and leave off the full stop.

If the user wants only corrected text, return it without commentary. Otherwise write the explanation in the requested language.

- If anything changed, quote each edit as `original → correction` and give its reason. Copy the original from the user's text. In the fragment above the edit is *namą* → *namo* because direct negation requires the genitive.
- Only report an unchanged result when the two texts match exactly. Explain the construction actually present, including any negation.
- For case or agreement, explain which form goes **with** which word. Mention word order only when relevant. Before saying “before”, “after”, “precedes” or “follows”, read the exact phrase you are returning from left to right and check which word comes first.
- Cite only what supports that explanation. Check each filename and page against the same entry. Drop unrelated claims and citations.
