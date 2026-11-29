import streamlit as st
import pickle
import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import gzip

st.set_page_config(page_title="Movie Recommender", layout="wide")
PLACEHOLDER_POSTER = "https://via.placeholder.com/500x750?text=No+Poster"

session = requests.Session()
retries = Retry(
    total=3,
    backoff_factor=0.5,
    status_forcelist=[429, 500, 502, 503, 504],
)
session.mount("https://", HTTPAdapter(max_retries=retries))


@st.cache_data
def load_data():
    with open("movies.pkl", "rb") as f:
        movies_df = pd.DataFrame(pickle.load(f))
    similarity_matrix = np.load("similarity.npz")["sim"]
    return movies_df, similarity_matrix


@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=bfd613d24cd98cfd89097e2418265e17&language=en-US"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = session.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        data = response.json()
        poster_path = data.get("poster_path")
        if poster_path:
            return f"https://image.tmdb.org/t/p/w500/{poster_path}"
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch poster for movie_id {movie_id}: {e}")
    return PLACEHOLDER_POSTER


def recommend(movie, movies_df, similarity_matrix):
    movie_index = movies_df[movies_df["title"] == movie].index[0]
    distances = similarity_matrix[movie_index]
    movies_list = sorted(
        list(enumerate(distances)), reverse=True, key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_posters = []

    for idx, _ in movies_list:
        movie_id = movies_df.iloc[idx].movie_id
        recommended_movies.append(movies_df.iloc[idx].title)
        recommended_posters.append(fetch_poster(movie_id))

    return recommended_movies, recommended_posters


movies, similarity = load_data()

st.title("🎬 Movie Recommender System")

selected_movie_name = st.selectbox(
    "Search a movie",
    movies["title"].values,
)

if st.button("Recommend"):
    with st.spinner("Finding similar movies..."):
        names, posters = recommend(selected_movie_name, movies, similarity)

    cols = st.columns(5)
    for col, name, poster in zip(cols, names, posters):
        with col:
            st.image(poster, use_container_width=True)
            st.caption(name)