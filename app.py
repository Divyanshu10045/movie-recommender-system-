import os
import pickle

import numpy as np
import pandas as pd
import requests
import streamlit as st
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

st.set_page_config(page_title="Movie Recommender", layout="wide")

PLACEHOLDER_POSTER = "https://placehold.co/500x750?text=No+Poster"
TMDB_MOVIE_URL = "https://api.themoviedb.org/3/movie/{movie_id}"
TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500{poster_path}"


# Temporary fallback so the deployed app works without secrets configured.
# TODO: rotate this key and remove it once TMDB_API_KEY is set in Streamlit secrets.
FALLBACK_TMDB_API_KEY = "bfd613d24cd98cfd89097e2418265e17"


def get_api_key():
    """Read the TMDB API key from Streamlit secrets, then env var, then fallback."""
    try:
        return st.secrets["TMDB_API_KEY"]
    except (KeyError, FileNotFoundError):
        return os.environ.get("TMDB_API_KEY") or FALLBACK_TMDB_API_KEY


API_KEY = get_api_key()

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
    # Row labels must match row positions in the similarity matrix
    movies_df = movies_df.reset_index(drop=True)
    similarity_matrix = np.load("similarity.npz")["sim"]
    return movies_df, similarity_matrix


@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    if not API_KEY:
        return PLACEHOLDER_POSTER
    try:
        response = session.get(
            TMDB_MOVIE_URL.format(movie_id=movie_id),
            params={"api_key": API_KEY, "language": "en-US"},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=5,
        )
        response.raise_for_status()
        poster_path = response.json().get("poster_path")
        if poster_path:
            return TMDB_IMAGE_URL.format(poster_path=poster_path)
    except requests.exceptions.RequestException as e:
        # Log only the error type: the full message includes the URL and API key
        print(f"Failed to fetch poster for movie_id {movie_id}: {type(e).__name__}")
    return PLACEHOLDER_POSTER


def recommend(movie, movies_df, similarity_matrix, n=5):
    movie_index = int(np.flatnonzero(movies_df["title"].to_numpy() == movie)[0])
    scores = similarity_matrix[movie_index].astype(np.float32)
    # Highest scores first, skipping the selected movie itself
    ranked = [i for i in np.argsort(scores)[::-1] if i != movie_index][:n]

    recommended_movies = []
    recommended_posters = []
    for idx in ranked:
        row = movies_df.iloc[idx]
        recommended_movies.append(row.title)
        recommended_posters.append(fetch_poster(row.movie_id))

    return recommended_movies, recommended_posters


movies, similarity = load_data()

st.title("🎬 Movie Recommender System")

if not API_KEY:
    st.warning(
        "No TMDB API key found, so posters can't be loaded. Add `TMDB_API_KEY` "
        "to `.streamlit/secrets.toml` or set it as an environment variable."
    )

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
            st.image(poster, width="stretch", alt=f"Poster for {name}")
            st.caption(name)
