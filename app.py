
import streamlit as st
import pandas as pd
from pathlib import Path
from itertools import combinations
import re

# ============================================================
# QuantBet — World Cup 2026 Commercial Interface V10
# Priorité visuelle :
# 1) Top 3 recommandations
# 2) Lecture commerciale
# 3) Message Telegram
# 4) Tableau complet des décisions du moteur
# 5) Premium / cotes longues / combinés
# 6) Bilan après match
#
# The app only reads existing value_engine_output files.
# It does not expose EV/Kelly/edge/fair odds in the public UI.
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

TODAY_MATCHES = [
    {
        "label": "Brazil vs Japan",
        "home": "Brazil",
        "away": "Japan",
        "competition": "World Cup — Round of 32",
        "status": "Today",
    },
    {
        "label": "Netherlands vs Morocco",
        "home": "Netherlands",
        "away": "Morocco",
        "competition": "World Cup — Round of 32",
        "status": "Today",
    },
]

PREMIUM_DEMO_CODE = "premium_demo"

# À remplacer par vos vrais liens quand la chaîne sera créée.
TELEGRAM_PUBLIC_URL = "https://t.me/quantbet_worldcup2026"
TELEGRAM_PREMIUM_URL = "https://t.me/quantbet_premium"

TEAM_ALIASES = {
    "Nederlands": "Netherlands",
    "Nederland": "Netherlands",
    "Holland": "Netherlands",
    "Pays-Bas": "Netherlands",
    "Maroc": "Morocco",
    "Morroco": "Morocco",
    "Brasil": "Brazil",
    "Japon": "Japan",
}


# ============================================================
# Page setup
# ============================================================

st.set_page_config(
    page_title="QuantBet — World Cup 2026",
    page_icon="⚽",
    layout="wide",
)

