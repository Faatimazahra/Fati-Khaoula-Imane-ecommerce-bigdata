
import streamlit as st
from pymongo import MongoClient
import pandas as pd
import plotly.express as px

# =========================================================
# 1. CONFIGURATION ET PALETTE DE COULEURS
# =========================================================
st.set_page_config(
    page_title="Analyse e-commerce",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

VERT_FONCE = "#0A3323"
VERT_MOUSSE = "#839958"
BEIGE = "#F7F4D5"
ROSE = "#D3968C"
VERT_BLEUTE = "#105666"
BLANC = "#FFFFFF"
VERT_CLAIR = "#B8C99A"

TRADUCTION_SEGMENTS = {
    "Regular Customers": "Clients réguliers",
    "Champions": "Champions",
    "At Risk": "À risque",
    "Loyal Customers": "Clients fidèles",
    "New Customers": "Nouveaux clients"
}

COULEURS_SEGMENTS = {
    "Clients réguliers": VERT_MOUSSE,
    "Champions": VERT_FONCE,
    "À risque": ROSE,
    "Clients fidèles": VERT_BLEUTE,
    "Nouveaux clients": VERT_CLAIR
}

# =========================================================
# 2. STYLE CSS
# =========================================================
st.markdown("""
<style>
.stApp {
    background-color: #F7F4D5;
    color: #0A3323;
}
[data-testid="stHeader"] {
    background-color: #F7F4D5;
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp p, .stApp label, .stApp .stMarkdown,
.stApp .stCaption {
    color: #0A3323 !important;
}
::selection {
    background-color: #839958;
    color: #FFFFFF;
}
[data-testid="stSidebar"] {
    background-color: #0A3323;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] .stCaption {
    color: #F7F4D5 !important;
}
[data-testid="stSidebar"] input {
    background-color: #FFFFFF !important;
    color: #0A3323 !important;
    -webkit-text-fill-color: #0A3323 !important;
}
[data-testid="stSidebar"] input::placeholder {
    color: #839958 !important;
    -webkit-text-fill-color: #839958 !important;
    opacity: 1 !important;
}
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E4E1C8;
    padding: 22px;
    border-radius: 16px;
    box-shadow: 0 4px 0 #B8C99A,
                0 7px 14px rgba(10,51,35,0.08);
}
[data-testid="stMetricLabel"] {
    color: #105666 !important;
}
[data-testid="stMetricValue"] {
    color: #0A3323 !important;
    font-weight: 800;
}

/* Navigation principale : boutons avec effet 3D */
[data-testid="stMain"] div[data-testid="stRadio"] > label {
    display: none;
}
[data-testid="stMain"] div[data-testid="stRadio"] div[role="radiogroup"] {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    padding: 12px 0 18px 0;
    align-items: center;
}
[data-testid="stMain"] div[data-testid="stRadio"]
div[role="radiogroup"] label {
    background: linear-gradient(145deg, #FFFFFF, #F0EED8) !important;
    border: 1px solid #839958 !important;
    border-radius: 13px !important;
    padding: 13px 19px !important;
    box-shadow: 0 5px 0 #839958,
                0 8px 14px rgba(10,51,35,0.12) !important;
    transform: translateY(0);
    transition: all 0.18s ease;
}
[data-testid="stMain"] div[data-testid="stRadio"]
div[role="radiogroup"] label p {
    color: #0A3323 !important;
    font-weight: 700 !important;
    font-size: 14px !important;
}
[data-testid="stMain"] div[data-testid="stRadio"]
div[role="radiogroup"] label:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 0 #839958,
                0 12px 18px rgba(10,51,35,0.16) !important;
}
[data-testid="stMain"] div[data-testid="stRadio"]
div[role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(145deg, #105666, #0A3323) !important;
    border-color: #0A3323 !important;
    box-shadow: 0 3px 0 #839958,
                0 5px 10px rgba(10,51,35,0.2) !important;
    transform: translateY(2px);
}
[data-testid="stMain"] div[data-testid="stRadio"]
div[role="radiogroup"] label:has(input:checked) p {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}
[data-testid="stAlert"] p {
    color: #F7F4D5 !important;
}
[data-testid="stDataFrame"] {
    border: 1px solid #D9D7BC;
    border-radius: 12px;
}
.stDownloadButton button {
    background-color: #0A3323 !important;
    color: #FFFFFF !important;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
}
.stDownloadButton button p {
    color: #FFFFFF !important;
}
hr {
    border-color: #D9D7BC;
}

/* Masquer le bouton Déployer et la barre d'outils */
[data-testid="stAppDeployButton"],
[data-testid="stToolbar"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. FONCTIONS
# =========================================================
def connecter_mongodb():
    client = MongoClient(
        "mongodb://mongos:27017/",
        serverSelectionTimeoutMS=5000
    )
    client.admin.command("ping")
    return client["ecommerce"]["customer_rfm"]


def styliser_graphique(fig, hauteur=420):
    fig.update_layout(
        template="plotly_white",
        height=hauteur,
        paper_bgcolor=BEIGE,
        plot_bgcolor=BLANC,
        font=dict(family="Arial", size=13, color=VERT_FONCE),
        title_font=dict(size=18, color=VERT_FONCE),
        legend=dict(
            title_font=dict(color=VERT_FONCE),
            font=dict(color=VERT_FONCE)
        ),
        margin=dict(l=35, r=35, t=65, b=45),
        xaxis=dict(
            title_font=dict(color=VERT_FONCE),
            tickfont=dict(color=VERT_FONCE),
            gridcolor="#E5E1C8"
        ),
        yaxis=dict(
            title_font=dict(color=VERT_FONCE),
            tickfont=dict(color=VERT_FONCE),
            gridcolor="#E5E1C8"
        )
    )
    return fig


def traduire_segments(dataframe):
    resultat = dataframe.copy()
    if "segment" in resultat.columns:
        resultat["segment"] = resultat["segment"].map(
            lambda valeur: TRADUCTION_SEGMENTS.get(valeur, valeur)
        )
    return resultat


def creer_repartition(dataframe):
    repartition = (
        dataframe["segment"]
        .map(lambda valeur: TRADUCTION_SEGMENTS.get(valeur, valeur))
        .value_counts()
        .rename_axis("Segment")
        .reset_index(name="Nombre de clients")
    )
    return repartition


# =========================================================
# 4. CHARGEMENT DES DONNÉES DEPUIS MONGODB
# =========================================================
try:
    collection = connecter_mongodb()
    donnees = list(collection.find({}, {"_id": 0}))
    df = pd.DataFrame(donnees)

    if df.empty:
        st.warning("Aucune donnée client n'est disponible dans MongoDB.")
        st.stop()

    colonnes_numeriques = [
        "client", "recency", "frequency", "monetary",
        "r_score", "f_score", "m_score", "rfm_score"
    ]

    for colonne in colonnes_numeriques:
        if colonne in df.columns:
            df[colonne] = pd.to_numeric(
                df[colonne],
                errors="coerce"
            )

    # =====================================================
    # 5. FILTRES DANS LA BARRE LATÉRALE
    # =====================================================
    st.sidebar.title("Navigation et filtres")
    st.sidebar.caption("Explorez vos données clients")

    segments_disponibles = sorted(
        df["segment"].dropna().unique().tolist()
    )

    options_segments = ["Tous"] + [
        TRADUCTION_SEGMENTS.get(segment, segment)
        for segment in segments_disponibles
    ]

    segment_choisi_fr = st.sidebar.radio(
        "Segment client",
        options_segments,
        index=0
    )

    correspondance_segments = {
        traduction: original
        for original, traduction in TRADUCTION_SEGMENTS.items()
    }

    segment_choisi = (
        "Tous" if segment_choisi_fr == "Tous"
        else correspondance_segments.get(
            segment_choisi_fr,
            segment_choisi_fr
        )
    )

    recherche = st.sidebar.text_input(
        "🔎 Rechercher un client par ID",
        placeholder="Saisissez l'identifiant client..."
    )

    st.sidebar.divider()
    st.sidebar.markdown("**Informations sur le projet**")
    st.sidebar.caption(
        "Analyse e-commerce\n\n"
        "Big Data et analyse RFM"
    )

    # =====================================================
    # 6. APPLICATION DES FILTRES
    # =====================================================
    donnees_filtrees = df.copy()

    if segment_choisi != "Tous":
        donnees_filtrees = donnees_filtrees[
            donnees_filtrees["segment"] == segment_choisi
        ]

    if recherche.strip():
        donnees_filtrees = donnees_filtrees[
            donnees_filtrees["client"].astype(str).str.contains(
                recherche.strip(),
                na=False
            )
        ]

    if donnees_filtrees.empty:
        st.warning(
            "Aucun client ne correspond aux filtres sélectionnés."
        )
        st.stop()

    # =====================================================
    # 7. NAVIGATION PRINCIPALE
    # =====================================================
    pages = [
        "🏠 Vue d'ensemble",
        "👥 Segmentation des clients",
        "🏆 Top 5 des clients",
        "📋 Détails des clients"
    ]

    page_choisie = st.radio(
        "Navigation principale",
        pages,
        index=0,
        horizontal=True,
        label_visibility="collapsed"
    )

    st.divider()

    # =====================================================
    # 8. TITRE DU TABLEAU DE BORD
    # =====================================================
    st.markdown(
        f"""
        <h1 style="
            color:{VERT_FONCE};
            font-size:38px;
            font-weight:800;
            margin-top:5px;
            margin-bottom:5px;
        ">
            🛒 Analyse e-commerce
        </h1>
        <p style="
            color:{VERT_MOUSSE};
            font-size:14px;
            letter-spacing:1px;
        ">
            INTELLIGENCE CLIENT | ANALYSE RFM
        </p>
        """,
        unsafe_allow_html=True
    )

    st.success("Connexion à MongoDB établie avec succès.")

    # =====================================================
    # 9. PAGE : VUE D'ENSEMBLE
    # =====================================================
    if page_choisie == "🏠 Vue d'ensemble":

        st.subheader("📊 Indicateurs clés de performance")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Nombre de clients",
            f"{len(donnees_filtrees):,}"
        )

        col2.metric(
            "Montant total des achats",
            f"{donnees_filtrees['monetary'].sum():,.2f}"
        )

        col3.metric(
            "Fréquence moyenne",
            f"{donnees_filtrees['frequency'].mean():.2f}"
        )

        col4.metric(
            "Récence moyenne",
            f"{donnees_filtrees['recency'].mean():.1f} jours"
        )

        st.divider()
        st.subheader("🌿 Aperçu de la clientèle")

        repartition = creer_repartition(donnees_filtrees)
        gauche, droite = st.columns(2)

        with gauche:

            fig = px.pie(
                repartition,
                names="Segment",
                values="Nombre de clients",
                hole=0.58,
                color="Segment",
                color_discrete_map=COULEURS_SEGMENTS,
                title="Répartition des clients"
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent",
                textfont=dict(color=BLANC, size=13)
            )

            st.plotly_chart(
                styliser_graphique(fig, 360),
                use_container_width=True
            )

        with droite:

            fig = px.bar(
                repartition,
                x="Segment",
                y="Nombre de clients",
                color="Segment",
                color_discrete_map=COULEURS_SEGMENTS,
                text="Nombre de clients",
                title="Nombre de clients par segment"
            )

            fig.update_traces(
                textposition="outside",
                textfont=dict(color=VERT_FONCE)
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(
                styliser_graphique(fig, 360),
                use_container_width=True
            )

    # =====================================================
    # 10. PAGE : SEGMENTATION DES CLIENTS
    # =====================================================
    elif page_choisie == "👥 Segmentation des clients":

        st.subheader("👥 Segmentation des clients")

        repartition = creer_repartition(donnees_filtrees)
        total = len(donnees_filtrees)

        gauche, droite = st.columns(2)

        with gauche:

            fig = px.pie(
                repartition,
                names="Segment",
                values="Nombre de clients",
                hole=0.55,
                color="Segment",
                color_discrete_map=COULEURS_SEGMENTS,
                title="Répartition des clients"
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent",
                textfont=dict(color=BLANC, size=14)
            )

            st.plotly_chart(
                styliser_graphique(fig, 440),
                use_container_width=True
            )

        with droite:

            fig = px.bar(
                repartition,
                x="Segment",
                y="Nombre de clients",
                color="Segment",
                color_discrete_map=COULEURS_SEGMENTS,
                text="Nombre de clients",
                title="Nombre de clients par segment"
            )

            fig.update_traces(
                textposition="outside",
                textfont=dict(color=VERT_FONCE, size=13)
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(
                styliser_graphique(fig, 440),
                use_container_width=True
            )

        st.subheader("Statistiques par segment")

        repartition["Pourcentage"] = (
            repartition["Nombre de clients"] / total * 100
        ).round(2)

        st.dataframe(
            repartition,
            use_container_width=True,
            hide_index=True
        )

    # =====================================================
    # 11. PAGE : TOP 5 DES CLIENTS
    # =====================================================
    elif page_choisie == "🏆 Top 5 des clients":

        st.subheader("🏆 Les 5 meilleurs clients")

        top_clients = donnees_filtrees.nlargest(
            5,
            "monetary"
        ).copy()

        top_clients["Identifiant client"] = (
            top_clients["client"].astype("Int64").astype(str)
        )

        top_clients["Segment"] = top_clients["segment"].map(
            lambda valeur: TRADUCTION_SEGMENTS.get(valeur, valeur)
        )

        fig = px.bar(
            top_clients.sort_values("monetary"),
            x="monetary",
            y="Identifiant client",
            orientation="h",
            color="Segment",
            color_discrete_map=COULEURS_SEGMENTS,
            text="monetary",
            title="Classement selon le montant total des achats",
            labels={
                "monetary": "Montant total des achats",
                "Identifiant client": "Identifiant client",
                "Segment": "Segment"
            }
        )

        fig.update_traces(
            texttemplate="%{x:,.0f}",
            textposition="outside",
            textfont=dict(color=VERT_FONCE)
        )

        st.plotly_chart(
            styliser_graphique(fig, 430),
            use_container_width=True
        )

        st.subheader("Classement détaillé")

        colonnes_top = top_clients[
            [
                "Identifiant client",
                "monetary",
                "frequency",
                "recency",
                "Segment"
            ]
        ].rename(columns={
            "monetary": "Montant des achats",
            "frequency": "Fréquence",
            "recency": "Récence (jours)"
        })

        st.dataframe(
            colonnes_top,
            use_container_width=True,
            hide_index=True
        )

    # =====================================================
    # 12. PAGE : DÉTAILS DES CLIENTS
    # =====================================================
    elif page_choisie == "📋 Détails des clients":

        st.subheader("📋 Détails des clients")

        colonnes_affichage = [
            "client",
            "recency",
            "frequency",
            "monetary",
            "r_score",
            "f_score",
            "m_score",
            "rfm_score",
            "segment"
        ]

        colonnes_disponibles = [
            colonne for colonne in colonnes_affichage
            if colonne in donnees_filtrees.columns
        ]

        tableau = traduire_segments(
            donnees_filtrees[colonnes_disponibles]
        ).rename(columns={
            "client": "Identifiant client",
            "recency": "Récence (jours)",
            "frequency": "Fréquence",
            "monetary": "Montant des achats",
            "r_score": "Score R",
            "f_score": "Score F",
            "m_score": "Score M",
            "rfm_score": "Score RFM",
            "segment": "Segment"
        })

        st.caption(
            f"Affichage de {len(tableau):,} clients"
        )

        st.dataframe(
            tableau,
            use_container_width=True,
            height=500,
            hide_index=True
        )

        fichier_csv = tableau.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="⬇️ Télécharger les données clients (CSV)",
            data=fichier_csv,
            file_name="analyse_rfm_clients.csv",
            mime="text/csv"
        )

    # =====================================================
    # 13. PIED DE PAGE
    # =====================================================
    st.divider()

    st.markdown(
        f"""
        <p style="text-align:center; color:{VERT_MOUSSE};">
            Analyse e-commerce | Projet Big Data et analyse RFM
        </p>
        """,
        unsafe_allow_html=True
    )

except Exception as erreur:
    st.error(f"Erreur du tableau de bord : {erreur}")
