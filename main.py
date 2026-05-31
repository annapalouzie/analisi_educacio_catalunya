import streamlit as st
import pandas as pd
import plotly.express as px

# Configurar la pàgina web
st.set_page_config(page_title="Anàlisi de l'Educació Secundària a Catalunya", layout="wide")

st.title("Evolució i Rendiment en l'Educació Secundària (ESO)")
st.write("Aquest projecte analitza l'evolució del rendiment escolar durant els darrers cursos. "
         "En concret, s'analitza la correlació entre la nacionalitat i els resultats acadèmics, "
         "s'identifiquen les principals tendències de l'alumnat"
         " i s'avaluen les diferències segons el gènere,"
         " incloent com afecta aquesta variable dins dels grups de cada continent d'origen.")

# Carregar les dades
@st.cache_data
def load_data():
    # Assegura't que les columnes coincideixen en majúscules/minúscules (ex: %_pendents_global o %_PENDENTS_GLOBAL)
    df_clean = pd.read_csv("dataset_ensenyament.csv")
    return df_clean


df = load_data()

# ==========================================
# FILTRES
# ==========================================
st.sidebar.header("Filtres")

# 1. Selector de Comarca
comarques_disponibles = sorted(df["Comarca"].unique())
comarca_seleccionada = st.sidebar.selectbox("Comarca:", options=comarques_disponibles, index=0)

# 2. Selector de Curs Acadèmic
cursos_disponibles = sorted(df["Curs"].unique())
curs_seleccionat = st.sidebar.selectbox("Curs Acadèmic:", options=cursos_disponibles, index=len(cursos_disponibles) - 1)

# 3. Selector de Sexe
sexe_opcions = ["Tots"] + sorted(df["Sexe"].unique())
sexe_seleccionat = st.sidebar.selectbox("Gènere:", options=sexe_opcions, index=0)

# ==========================================
# PREPARACIÓ DELS DATASETS FILTRATS
# ==========================================
# Dataset 1: filtrat per Comarca
df_comarca_historic = df[df["Comarca"] == comarca_seleccionada]

# Dataset 2: Filtrat per Comarca i Curs
df_comarca_curs = df_comarca_historic[df_comarca_historic["Curs"] == curs_seleccionat]

# Dataset 3: Filtrat per Comarca, Curs i Sexe si no és "Tots"
if sexe_seleccionat != "Tots":
    df_total_filtrat = df_comarca_curs[df_comarca_curs["Sexe"] == sexe_seleccionat]
else:
    df_total_filtrat = df_comarca_curs

# ==========================================
# GRÀFICS
# ==========================================
st.markdown("---")
st.subheader("Anàlisi en el Rendiment")
st.write("El següent gràfic permet analitzar l'evolució del rendiment al llarg dels cursos donada una comarca. "
         "En concret, permet analitzar si hi va haver un impacte en el rendiment degut a la pandèmia.")
# Agrupem l'històric comarcal per Curs i Sexe
df_evolucio = df_comarca_historic.groupby(["Curs", "Sexe"])["%_pendents_global"].mean().reset_index()

fig_linia = px.line(
    df_evolucio,
    x="Curs",
    y="%_pendents_global",
    color="Sexe",
    markers=True,
    title=f"Evolució del % d'alumnes amb assignatures pendents a: {comarca_seleccionada}",
    labels={"%_pendents_global": "Mitjana % d'Alumnes amb Pendents", "Curs": "Curs Acadèmic"},
    color_discrete_sequence=["#FF69B4", "#1E90FF"]
)
st.plotly_chart(fig_linia, use_container_width=True)
st.write("Observant els gràfics de cada comarca es pot observar que la pandèmia no va tenir un efecte"
         " en el rendiment acadèmic. Tot i així, s'observa clarament un augment significatiu en el"
         " % d'alumnes amb assignatures pendents que passen de curs entre els cursos 2021/2022 i 2022/2023."
         " Aquest augment reflecteix els canvis imposats per la Llei Celaá pel curs 2021/2022 on es va permetre"
         " que els alumnes passessin de curs sense límit de suspensos.")

st.markdown("---")
st.subheader("Bretxa de Gènere per Municipi")
st.write("El següent gràfic permet analitzar la diferència de rendiment entre gèneres per municipi.")