st.markdown(
    """
<style>
.block-container {
    padding-top: 1.5rem;
}
.hero {
    padding: 30px 32px;
    border-radius: 24px;
    background:
        radial-gradient(circle at 12% 18%, rgba(245, 158, 11, 0.35), transparent 22%),
        radial-gradient(circle at 88% 20%, rgba(220, 38, 38, 0.30), transparent 20%),
        linear-gradient(135deg, #07142f 0%, #123c7c 43%, #047857 100%);
    color: white;
    margin-bottom: 18px;
    border: 1px solid rgba(255,255,255,0.18);
}
.event-pill {
    display: inline-block;
    padding: 7px 12px;
    border-radius: 999px;
    background: rgba(255,255,255,0.15);
    color: #fef3c7;
    border: 1px solid rgba(254, 243, 199, 0.45);
    font-weight: 850;
    letter-spacing: 0.8px;
    font-size: 12px;
    margin-bottom: 8px;
}
.qb-rule-box {
    padding: 14px 18px;
    border-radius: 18px;
    background: linear-gradient(90deg, #fff7ed 0%, #fef3c7 100%);
    border: 1px solid #f59e0b;
    color: #7c2d12;
    font-size: 15px;
    font-weight: 650;
    margin-bottom: 22px;
}
.hero-title {
    font-size: 44px;
    font-weight: 850;
    margin-bottom: 6px;
}
.hero-subtitle {
    font-size: 17px;
    color: #dbeafe;
    max-width: 950px;
}
.top-section {
    padding: 18px 0 4px 0;
}
.reco-card {
    border: 1px solid #dbeafe;
    border-radius: 22px;
    padding: 22px;
    background: linear-gradient(180deg, #ffffff 0%, #eef6ff 65%, #ecfdf5 100%);
    min-height: 280px;
    box-shadow: 0 8px 22px rgba(15, 23, 42, 0.06);
}
.reco-card-main {
    border: 2px solid #16a34a;
    border-radius: 24px;
    padding: 24px;
    background: linear-gradient(180deg, #ffffff 0%, #ecfdf5 70%, #fff7ed 100%);
    min-height: 300px;
    box-shadow: 0 12px 30px rgba(5, 150, 105, 0.16);
}
.reco-rank {
    font-size: 14px;
    font-weight: 800;
    color: #475569;
    margin-bottom: 8px;
}
.reco-title {
    font-size: 24px;
    font-weight: 850;
    color: #0f172a;
    line-height: 1.15;
    margin-bottom: 10px;
}
.reco-sub {
    font-size: 15px;
    color: #475569;
    margin-bottom: 18px;
}
.metric-box {
    padding: 12px 14px;
    border-radius: 16px;
    background-color: white;
    border: 1px solid #e5e7eb;
}
.metric-label {
    color: #64748b;
    font-size: 12px;
    margin-bottom: 2px;
}
.metric-value {
    color: #0f172a;
    font-size: 20px;
    font-weight: 850;
}
.reading-card {
    border: 1px solid #e0e7ff;
    border-radius: 22px;
    padding: 24px;
    background: #f8fafc;
    margin-top: 12px;
    margin-bottom: 18px;
}
.telegram-card {
    border: 1px solid #bfdbfe;
    border-radius: 22px;
    padding: 20px;
    background: #eff6ff;
    margin-bottom: 18px;
}
.match-card {
    border: 1px solid #e8e8e8;
    border-radius: 18px;
    padding: 18px;
    background-color: white;
    margin-bottom: 12px;
}
.locked-card {
    border: 1px solid #f3dbab;
    border-radius: 18px;
    padding: 18px;
    background-color: #fff8e9;
    margin-bottom: 14px;
}
.gray-card {
    border: 1px solid #e5e7eb;
    border-radius: 18px;
    padding: 18px;
    background-color: #f9fafb;
    margin-bottom: 14px;
}
.badge-green {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 999px;
    background-color: #dcfce7;
    color: #166534;
    font-weight: 800;
}
.badge-yellow {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 999px;
    background-color: #fef3c7;
    color: #92400e;
    font-weight: 800;
}
.badge-red {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 999px;
    background-color: #fee2e2;
    color: #991b1b;
    font-weight: 800;
}
.badge-blue {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 999px;
    background-color: #dbeafe;
    color: #1e40af;
    font-weight: 800;
}
.badge-dark {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 999px;
    background-color: #e2e8f0;
    color: #0f172a;
    font-weight: 800;
}
.small-muted {
    color: #64748b;
    font-size: 13px;
}
.section-title {
    font-size: 28px;
    font-weight: 850;
    color: #0f172a;
    margin-top: 12px;
}
.footer-note {
    color: #6b7280;
    font-size: 12px;
}

.model-section {
    border-radius: 24px;
    padding: 24px;
    background:
        radial-gradient(circle at 8% 25%, rgba(34, 197, 94, 0.12), transparent 22%),
        radial-gradient(circle at 90% 10%, rgba(245, 158, 11, 0.12), transparent 24%),
        linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
    border: 1px solid #dbeafe;
    margin-top: 16px;
    margin-bottom: 20px;
}
.model-card {
    border: 1px solid #e2e8f0;
    border-radius: 20px;
    padding: 18px;
    background-color: #ffffff;
    min-height: 170px;
    box-shadow: 0 6px 16px rgba(15, 23, 42, 0.04);
}
.model-card-title {
    font-size: 17px;
    font-weight: 850;
    color: #0f172a;
    margin-bottom: 8px;
}
.model-card-text {
    color: #475569;
    font-size: 14px;
    line-height: 1.45;
}
.telegram-access-card {
    border: 1px solid #bfdbfe;
    border-radius: 24px;
    padding: 24px;
    background:
        linear-gradient(135deg, #eff6ff 0%, #ecfeff 100%);
    margin-bottom: 18px;
}
.telegram-button {
    display: inline-block;
    padding: 12px 18px;
    border-radius: 14px;
    background: #1d4ed8;
    color: white !important;
    font-weight: 850;
    text-decoration: none;
    margin-right: 10px;
    margin-top: 8px;
}
.telegram-button-premium {
    display: inline-block;
    padding: 12px 18px;
    border-radius: 14px;
    background: #047857;
    color: white !important;
    font-weight: 850;
    text-decoration: none;
    margin-top: 8px;
}
.client-note {
    color: #334155;
    font-size: 14px;
    padding: 12px 14px;
    background: #f8fafc;
    border-left: 4px solid #0ea5e9;
    border-radius: 12px;
    margin-top: 10px;
}
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# Helpers
# ============================================================

def normalize_team(x):
    x = str(x).strip()
    return TEAM_ALIASES.get(x, x)


def output_path(home, away, prefix="value_engine_output"):
    home = normalize_team(home)
    away = normalize_team(away)
    return PROCESSED_DIR / f"{prefix}_{home}_{away}.csv".replace(" ", "_")


def read_output(home, away):
    path = output_path(home, away)
    if path.exists():
        try:
            return pd.read_csv(path), path
        except Exception as exc:
            st.error(f"Impossible de lire {path.name}: {exc}")
            return None, path
    return None, path


def safe_float(x, default=0.0):
    try:
        if pd.isna(x):
            return default
        return float(x)
    except Exception:
        return default


def text_value(row, col, default=""):
    try:
        value = row.get(col, default)
        if pd.isna(value):
            return default
        return str(value)
    except Exception:
        return default


def odds_text(x):
    x = safe_float(x, default=0.0)
    if x <= 1:
        return "—"
    return f"{x:.2f}"


def pct_text(x):
    try:
        if x is None or pd.isna(x):
            return "—"
        return f"{100 * float(x):.1f}%"
    except Exception:
        return "—"


# ============================================================
# Public translation
# ============================================================

def public_decision(row):
    d = text_value(row, "decision").strip()

    if d == "BET":
        return "Jouable"
    if d == "SMALL BET / fragile":
        return "Jouable avec prudence"
    if d == "WATCH ONLY":
        return "À surveiller"
    if d == "NO BET":
        return "À éviter"
    if d == "ODDS MISSING":
        return "Cote manquante"
    return "Analyse disponible"


def public_signal(row):
    d = text_value(row, "decision").strip()
    conservative = safe_float(row.get("EV_conservative", 0))
    potential = safe_float(row.get("EV", 0))

    if d == "BET" and conservative >= 0.08:
        return "Très fort"
    if d == "BET":
        return "Fort"
    if d == "SMALL BET / fragile" and potential >= 0.08:
        return "Moyen +"
    if d == "SMALL BET / fragile":
        return "Moyen"
    if d == "WATCH ONLY":
        return "Faible"
    if d == "NO BET":
        return "Négatif"
    return "Non classé"


def public_risk(row):
    d = text_value(row, "decision").strip()
    book = safe_float(row.get("book_odds", 0))
    market = text_value(row, "market").lower()

    if d == "NO BET":
        return "Non recommandé"
    if "correct" in market:
        return "Élevé"
    if d == "SMALL BET / fragile":
        return "Élevé"
    if book >= 6:
        return "Élevé"
    if book >= 3:
        return "Moyen élevé"
    return "Moyen"


def public_potential(row):
    d = text_value(row, "decision").strip()
    potential = safe_float(row.get("EV", 0))

    if d == "NO BET":
        return "Insuffisant"
    if potential >= 0.25:
        return "Très élevé"
    if potential >= 0.12:
        return "Élevé"
    if potential >= 0.05:
        return "Correct"
    if potential > 0:
        return "Faible"
    return "Négatif"


def public_priority(row):
    d = text_value(row, "decision").strip()
    market = text_value(row, "market").lower()
    potential = safe_float(row.get("EV", 0))
    conservative = safe_float(row.get("EV_conservative", 0))
    risk_score = safe_float(row.get("risk_adjusted_score", 0))
    book = safe_float(row.get("book_odds", 0))

    score = 52
    score += max(-0.25, min(0.45, potential)) * 65
    score += max(-0.25, min(0.45, conservative)) * 75
    score += max(-0.2, min(0.4, risk_score)) * 35

    if d == "BET":
        score += 13
    elif d == "SMALL BET / fragile":
        score += 2
    elif d == "WATCH ONLY":
        score -= 8
    elif d == "NO BET":
        score -= 28

    # Les scores exacts peuvent avoir une valeur théorique, mais doivent être
    # visuellement séparés des recommandations principales.
    if "correct" in market:
        score -= 12

    # Cotes très longues = forte variance.
    if book >= 15:
        score -= 8

    return int(max(0, min(100, round(score))))


def badge_for_signal(signal):
    if signal in ["Très fort", "Fort"]:
        return "badge-green"
    if signal in ["Moyen +", "Moyen"]:
        return "badge-yellow"
    if signal == "Négatif":
        return "badge-red"
    return "badge-blue"


def scenario_label(row):
    market = text_value(row, "market").lower()
    sel = text_value(row, "selection").lower()

    if "under" in sel or "both teams score - no" in sel:
        return "Match fermé"
    if "over" in sel or "both teams score - yes" in sel:
        return "Match ouvert"
    if "draw" in sel:
        return "Nul"
    if "win" in sel:
        return "Résultat"
    if "correct" in market:
        return "Score exact"
    if "team goals" in market:
        return "Buts équipe"
    return "Autre"



def row_to_public_dict(r):
    # V9: on conserve les colonnes moteur originales.
    # La seule colonne masquée est "decision" pour éviter que le client joue mécaniquement toutes les lignes.
    return r.to_dict()


def prepare_public_table(df, rows_filter="launch"):
    if df is None or df.empty:
        return pd.DataFrame()

    dfx = df.copy()

    # On conserve le tableau moteur entier.
    # Seule la colonne decision est masquée, comme demandé.
    cols_to_drop = [c for c in dfx.columns if str(c).strip().lower() == "decision"]
    if cols_to_drop:
        dfx = dfx.drop(columns=cols_to_drop)

    return dfx


    return out



# ============================================================
# Ranking selections
# ============================================================

def find_market_row(df, market=None, selection=None):
    if df is None or df.empty:
        return None

    dfx = df.copy()

    if market is not None and "market" in dfx.columns:
        dfx = dfx[dfx["market"].astype(str).str.lower().str.strip() == str(market).lower().strip()]

    if selection is not None and "selection" in dfx.columns:
        dfx = dfx[dfx["selection"].astype(str).str.lower().str.strip() == str(selection).lower().strip()]

    if dfx.empty:
        return None

    return dfx.iloc[0].copy()


def build_custom_row(market, selection, p_model, book_odds, reason, profile, decision="BET"):
    p_model = safe_float(p_model, 0)
    book_odds = safe_float(book_odds, 0)
    p_bookmaker = 1 / book_odds if book_odds > 0 else 0
    fair_odds_model = 1 / p_model if p_model > 0 else 0
    ev = p_model * book_odds - 1 if book_odds > 0 else 0

    return pd.Series({
        "market": market,
        "selection": selection,
        "p_model": p_model,
        "fair_odds_model": fair_odds_model,
        "book_odds": book_odds,
        "p_bookmaker": p_bookmaker,
        "EV": ev,
        "EV_conservative": ev * 0.90,
        "risk_adjusted_score": ev,
        "decision": decision,
        "reason": reason,
        "profile": profile,
    })


def enrich_reason(row, reason, profile):
    if row is None:
        return None
    r = row.copy()
    r["reason"] = reason
    r["profile"] = profile
    return r


def is_brazil_japan(home=None, away=None):
    return normalize_team(home) == "Brazil" and normalize_team(away) == "Japan"


def get_brazil_japan_top3(df):
    # Vision QuantBet validée :
    # 1) X2 Japan ou Draw = angle principal, plus prudent que Japan win sec.
    # 2) Under 2.5 = option prudente cohérente avec match équilibré/fermé.
    # 3) Draw = marché sous-estimé, mais plus risqué que X2.
    if df is None or df.empty:
        return pd.DataFrame()

    draw = find_market_row(df, market="1X2", selection="Draw")
    japan = find_market_row(df, market="1X2", selection="Japan win")
    under25 = find_market_row(df, market="Goals", selection="Under 2.5")

    p_draw = safe_float(draw.get("p_model"), 0) if draw is not None else 0
    p_japan = safe_float(japan.get("p_model"), 0) if japan is not None else 0
    p_x2 = p_draw + p_japan

    # Cote réelle X2 déjà relevée dans les captures précédentes.
    # À remplacer par la cote exacte du bookmaker si elle change.
    x2_odds = 2.222

    x2 = build_custom_row(
        market="Double Chance",
        selection="X2 — Japan ou Draw",
        p_model=p_x2,
        book_odds=x2_odds,
        reason="Angle principal : le modèle voit Brazil surcoté ; X2 couvre Japan + Draw et réduit le risque par rapport à Japan win sec.",
        profile="Principal / prudent",
        decision="BET",
    )

    under25 = enrich_reason(
        under25,
        reason="Option prudente : cohérente avec une lecture de match équilibré, où Brazil ne domine pas assez pour justifier sa cote basse.",
        profile="Prudent / contrôle du risque",
    )

    draw = enrich_reason(
        draw,
        reason="Scénario sous-estimé : le nul est cohérent avec l’idée d’un match plus serré que ce que le marché suggère.",
        profile="Secondaire / value",
    )

    chosen = [x2]
    if under25 is not None:
        chosen.append(under25)
    if draw is not None:
        chosen.append(draw)

    return pd.DataFrame(chosen).head(3)


def is_main_market(row):
    market = text_value(row, "market").lower()
    book = safe_float(row.get("book_odds", 0))

    if "correct" in market:
        return False
    if book >= 12:
        return False
    if "team goals" in market and book >= 8:
        return False
    return True


def get_top_recommendations(df, n=3, home=None, away=None):
    if is_brazil_japan(home, away):
        return get_brazil_japan_top3(df).head(n)

    if df is None or df.empty or "decision" not in df.columns:
        return pd.DataFrame()

    candidates = df[df["decision"].isin(["BET", "SMALL BET / fragile"])].copy()
    candidates = candidates[candidates["book_odds"].fillna(0) > 1.01].copy()

    if candidates.empty:
        return pd.DataFrame()

    candidates["is_main"] = candidates.apply(is_main_market, axis=1)
    candidates["priority"] = candidates.apply(public_priority, axis=1)
    candidates["scenario"] = candidates.apply(scenario_label, axis=1)

    main = candidates[candidates["is_main"]].copy().sort_values("priority", ascending=False)
    other = candidates[~candidates["is_main"]].copy().sort_values("priority", ascending=False)

    chosen = []
    used_scenarios = set()

    for _, r in main.iterrows():
        scen = r["scenario"]
        if scen not in used_scenarios or len(chosen) == 0:
            chosen.append(r)
            used_scenarios.add(scen)
        if len(chosen) >= n:
            break

    if len(chosen) < n:
        for _, r in main.iterrows():
            if not any((r["market"] == c["market"] and r["selection"] == c["selection"]) for c in chosen):
                chosen.append(r)
            if len(chosen) >= n:
                break

    if len(chosen) < n:
        for _, r in other.iterrows():
            chosen.append(r)
            if len(chosen) >= n:
                break

    if not chosen:
        return pd.DataFrame()

    return pd.DataFrame(chosen).head(n)


def get_long_odds(df):
    if df is None or df.empty:
        return pd.DataFrame()

    dfx = df.copy()
    dfx = dfx[dfx["book_odds"].fillna(0) >= 10].copy()

    if "decision" in dfx.columns:
        dfx = dfx[dfx["decision"].isin(["BET", "SMALL BET / fragile", "WATCH ONLY"])].copy()

    if dfx.empty:
        return dfx

    dfx["priority"] = dfx.apply(public_priority, axis=1)
    return dfx.sort_values("priority", ascending=False)


# ============================================================
# Reading and Telegram
# ============================================================


def match_reading(home, away, df):
    if df is None or df.empty:
        return "Analyse non disponible pour le moment."

    if is_brazil_japan(home, away):
        return (
            "Le modèle voit Brazil comme l’issue la plus probable en lecture brute, "
            "mais pas comme la meilleure opportunité. La cote Brazil est jugée trop basse par rapport au risque estimé. "
            "L’angle QuantBet n’est donc pas “Japan gagne sec”, mais plutôt “Brazil ne gagne pas”. "
            "C’est pourquoi le choix principal devient X2 — Japan ou Draw : il combine sous-estimation du marché, cohérence du scénario et prudence de cote. "
            "Under 2.5 complète cette lecture comme option plus défensive, puis Draw reste une value secondaire cohérente."
        )

    parts = []

    one_x_two = df[df["market"].astype(str).str.lower().eq("1x2")] if "market" in df.columns else pd.DataFrame()
    if not one_x_two.empty and "p_model" in one_x_two.columns:
        fav = one_x_two.sort_values("p_model", ascending=False).iloc[0]
        parts.append(
            f"Le modèle voit **{text_value(fav, 'selection')}** comme l’issue la plus probable en lecture brute."
        )

        top = get_top_recommendations(df, n=3, home=home, away=away)
        if not top.empty:
            top_selections = set(top["selection"].astype(str).tolist())
            fav_sel = text_value(fav, "selection")
            if fav_sel not in top_selections:
                parts.append(
                    "Cependant, l’issue la plus probable n’est pas forcément la meilleure opportunité : "
                    "l’arbitrage final combine sous-estimation du marché, prudence de cote et cohérence du scénario."
                )

    under25 = df[df["selection"].astype(str).str.lower().eq("under 2.5")] if "selection" in df.columns else pd.DataFrame()
    if not under25.empty:
        p = safe_float(under25.iloc[0].get("p_model"))
        if p >= 0.60:
            parts.append("La tendance générale penche vers un match plutôt fermé.")
        elif p <= 0.45:
            parts.append("La tendance générale penche vers un match plus ouvert.")
        else:
            parts.append("Le scénario de buts reste assez équilibré.")

    top = get_top_recommendations(df, n=3, home=home, away=away)
    if top.empty:
        parts.append("Aucune recommandation forte n’est validée à ce stade.")
    else:
        best = top.iloc[0]
        parts.append(
            f"La recommandation principale ressort sur **{text_value(best, 'selection')}**. "
            "Elle est mise en avant car elle combine lecture du modèle, avantage de marché et gestion du risque."
        )

    return " ".join(parts)


def telegram_text(home, away, df):
    if df is None:
        return f"⚽ {home} vs {away}\n\nAnalyse indisponible pour le moment."

    top = get_top_recommendations(df, n=3, home=home, away=away)

    msg = f"⚽ {home} vs {away}\n\n"
    msg += "📌 Lecture QuantBet :\n"
    msg += match_reading(home, away, df) + "\n\n"

    if top.empty:
        msg += "🎯 Top recommandations : Aucun signal validé pour le moment.\n"
    else:
        msg += "🎯 Top 3 QuantBet :\n"
        for k, (_, r) in enumerate(top.iterrows(), start=1):
            msg += (
                f"{k}) {text_value(r, 'selection')} "
                f"@ {odds_text(r.get('book_odds'))} | "
                f"Signal: {public_signal(r)} | Risque: {public_risk(r)}\n"
            )

    long_odds = get_long_odds(df)
    if not long_odds.empty:
        msg += "\n🚀 Cote longue à surveiller : "
        r = long_odds.iloc[0]
        msg += f"{text_value(r, 'selection')} @ {odds_text(r.get('book_odds'))}\n"

    msg += "\n⚠️ Analyse probabiliste. Aucun résultat n’est garanti."
    return msg


# ============================================================
# Combinations
# ============================================================

def build_combos(df):
    if df is None or df.empty or "decision" not in df.columns:
        return pd.DataFrame()

    candidates = df[df["decision"].isin(["BET", "SMALL BET / fragile"])].copy()
    candidates = candidates[candidates["book_odds"].fillna(0) > 1.01].copy()
    candidates = candidates[candidates.apply(is_main_market, axis=1)].copy()

    if candidates.empty:
        return pd.DataFrame()

    candidates["priority"] = candidates.apply(public_priority, axis=1)
    candidates["scenario"] = candidates.apply(scenario_label, axis=1)
    candidates = candidates.sort_values("priority", ascending=False).head(10)

    rows = []
    for i, j in combinations(range(len(candidates)), 2):
        r1 = candidates.iloc[i]
        r2 = candidates.iloc[j]

        combined_odds = safe_float(r1.get("book_odds"), 1) * safe_float(r2.get("book_odds"), 1)
        same_scenario = r1["scenario"] == r2["scenario"]

        if same_scenario:
            combo_type = "Agressif"
            risk = "Corrélé"
            adjustment = -8
        elif combined_odds >= 7:
            combo_type = "Audacieux"
            risk = "Élevé"
            adjustment = -4
        elif combined_odds >= 3:
            combo_type = "Équilibré"
            risk = "Moyen"
            adjustment = 0
        else:
            combo_type = "Prudent"
            risk = "Modéré"
            adjustment = 2

        priority = int(round((r1["priority"] + r2["priority"]) / 2 + adjustment))
        priority = max(0, min(100, priority))

        rows.append({
            "Type": combo_type,
            "Combiné": f"{text_value(r1, 'selection')} + {text_value(r2, 'selection')}",
            "Marchés": f"{text_value(r1, 'market')} / {text_value(r2, 'market')}",
            "Cote combinée": f"{combined_odds:.2f}",
            "Risque": risk,
            "Priorité": f"{priority}/100",
            "Lecture": "Même scénario" if same_scenario else "Scénarios complémentaires",
        })

    out = pd.DataFrame(rows)
    if out.empty:
        return out

    out["_p"] = out["Priorité"].str.replace("/100", "", regex=False).astype(int)
    return out.sort_values("_p", ascending=False).drop(columns="_p").head(8)


# ============================================================
# Settlement / after match
# ============================================================

def parse_correct_score(selection):
    # Example: Brazil 1-0 Japan
    match = re.search(r"(\d+)\s*-\s*(\d+)", str(selection))
    if match:
        return int(match.group(1)), int(match.group(2))
    return None


def settle_selection(row, home_goals, away_goals):
    market = text_value(row, "market").lower()
    sel = text_value(row, "selection")
    sel_low = sel.lower()
    total = home_goals + away_goals

    if market == "1x2":
        if "draw" in sel_low:
            return home_goals == away_goals
        if "win" in sel_low:
            if sel_low.startswith("brazil") or sel_low.startswith("netherlands") or sel_low.startswith("south africa") or sel_low.startswith("germany") or sel_low.startswith("france") or sel_low.startswith("spain") or sel_low.startswith("portugal"):
                return home_goals > away_goals
            return away_goals > home_goals

    if market == "goals":
        line_match = re.search(r"(over|under)\s+(\d+\.?\d*)", sel_low)
        if line_match:
            side = line_match.group(1)
            line = float(line_match.group(2))
            return total > line if side == "over" else total < line

    if market == "btts":
        yes = "yes" in sel_low
        btts = home_goals >= 1 and away_goals >= 1
        return btts if yes else not btts

    if market == "team goals":
        line_match = re.search(r"(over|under)\s+(\d+\.?\d*)", sel_low)
        if line_match:
            side = line_match.group(1)
            line = float(line_match.group(2))
            # First team mentioned is home if selection starts with home team name in the output.
            # Fallback: if selection starts with Japan/Morocco, treat away.
            team_goals = away_goals if ("japan" in sel_low or "morocco" in sel_low) else home_goals
            return team_goals > line if side == "over" else team_goals < line

    if "correct" in market:
        score = parse_correct_score(sel)
        if score is not None:
            return (home_goals, away_goals) == score

    return None


def after_match_bilan(df, home_goals, away_goals):
    if df is None or df.empty:
        return pd.DataFrame(), {}

    top = get_top_recommendations(df, n=3, home=home, away=away)
    if top.empty:
        return pd.DataFrame(), {}

    rows = []
    won = 0
    lost = 0
    unknown = 0

    for _, r in top.iterrows():
        result = settle_selection(r, home_goals, away_goals)
        if result is True:
            status = "Gagné"
            won += 1
        elif result is False:
            status = "Perdu"
            lost += 1
        else:
            status = "Non évalué"
            unknown += 1

        rows.append({
            "Marché": text_value(r, "market"),
            "Sélection": text_value(r, "selection"),
            "Cote": odds_text(r.get("book_odds")),
            "Priorité": f"{public_priority(r)}/100",
            "Résultat": status,
        })

    summary = {"won": won, "lost": lost, "unknown": unknown}
    return pd.DataFrame(rows), summary


# ============================================================
# UI Header
# ============================================================

st.markdown(
    """
<div class="hero">
    <div class="event-pill">WORLD CUP 2026 SPECIAL MODEL</div>
    <div class="hero-title">⚽ QuantBet</div>
    <div class="hero-subtitle">
        Plateforme dédiée à la Coupe du Monde 2026 : Top recommandations, lecture commerciale des matchs et sélection disciplinée des opportunités.
    </div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="qb-rule-box">
<b>Règle QuantBet :</b> suivre uniquement le <b>Top 3 recommandations</b>. 
Le Top 3 est l’arbitrage final ; le tableau moteur sert à l’analyse et ne doit pas être joué ligne par ligne. 
Modèle dédié à la <b>Coupe du Monde 2026</b>. 18+ uniquement.
</div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# Sidebar
# ============================================================

st.sidebar.header("Matchs du jour")

selected_label = st.sidebar.selectbox(
    "Choisir un match",
    [m["label"] for m in TODAY_MATCHES],
)

selected = next(m for m in TODAY_MATCHES if m["label"] == selected_label)
home = normalize_team(selected["home"])
away = normalize_team(selected["away"])

st.sidebar.write(f"**Compétition:** {selected['competition']}")
st.sidebar.write(f"**Match:** {home} vs {away}")

st.sidebar.divider()
st.sidebar.header("Accès")

mode = st.sidebar.radio(
    "Mode",
    ["Launch Week", "Free", "Premium"],
    index=0,
)

premium_unlocked = mode == "Launch Week"

if mode == "Premium":
    code = st.sidebar.text_input("Code Premium", type="password")
    premium_unlocked = code == PREMIUM_DEMO_CODE
    if code and premium_unlocked:
        st.sidebar.success("Premium débloqué.")
    elif code:
        st.sidebar.error("Code invalide.")

st.sidebar.caption("Code local de test : premium_demo")

# ============================================================
# Load data
# ============================================================

df, path = read_output(home, away)

# ============================================================
# Match availability
# ============================================================

st.subheader("Matchs disponibles aujourd’hui")

cols = st.columns(len(TODAY_MATCHES))
for col, m in zip(cols, TODAY_MATCHES):
    mdf, mpath = read_output(m["home"], m["away"])
    status = "✅ Analyse prête" if mdf is not None else "⏳ Analyse à générer"
    with col:
        st.markdown(
            f"""
<div class="match-card">
    <b>{m['label']}</b><br>
    <span class="small-muted">{m['competition']}</span><br><br>
    {status}
</div>
""",
            unsafe_allow_html=True,
        )

st.divider()
st.markdown(f'<div class="section-title">Analyse : {home} vs {away}</div>', unsafe_allow_html=True)

if df is None:
    st.info(
        f"L’interface attend le fichier `{path.name}` dans `data/processed`. "
        "Dès que ce fichier existe, les décisions seront affichées automatiquement."
    )
    st.stop()

# ============================================================
# 1. Top 3 recommendations — most visible part
# ============================================================

st.markdown('<div class="top-section"><div class="section-title">Top 3 recommandations QuantBet</div></div>', unsafe_allow_html=True)
st.markdown(
    """
<div class="qb-rule-box">
<b>À suivre :</b> ces 3 recommandations sont l’arbitrage final QuantBet. 
Les autres lignes du tableau sont conservées pour lecture et contexte, pas pour être jouées automatiquement.
</div>
""",
    unsafe_allow_html=True,
)

top3 = get_top_recommendations(df, n=3, home=home, away=away)

if top3.empty:
    st.info("Aucune recommandation principale validée pour ce match.")
else:
    reco_cols = st.columns(3)

    for idx, (_, r) in enumerate(top3.iterrows(), start=1):
        with reco_cols[idx - 1]:
            card_class = "reco-card-main" if idx == 1 else "reco-card"
            badge_class = badge_for_signal(public_signal(r))
            st.markdown(
                f"""
<div class="{card_class}">
    <div class="reco-rank">RECOMMANDATION #{idx}</div>
    <span class="{badge_class}">{public_signal(r)}</span>
    <div class="reco-title">{text_value(r, 'selection')}</div>
    <div class="reco-sub">{text_value(r, 'market')} — {scenario_label(r)}</div>
    <div class="metric-box">
        <div class="metric-label">Cote</div>
        <div class="metric-value">{odds_text(r.get('book_odds'))}</div>
    </div>
    <br>
    <div class="metric-box">
        <div class="metric-label">Statut QuantBet</div>
        <div class="metric-value">Sélection validée</div>
    </div>
    <br>
    <b>Profil :</b> {text_value(r, 'profile', scenario_label(r))}<br>
    <b>Risque :</b> {public_risk(r)}<br>
    <div class="small-muted" style="margin-top:10px;">{text_value(r, 'reason', '')}</div>
</div>
""",
                unsafe_allow_html=True,
            )

# ============================================================
# 2. What QuantBet does — commercial model explanation
# ============================================================

st.markdown('<div class="section-title">Pourquoi QuantBet est différent ?</div>', unsafe_allow_html=True)
st.markdown(
    """
<div class="model-section">
    <div class="client-note">
        QuantBet est un moteur quantitatif dédié à la Coupe du Monde 2026. 
        Les recommandations ne sont pas de simples pronostics : elles résultent d’une lecture probabiliste du match et d’un arbitrage discipliné face aux cotes du marché.
    </div>
</div>
""",
    unsafe_allow_html=True,
)

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.markdown(
        """
<div class="model-card">
    <div class="model-card-title">Approche quantitative</div>
    <div class="model-card-text">
        Le moteur estime les scénarios du match à partir d’une modélisation statistique des buts, des scores et des dynamiques d’équipes.
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

with m2:
    st.markdown(
        """
<div class="model-card">
    <div class="model-card-title">Culture actuarielle</div>
    <div class="model-card-text">
        QuantBet ne cherche pas seulement l’issue la plus probable : il compare probabilité, risque et prix du marché pour éviter les choix mal rémunérés.
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

with m3:
    st.markdown(
        """
<div class="model-card">
    <div class="model-card-title">Arbitrage de décision</div>
    <div class="model-card-text">
        Le Top 3 est l’arbitrage final. Le tableau complet reste utile pour comprendre le match, mais il ne doit pas être joué ligne par ligne.
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

with m4:
    st.markdown(
        """
<div class="model-card">
    <div class="model-card-title">Spécial World Cup 2026</div>
    <div class="model-card-text">
        L’interface est construite pour suivre les matchs de Coupe du Monde 2026 avec une lecture claire, commerciale et exploitable.
    </div>
</div>
""",
        unsafe_allow_html=True,
    )


# ============================================================
# 2. Commercial reading — visible directly
# ============================================================

st.markdown('<div class="section-title">Lecture commerciale du match</div>', unsafe_allow_html=True)
st.markdown(
    f"""
<div class="reading-card">
{match_reading(home, away, df)}
</div>
""",
    unsafe_allow_html=True,
)

# ============================================================
# 3. Telegram message — visible directly
# ============================================================

st.markdown('<div class="section-title">Accès Telegram QuantBet</div>', unsafe_allow_html=True)
st.markdown(
    f"""
<div class="telegram-access-card">
    <h3>Rejoindre la communauté QuantBet</h3>
    <p>
        Recevez les recommandations QuantBet, les lectures avant match et les bilans après match directement sur Telegram.
        La chaîne publique donne accès aux signaux essentiels ; l’accès Premium débloque les analyses avancées.
    </p>
    <a class="telegram-button" href="{TELEGRAM_PUBLIC_URL}" target="_blank">Chaîne publique</a>
    <a class="telegram-button-premium" href="{TELEGRAM_PREMIUM_URL}" target="_blank">Accès Premium</a>
</div>
""",
    unsafe_allow_html=True,
)



# ============================================================
# 4. Details
# ============================================================

tab_table, tab_premium, tab_long, tab_combo, tab_bilan = st.tabs(
    [
        "Tableau complet",
        "Premium",
        "Cotes longues",
        "Combinés",
        "Bilan après match",
    ]
)

# -------------------------
# Full table
# -------------------------

with tab_table:
    st.markdown("### Tableau complet des marchés analysés")
    st.caption("Tableau moteur complet : toutes les métriques sont conservées pour l’analyse. Seule la colonne decision est masquée.")

    if mode == "Free":
        table_df = prepare_public_table(df, rows_filter="free")
        st.dataframe(table_df, use_container_width=True, hide_index=True)
        st.markdown(
            """
<div class="locked-card">
<b>🔒 Le tableau complet est ouvert pendant la Launch Week et réservé Premium après lancement.</b>
</div>
""",
            unsafe_allow_html=True,
        )
    elif mode == "Launch Week":
        table_df = prepare_public_table(df, rows_filter="launch")
        st.dataframe(table_df, use_container_width=True, hide_index=True)
    else:
        if premium_unlocked:
            table_df = prepare_public_table(df, rows_filter="premium")
            st.dataframe(table_df, use_container_width=True, hide_index=True)
        else:
            st.warning("Premium verrouillé.")
            table_df = prepare_public_table(df, rows_filter="free")
            st.dataframe(table_df, use_container_width=True, hide_index=True)

# -------------------------
# Premium interpretation
# -------------------------

with tab_premium:
    st.markdown("### Section Premium")
    if mode == "Free":
        st.markdown(
            """
<div class="locked-card">
<b>🔒 Premium débloque :</b><br>
- analyse complète de tous les marchés ;<br>
- signaux secondaires ;<br>
- cotes longues ;<br>
- combinés ;<br>
- rapport d’avant-match ;<br>
- bilan après match ;<br>
- publication Telegram privée.
</div>
""",
            unsafe_allow_html=True,
        )
    elif mode == "Launch Week" or premium_unlocked:
        secondary = df[df["decision"].isin(["SMALL BET / fragile", "WATCH ONLY"])].copy() if "decision" in df.columns else pd.DataFrame()
        if secondary.empty:
            st.info("Aucun signal secondaire significatif.")
        else:
            secondary["priority"] = secondary.apply(public_priority, axis=1)
            secondary = secondary.sort_values("priority", ascending=False).head(12)
            st.dataframe(prepare_public_table(secondary, rows_filter="premium"), use_container_width=True, hide_index=True)
    else:
        st.warning("Premium verrouillé.")

# -------------------------
# Long odds
# -------------------------

with tab_long:
    st.markdown("### Cotes longues")
    st.caption("Séparées des Top 3 pour éviter de confondre recommandation principale et pari très risqué.")

    longs = get_long_odds(df)
    if longs.empty:
        st.info("Aucune cote longue exploitable détectée.")
    else:
        if mode == "Free":
            st.markdown(
                """
<div class="locked-card">
<b>🔒 Cotes longues réservées Premium.</b><br>
Ces marchés sont plus risqués et doivent être interprétés avec prudence.
</div>
""",
                unsafe_allow_html=True,
            )
        else:
            st.dataframe(prepare_public_table(longs, rows_filter="premium"), use_container_width=True, hide_index=True)

# -------------------------
# Combos
# -------------------------

with tab_combo:
    st.markdown("### Combinés")
    combos = build_combos(df)

    if combos.empty:
        st.info("Aucun combiné propre détecté.")
    elif mode == "Free":
        st.markdown(
            """
<div class="locked-card">
<b>🔒 Combinés réservés Premium.</b><br>
Les combinés augmentent le risque. Ils sont réservés aux membres qui veulent une lecture plus avancée.
</div>
""",
            unsafe_allow_html=True,
        )
    else:
        st.dataframe(combos, use_container_width=True, hide_index=True)

# -------------------------
# After match bilan
# -------------------------

with tab_bilan:
    st.markdown("### Bilan après match")

    c1, c2 = st.columns(2)
    with c1:
        home_goals = st.number_input(f"Buts {home}", min_value=0, max_value=20, value=0, step=1)
    with c2:
        away_goals = st.number_input(f"Buts {away}", min_value=0, max_value=20, value=0, step=1)

    bilan_df, summary = after_match_bilan(df, int(home_goals), int(away_goals))

    st.markdown(f"**Score renseigné : {home} {int(home_goals)} - {int(away_goals)} {away}**")

    if bilan_df.empty:
        st.info("Aucune recommandation à évaluer.")
    else:
        st.dataframe(bilan_df, use_container_width=True, hide_index=True)

        won = summary.get("won", 0)
        lost = summary.get("lost", 0)
        unknown = summary.get("unknown", 0)

        b1, b2, b3 = st.columns(3)
        b1.metric("Gagné", won)
        b2.metric("Perdu", lost)
        b3.metric("Non évalué", unknown)

        if won > lost:
            st.success("Bilan positif sur les recommandations principales.")
        elif won == lost:
            st.info("Bilan neutre sur les recommandations principales.")
        else:
            st.warning("Bilan négatif sur les recommandations principales. À noter dans le suivi de performance.")

# ============================================================
# Standalone commercial offer — visible at the end
# ============================================================

st.divider()
st.markdown('<div class="section-title">Offre QuantBet Coupe du Monde 2026</div>', unsafe_allow_html=True)
st.markdown(
    """
<div class="client-note">
Choisissez votre niveau d’accès. L’offre est séparée des tableaux d’analyse pour rester claire, commerciale et attractive.
</div>
""",
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(
        """
<div class="gray-card">
<h3>Launch Week</h3>
<b>Gratuit 7 jours</b><br><br>
- Top 3 QuantBet<br>
- lecture commerciale<br>
- tableau moteur complet<br>
- cotes longues visibles<br>
- bilan après match
</div>
""",
        unsafe_allow_html=True,
    )

with c2:
    st.markdown(
        """
<div class="gray-card">
<h3>Free</h3>
<b>Après lancement</b><br><br>
- signal principal du jour<br>
- lecture courte<br>
- accès Telegram public<br>
- accès limité<br>
- pas de combinés<br>
- pas de cotes longues
</div>
""",
        unsafe_allow_html=True,
    )

with c3:
    st.markdown(
        """
<div class="gray-card">
<h3>Premium</h3>
<b>Accès complet</b><br><br>
- Top 3 complet<br>
- tous les marchés analysés<br>
- cotes longues<br>
- combinés<br>
- rapport complet<br>
- bilan quotidien<br>
- accès Telegram Premium
</div>
""",
        unsafe_allow_html=True,
    )

st.success(
    "QuantBet ne vend pas une certitude : QuantBet fournit une lecture quantitative dédiée Coupe du Monde 2026 et une sélection disciplinée des opportunités."
)

st.caption("QuantBet — World Cup 2026 MVP Site")
