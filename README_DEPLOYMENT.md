# QuantBet — World Cup 2026 MVP Site

Cette version transforme l’interface locale en site Streamlit déployable.

## Structure

```text
quantbet_site_mvp/
├── app.py
├── requirements.txt
├── .streamlit/
│   └── config.toml
└── data/
    └── processed/
        ├── value_engine_output_Brazil_Japan.csv
        └── value_engine_output_Netherlands_Morocco.csv
```

## Étape 1 — Ajouter les outputs moteur

Copier tes fichiers CSV générés dans :

```text
data/processed/
```

Fichiers attendus par l’interface :

```text
value_engine_output_Brazil_Japan.csv
value_engine_output_Netherlands_Morocco.csv
```

## Étape 2 — Lancer localement

Depuis le dossier du projet :

```powershell
py -3.9 -m streamlit run app.py
```

## Étape 3 — Déploiement public rapide

Option simple :
- Mettre ce dossier sur GitHub
- Déployer l’app avec Streamlit Community Cloud, Render ou Railway
- Choisir `app.py` comme fichier principal

## Important

QuantBet est un MVP commercial dédié Coupe du Monde 2026.
Le Top 3 est l’arbitrage final visible pour le client.
Le tableau moteur reste disponible pour l’analyse, avec la colonne `decision` masquée.
