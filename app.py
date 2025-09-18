# app.py
# 🎓 CORD-19 Data Explorer
# By: [Your Name]
# --------------------------------------------------
# This Streamlit app explores COVID-19 research metadata
# using pandas, matplotlib, seaborn, and wordcloud.
# --------------------------------------------------

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud, STOPWORDS
from collections import Counter

# APP CONFIG 
st.set_page_config(page_title="CORD-19 Explorer", page_icon="🦠", layout="wide")

st.title("🦠 CORD-19 Data Explorer")
st.markdown("A simple interactive dashboard to explore COVID-19 research metadata.")

# LOAD DATA 
@st.cache_data
def load_data():
    df = pd.read_csv("metadata.csv")
    df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
    df['year'] = df['publish_time'].dt.year
    # word count for abstracts
    df['abstract_word_count'] = df['abstract'].fillna("").apply(lambda x: len(x.split()))
    return df

df = load_data()

# SIDEBAR CONTROLS 
st.sidebar.header("⚙️ Filters")

# Year filter
min_year, max_year = int(df['year'].min()), int(df['year'].max())
year_range = st.sidebar.slider("Select year range", min_year, max_year, (2020, 2021))
filtered = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]

# Journal filter
top_journals = df['journal'].value_counts().head(20).index.tolist()
journal_choice = st.sidebar.multiselect("Filter by Journal", options=top_journals)

if journal_choice:
    filtered = filtered[filtered['journal'].isin(journal_choice)]

# METRICS
col1, col2, col3 = st.columns(3)
col1.metric("📄 Total Papers", f"{len(filtered):,}")
col2.metric("🧾 Unique Journals", filtered['journal'].nunique())
col3.metric("✍️ Unique Authors", filtered['authors'].nunique())

# VISUALIZATIONS 
st.subheader("📈 Publications Over Time")
year_counts = filtered['year'].value_counts().sort_index()
fig1, ax1 = plt.subplots()
sns.barplot(x=year_counts.index, y=year_counts.values, palette="viridis", ax=ax1)
ax1.set_ylabel("Number of Publications")
ax1.set_xlabel("Year")
st.pyplot(fig1)

st.subheader("🏆 Top Journals")
journal_counts = filtered['journal'].value_counts().head(10)
st.bar_chart(journal_counts)

st.subheader("📚 Word Cloud of Titles")
title_text = " ".join(filtered['title'].dropna().tolist())
stopwords = set(STOPWORDS)
wc = WordCloud(width=800, height=400, stopwords=stopwords, background_color="white", colormap="inferno").generate(title_text)

fig2, ax2 = plt.subplots()
ax2.imshow(wc, interpolation="bilinear")
ax2.axis("off")
st.pyplot(fig2)

st.subheader("📊 Distribution by Source")
source_counts = filtered['source_x'].value_counts().head(10)
fig3, ax3 = plt.subplots()
sns.barplot(y=source_counts.index, x=source_counts.values, palette="magma", ax=ax3)
ax3.set_xlabel("Number of Papers")
ax3.set_ylabel("Source")
st.pyplot(fig3)

# DATA SAMPLE 
st.subheader("🔎 Sample of Data")
st.dataframe(filtered[['title', 'authors', 'journal', 'year', 'abstract_word_count']].head(20))

# FOOTER
st.markdown("---")
st.caption("Built with ❤️ using Streamlit, pandas, matplotlib, seaborn, and wordcloud.")
