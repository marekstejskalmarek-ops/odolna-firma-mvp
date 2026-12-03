# PROJECT CONTEXT – ODOLNÁ FIRMA

## Název projektu

Odolná firma

## Typ projektu

Studentské MVP vytvořené v rámci vysokoškolského inovačního projektu.

Projekt představuje demonstraci digitální služby pro Českou spořitelnu zaměřené na malé a střední podniky (MSP).

Nejde o produkční systém ani úvěrový rozhodovací nástroj.

---

# Projektový cíl

Vytvořit funkční demonstraci digitální služby, která na základě finančních a nefinančních dat vyhodnotí odolnost podniku.

Výstupem je:

- celkové skóre odolnosti
- pět dílčích dimenzí
- identifikace rizik
- doporučení
- red flags
- indikativní benefit

Výsledek musí být:

- transparentní
- vysvětlitelný
- auditovatelný
- snadno pochopitelný majitelem firmy

---

# Cílová skupina

Primární uživatel:

- majitel české MSP firmy

Sekundární uživatel:

- Česká spořitelna

---

# Klíčová omezení

Projekt NESMÍ:

- rozhodovat o poskytnutí úvěru
- provádět kreditní scoring
- používat AI pro schvalování financování
- vytvářet regulatorní rating

Projekt JE:

- diagnostický nástroj
- vzdělávací demonstrace
- koncept MVP

---

# Vstupní data

## Finanční data

Historické účetní údaje za roky:

- 2023
- 2024
- 2025

Metriky:

- revenue
- ebit
- net_income
- total_assets
- equity
- debt
- current_assets
- inventory
- cash
- current_liabilities
- capex

Zdroj:

Financial CSV soubory.

---

## Nefinanční data

Pole:

- largest_customer_share
- customer_count_band
- export_share
- new_products
- digitalization_level
- innovation_budget
- owner_dependency
- succession_plan
- management_team
- deputy_exists

Zdroj:

Nonfinancial CSV soubory.

V budoucnu bude CSV nahrazeno interaktivním dotazníkem.

---

# Architektura projektu

## ratios.py

Výpočet finančních ukazatelů:

- Current Ratio
- Quick Ratio
- Equity Ratio
- Debt Ratio
- EBIT Margin
- Net Margin
- Revenue Growth
- CAPEX Ratio

Funkce:

calculate_ratios()

---

## scoring.py

Výpočet bodového hodnocení.

Obsahuje:

- Dimenze 1
- Dimenze 2
- Dimenze 3
- Dimenze 4
- Dimenze 5

a pomocné scoring funkce.

Rozsah skóre:

0–100 bodů.

---

## red_flags.py

Vyhodnocení kritických signálů.

Aktuální Red Flags:

RF1 – záporný vlastní kapitál

RF2 – kritická likvidita

RF3 – tři ztrátové roky

RF4 – výrazný pokles tržeb

RF5 – extrémní závislost na zákazníkovi

RF6 – úplná závislost na majiteli

---

## recommendations.py

Generování doporučení.

Maximálně:

5 doporučení.

Odstraňují se duplicity.

---

## profile.py

Určuje:

- kategorii odolnosti
- benefit

Kategorie:

- Velmi silná odolnost
- Silná odolnost
- Uspokojivá odolnost
- Zvýšené riziko
- Nízká odolnost

---

## summary.py

Generuje:

- manažerské shrnutí
- silné stránky
- rizikové oblasti
- nejsilnější dimenzi
- nejslabší dimenzi

---

## ai_interpreter.py

Vytváří pravidlový manažerský komentář v češtině z výsledků hodnocení,
Red Flags, doporučení a What-If simulace. Nepoužívá externí API ani služby.

Funkce:

generate_ai_interpretation()

---

## dashboard_helpers.py

Pomocné funkce UI:

- get_score_color()
- get_score_icon()
- build_dimension_analysis()

---

## pdf_export.py

Generování PDF reportu.

Aktuální stav:

- základní funkční verze
- obsahuje radar
- vyžaduje další grafické vylepšení

---

# Aktuální funkcionalita aplikace

## Implementováno

✅ Výpočet všech pěti dimenzí

✅ Celkové skóre

✅ Kategorie odolnosti

✅ Red Flags

✅ Benefit

✅ Manažerské shrnutí

✅ Sekce AI Konzultant s pravidlovým manažerským komentářem

✅ Doporučení

✅ Radarový graf

✅ Detail dimenzí

✅ Barevné pásmo

✅ PDF export reportu

✅ What-If simulace a tři dostupná opatření s nejvyšším modelovaným dopadem

---

# Technologický stack

Frontend:

- Streamlit

Vizualizace:

- Plotly

Data:

- Pandas

PDF:

- ReportLab

Radar export:

- Kaleido

Jazyk:

- Python 3.13

---

# Důležité projektové rozhodnutí

Výsledné skóre je záměrně transparentní.

Používá:

- pevná pravidla
- pevné hranice
- vysvětlitelné výpočty

Nepoužívá:

- machine learning
- black-box AI
- neuronové sítě

Generativní AI smí být v budoucnu použita pouze pro interpretaci výsledků.

---

# Roadmap

## Sprint 1 (hotovo)

✅ Hero karta

✅ Barevná pásma

✅ Radar

✅ Detail dimenzí

✅ PDF export

---

## Sprint 2

Plánováno:

- interaktivní nefinanční dotazník
- vlastní vstup firmy
- lepší UX dashboardu
- design inspirovaný Českou spořitelnou

---

## Sprint 3

Plánováno:

- import finančních výkazů z PDF
- OCR/extrakce dat
- automatické mapování na finanční metriky
- benchmark firem

---

# Důležitá instrukce pro AI asistenty

Při návrzích nových funkcí:

- zachovávej existující architekturu
- neměň názvy existujících modulů bez důvodu
- preferuj malé evoluční změny
- zachovávej transparentnost výpočtů
- nepřidávej AI rozhodování o úvěru
- projekt je MVP demonstrace, nikoliv produkční bankovní systém