# CLAUDE.md — Progetto 1: pizzeria-food-cost

Le regole generali (come lavoriamo, lingua, stack, sicurezza) stanno nel `CLAUDE.md`
del workspace `carriera/`. Qui c'è solo quello che riguarda questo progetto.

## Il problema (raccontato da chi lavora in pizzeria)

Molte pizzerie non sanno quanto costa davvero ogni pizza: i prezzi dei fornitori
cambiano (mozzarella, farina, olio), le grammature "a occhio" si gonfiano e i prezzi
del menu restano fermi per anni. Risultato: margini che si erodono senza che nessuno
se ne accorga, e pizze molto vendute che magari fanno guadagnare poco.

## La soluzione

Uno strumento che, partendo da ricette, prezzi d'acquisto e vendite:
1. calcola il **costo per pizza** (food cost) e il **food cost %** sul prezzo netto;
2. calcola il **margine di contribuzione** di ogni pizza;
3. classifica il menu con la **menu engineering** (Kasavana & Smith):
   Star / Plowhorse / Puzzle / Dog;
4. permette simulazioni **"what-if"**: "se la mozzarella aumenta del 15%, quali
   pizze scendono sotto il margine minimo?";
5. mostra tutto in una **dashboard Streamlit** pubblicata online.

Pubblico del README: titolari di pizzerie e ristoranti, recruiter e potenziali clienti.
Il README deve essere comprensibile anche a chi non è tecnico.

## Nomi

- Repo GitHub e nome di distribuzione: **`restaurant-food-cost`**
  (https://github.com/valeriotomaselli/restaurant-food-cost)
- Nome di import Python: **`food_cost`** (`[tool.uv.build-backend] module-name`)
- Cartella locale: `progetti/pizzeria-food-cost`

## Stack

Python 3.12 (uv) · DuckDB (SQL) · pandas · Streamlit · Plotly · pytest · ruff

## Struttura del repo (obiettivo)

```
pizzeria-food-cost/
├── CLAUDE.md
├── README.md
├── pyproject.toml
├── .gitignore              ← include data/raw/, .env, *.duckdb
├── docs/decisions/         ← ADR (decisioni di architettura)
├── data/
│   ├── raw/                ← dati REALI, MAI su git
│   └── sample/             ← dati sintetici/anonimizzati (CSV), su git
├── sql/
│   ├── schema.sql          ← tabelle
│   └── views.sql           ← calcoli (costo ricetta, margini, classificazione)
├── src/food_cost/
│   ├── db.py               ← carica i CSV in DuckDB
│   ├── costing.py          ← logica di costo e margini
│   ├── menu_engineering.py ← classificazione
│   └── generate_sample.py  ← genera dati di esempio realistici
├── app/streamlit_app.py    ← dashboard
└── tests/
```

## Modello dati (implementato in `sql/schema.sql`)

- **ingredients**: `id, name, unit (g|ml|pz), supplier, pack_price, pack_size, waste_pct`
  → costo unitario = `pack_price / pack_size / (1 - waste_pct)`
- **preparations**: semilavorati con resa, ad esempio impasto (panetti) e salsa.
  `id, name, yield_qty, yield_unit, waste_pct` (es. panetti avanzati a fine serata)
  → costo unitario = `costo ingredienti / yield_qty / (1 - waste_pct)`
- **preparation_items**: `preparation_id, ingredient_id | sub_preparation_id, qty`
  (una preparazione può contenerne altre, max 5 livelli, niente cicli: ADR 0012)
- **recipes**: le pizze. `id, name, category, menu_price` (IVA inclusa)
- **recipe_items**: `recipe_id, ingredient_id | preparation_id, qty`
- **sales**: `date, recipe_id, qty_sold`
- **settings**: una riga con `vat_rate, food_cost_threshold, food_cost_target,
  price_rounding, popularity_factor, period_start, period_end`
  (default 10%, 25%, 25%, 0,50 €, 0,70, tutto il periodo: ADR 0013-0014)
- **ingredient_price_changes**, **menu_price_changes**: simulatore what-if, sempre
  vuote fuori da una simulazione (transazione annullata: ADR 0015)

## Regole di dominio (importanti, verificale nei test)

- I prezzi del menu in Italia **includono l'IVA** (10% per la ristorazione):
  prezzo netto = `menu_price / 1.10`. Food cost % e margini si calcolano sul **netto**.
- Food cost % = costo ingredienti / prezzo netto. Soglia di allarme di default:
  **25%** (configurabile). Nei dati di esempio la pizza sta circa al 6-26%, media ~18%.
- I prezzi d'acquisto (`pack_price`) sono **IVA esclusa** (l'IVA sugli acquisti si detrae).
- Margine di contribuzione (CM) = prezzo netto − costo ingredienti.
- Menu engineering (Kasavana & Smith):
  - popolarità alta se la quota sulle vendite totali ≥ `(1 / numero_pizze) × 0.70`,
    dove `numero_pizze` = pizze con almeno una vendita nel periodo (le altre: non classificate)
  - redditività alta se CM ≥ CM medio ponderato sulle vendite
  - Star = popolare e redditizia · Plowhorse = popolare, poco redditizia ·
    Puzzle = poco popolare, redditizia · Dog = né l'una né l'altra
- Lo scarto (`waste_pct`) conta: la mozzarella che si perde, l'impasto avanzato.

## Milestone (una o più sessioni ciascuna; spunta quando completata)

- [x] **M1 – Setup**: `uv init`, struttura cartelle, `.gitignore`, ruff, pytest,
      primo commit e repo GitHub pubblico
- [x] **M2 – Dati di esempio**: `generate_sample.py` con 15 pizze e 27
      ingredienti realistici, e 12 mesi di vendite (dic 2025 – nov 2026) con
      stagionalità (weekend; giu-lug +25%; ago e dic −25%)
- [x] **M3 – SQL**: schema in DuckDB e vista del costo per ricetta
      (*io verifico i costi di 2-3 pizze calcolati a mano*); preparazioni annidate
- [x] **M4 – Margini**: food cost %, CM e test con casi calcolati a mano;
      avviso sopra soglia e prezzo di menu suggerito
- [x] **M5 – Menu engineering**: classificazione e test; periodo scelto, azione
      consigliata per classe
- [x] **M6 – Dashboard**: KPI, tabella pizze, grafico a matrice popolarità/margine,
      simulatore what-if sui prezzi degli ingredienti e del menu; IT/EN; un database
      per visitatore, bloccato dopo il caricamento (ADR 0016)
- [x] **M7 – Pubblicazione**: README con screenshot e GIF, deploy su Streamlit
      Community Cloud (https://restaurant-food-cost.streamlit.app/), post su LinkedIn
      e thread su X con il caso studio (2026-12-07)
- [ ] **M8 (extra)**: import da Excel/CSV dell'utente, così un locale vero può usarlo

## Note per Claude

- I dati reali li metto io in `data/raw/`: non leggerli né copiarli in file
  tracciati da git senza chiedere. Per lo sviluppo usa `data/sample/`.
- Dopo ogni milestone: aggiorna la checklist qui sopra, la `ROADMAP.md` del
  workspace e il diario.
