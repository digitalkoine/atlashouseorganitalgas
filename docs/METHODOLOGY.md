# NLP + Mapping – corpus rivista Italgas

## Stato del dataset
- Articoli unici: 1327
- Articoli con almeno un luogo georeferenziato: 1036
- Occorrenze georeferenziate di luoghi: 7147
- Luoghi unici: 2576
- Paesi unici: 109

## File principali
- `rivista_articles_enriched.csv`: un record per articolo con metadati, testo e statistiche spaziali
- `rivista_article_place_mentions.csv`: una riga per occorrenza di luogo
- `rivista_place_frequencies.csv`: frequenze aggregate dei luoghi
- `rivista_country_frequencies.csv`: frequenze aggregate dei paesi
- `rivista_place_cooccurrence_edges.csv`: rete di co-occorrenza fra luoghi nello stesso articolo
- `rivista_places_frequency.geojson`: file geografico pronto per QGIS / Leaflet / Kepler
- `rivista_map_top500_places.html`: mappa interattiva esplorativa
- `nlp_mapping_starter.py`: script di partenza per riprodurre il workflow

## Prime evidenze
### Luoghi più frequenti
| luogo    |   freq_mentions |
|:---------|----------------:|
| Torino   |             405 |
| Roma     |             290 |
| Milano   |             176 |
| Firenze  |             142 |
| Napoli   |             136 |
| Venezia  |             119 |
| Parigi   |              70 |
| Genova   |              62 |
| Bologna  |              41 |
| Londra   |              37 |
| Asti     |              36 |
| Savona   |              33 |
| Messina  |              31 |
| Palermo  |              30 |
| New York |              28 |

### Paesi più frequenti
| paese          |   freq_mentions |
|:---------------|----------------:|
| Italy          |            5876 |
| France         |             200 |
| United States  |             120 |
| United Kingdom |              93 |
| Spain          |              75 |
| Germany        |              73 |
| Greece         |              72 |
| Hungary        |              53 |
| Argentina      |              41 |
| Japan          |              34 |

## Pipeline consigliata
1. **Pulizia del testo**
   - normalizzare apostrofi, spaziature e caratteri OCR sporchi
   - separare testo editoriale da rubriche/notiziari

2. **NLP**
   - tokenizzazione e lemmatizzazione in italiano
   - keyword extraction per articolo / fascicolo
   - topic modeling o clustering semantico
   - NER per persone, organizzazioni, infrastrutture, energia, territori

3. **Mapping**
   - mappa di frequenza dei luoghi
   - mappe per fascicolo / periodo / autore / tema
   - network dei luoghi co-menizionati
   - confronto Italia vs estero

4. **Domande di ricerca possibili**
   - quali geografie dominano il discorso industriale?
   - quanto pesa la scala urbana rispetto a quella nazionale o internazionale?
   - quali città fungono da hub narrativi?
   - quali temi viaggiano insieme a certi spazi?

## Nota tecnica
I CSV del corpus contengono alcune righe irregolari e campi lunghi con virgole e ritorni a capo. Per una pipeline stabile conviene:
- leggere solo le 5 colonne strutturali del corpus
- usare `on_bad_lines="skip"` per la fase iniziale
- validare in un secondo passaggio gli articoli esclusi o incompleti