# Agrupem per municipi i sexe del dataset d'aquell curs
df_genere_mun = df_comarca_curs.groupby(["Municipi", "Sexe"]).agg({
    "%_pendents_global": "mean",
    "Alumnes matriculats": "sum"
}).reset_index()

df_pivot = df_genere_mun.pivot(
    index="Municipi",
    columns="Sexe",
    values="%_pendents_global").reset_index().dropna()

fig_dumbbell = px.scatter(
    df_genere_mun,
    x="%_pendents_global",
    y="Municipi",
    color="Sexe",
    title=f"Distància de rendiment per Gènere ({curs_seleccionat})",
    color_discrete_sequence=["#FF69B4", "#1E90FF"],
    hover_data={"Sexe": True, "Alumnes matriculats": True, "%_pendents_global": ":.2f"}
)

for i, row in df_pivot.iterrows():
    fig_dumbbell.add_shape(
        type="line",
        x0=row.get("DONA", row.iloc[1]), y0=row["Municipi"],
        x1=row.get("HOME", row.iloc[2]), y1=row["Municipi"],
        line=dict(color="gray", width=1.5, dash="dot")
    )
fig_dumbbell.update_layout(template="plotly_white", yaxis={'categoryorder': 'total ascending'})
st.plotly_chart(fig_dumbbell, use_container_width=True)
st.write("Es pot observar que entre els cursos 2021/2022 i 2022/2023 hi ha un augment considerable "
         "del % d'alumnes amb assignatures pendents. Aquest és un fet detectat a l'anterior gràfic. "
         "Es pot observar en més detall que, en els cursos anteriors a 2021/2022 inclòs, "
         "el % de nois que passaven de curs amb assignatures pendents era més alt que el de les noies."
         " Aquesta tendència, però, es veu invertida en el curs 2022/2023 i continua fins el curs 2024/2025.")

st.markdown("---")
st.subheader("Distribució de l'Alumnat segons Continent d'Origen")
st.write("Aquest gràfic permet estudiar com es distribueixen els alumnes segons el continent d'origen.")
# Sumem la quantitat d'alumnes matriculats segons el segment actiu
df_origen = df_total_filtrat.groupby("Continent")["Alumnes matriculats"].sum().reset_index()

fig_origen = px.bar(
    df_origen,
    x="Continent",
    y="Alumnes matriculats",
    text_auto=True,
    title=f"Matrícula per Continent ({sexe_seleccionat} - {comarca_seleccionada} - {curs_seleccionat})",
    color="Continent",
    color_discrete_sequence=px.colors.qualitative.Safe
)
st.plotly_chart(fig_origen, use_container_width=True)
st.write("Es pot identificar que Amèrica i Àfrica són els continents d'origen "
         "més comuns en els alumnes de fora. Al barcelonès, es pot observar un augment  "
         "d'alumnes d'origen americà i, en canvi, una disminució d'alumnes nacionals al llarg dels darrers cursos.")

st.markdown("---")
st.subheader("Continent d'Origen vs Rendiment Acadèmic")
st.write("Aquest gràfic permet analitzar les línies de tendència del % d'alumnes amb assignatures pendents que han passat de curs respecte el % de pes del continent d'origen d'aquests.")

fig_correlacio = px.scatter(
    df_total_filtrat,
    x="%_nacionalitat",
    y="%_pendents_global",
    color="Continent",
    hover_name="Municipi",
    size="Alumnes matriculats" if "Alumnes matriculats" in df_total_filtrat.columns else None,
    trendline="ols",  # Dibuixa línies de tendència lineal
    title=f"Tendència del % d'alumnes amb assignatures pendents segons el continent d'origen ({comarca_seleccionada} - {curs_seleccionat})",
    labels={"%_nacionalitat": "% de pes del continent d'origen", "%_pendents_global": "% d'alumnes amb assignatures pendents"},
    color_discrete_sequence=px.colors.qualitative.Safe
)
fig_correlacio.update_traces(marker=dict(opacity=0.7, line=dict(width=1, color='White')))
fig_correlacio.update_layout(template="plotly_white")

st.plotly_chart(fig_correlacio, use_container_width=True)
st.write("Es pot observar que els percentatges tendeixen a igualar-se en tots els grups. "
         "Aquest fet permet veure que la nacionalitat no és un factor significatiu en el % "
         "d'alumnes que passen de curs amb assignatures pendents. Aquest gràfic permet"
         " veure que les tendències depenen de les característiques en l'educació de cada comarca.")
