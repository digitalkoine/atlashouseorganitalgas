# Atlante narrativo degli articoli

Repository pronto per pubblicare su **GitHub Pages** un atlante narrativo dei luoghi menzionati nel corpus.

## Contenuto della cartella

```text
.
├── index.html
├── README.md
├── .nojekyll
├── data/
│   ├── rivista_articles_enriched.csv
│   ├── rivista_article_place_mentions_validated.csv
│   ├── rivista_article_narrative_steps_validated.csv
│   ├── rivista_article_narrative_routes_validated.csv
│   ├── rivista_place_frequencies.csv
│   ├── rivista_place_cooccurrence_edges.csv
│   ├── rivista_places_frequency.geojson
│   └── rivista_removed_place_candidates.csv
├── scripts/
│   └── nlp_mapping_starter.py
└── docs/
    └── METHODOLOGY.md
```

## Cos'è questo progetto

L'atlante visualizza:

- tutti i luoghi georeferenziati del corpus nella vista iniziale;
- il percorso narrativo dei luoghi quando si seleziona un articolo;
- la ricerca libera per titolo, autore, ID, luogo e parole del testo;
- l'apertura del testo integrale dell'articolo dal pannello laterale.

## File principale

Il file da aprire o pubblicare è:

- `index.html`

È una pagina HTML autosufficiente pensata per essere aperta in locale oppure pubblicata direttamente online.

## Pubblicazione su GitHub Pages

1. crea un nuovo repository su GitHub;
2. carica **tutto il contenuto di questa cartella** nella root del repository;
3. vai in **Settings → Pages**;
4. in **Build and deployment**, scegli:
   - **Source**: `Deploy from a branch`
   - **Branch**: `main` (o `master`), cartella `/root`
5. salva e attendi la pubblicazione.

GitHub Pages userà automaticamente `index.html` come pagina iniziale.

## Uso locale

Puoi anche aprire `index.html` direttamente nel browser.

Se alcuni browser limitano il caricamento di risorse locali, usa un piccolo server locale. Per esempio:

```bash
python3 -m http.server 8000
```

Poi apri nel browser:

```text
http://localhost:8000
```

## Dati

I dati principali sono nella cartella `data/`.

- `rivista_articles_enriched.csv`: metadati e testo degli articoli
- `rivista_article_place_mentions_validated.csv`: occorrenze validate dei toponimi per articolo
- `rivista_article_narrative_steps_validated.csv`: sequenza narrativa dei luoghi nel testo
- `rivista_article_narrative_routes_validated.csv`: rotte sintetiche per articolo
- `rivista_place_frequencies.csv`: frequenze aggregate dei luoghi
- `rivista_place_cooccurrence_edges.csv`: relazioni di co-occorrenza tra luoghi
- `rivista_places_frequency.geojson`: luoghi aggregati in formato geografico
- `rivista_removed_place_candidates.csv`: candidati scartati durante la validazione

## Metodo

La pipeline di base è documentata in:

- `docs/METHODOLOGY.md`
- `scripts/nlp_mapping_starter.py`

## Nota metodologica

Le tappe narrative sono ricostruite automaticamente a partire dall'ordine di apparizione dei toponimi nel testo. La mappa rappresenta quindi soprattutto la **geografia del racconto**, non necessariamente un itinerario storico reale.
