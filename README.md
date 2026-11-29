<div align="center">

# 🎬 Movie Recommender System

**Pick a movie you love and get five similar ones, posters included.**

A content-based recommendation engine built on the TMDB 5000 dataset and served as an interactive Streamlit web app.

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.67-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![pandas](https://img.shields.io/badge/pandas-3.1-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![TMDB](https://img.shields.io/badge/API-TMDB-01B4E4?logo=themoviedatabase&logoColor=white)](https://www.themoviedb.org/)

<!-- Replace with your deployed Streamlit Cloud URL -->
[**🚀 Live Demo**](https://share.streamlit.io/) · [Report a Bug](https://github.com/Divyanshu10045/movie-recommender-system-/issues) · [Request a Feature](https://github.com/Divyanshu10045/movie-recommender-system-/issues)

</div>

---

## 📖 Table of Contents

- [About the Project](#-about-the-project)
- [Features](#-features)
- [Demo](#-demo)
- [How It Works](#-how-it-works)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Rebuilding the Model](#-rebuilding-the-model)
- [Deployment](#-deployment)
- [Roadmap](#-roadmap)
- [Acknowledgements](#-acknowledgements)

---

## 🎯 About the Project

Picking something to watch can take longer than watching it. This project helps by recommending movies that are **similar in content** to one you already like. It compares what the movies are about (plot, genres, keywords, cast and director) instead of relying on other users' ratings.

The system:

- Covers **4,806 movies** from the TMDB 5000 dataset
- Represents every movie as a **5,000-dimensional bag-of-words vector**
- Ranks matches by **cosine similarity**
- Shows recommendations with **live poster artwork** from the TMDB API

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔍 **Searchable dropdown** | Type to search the full catalogue of 4,806 titles |
| 🎯 **Top-5 recommendations** | The five movies most similar to your choice, picked instantly |
| 🖼️ **Poster gallery** | Posters fetched live from TMDB and shown in a responsive 5-column grid |
| ⚡ **Fast and cached** | Data and posters are cached with `st.cache_data`, so repeat lookups are near-instant |
| 🛡️ **Resilient networking** | Poster requests retry with exponential backoff on `429` and `5xx` errors, with a placeholder image if one fails |
| 📦 **Compact model** | The similarity matrix is stored as compressed `float16` `.npz` (about 31 MB instead of about 185 MB) to keep deploys light |
| 🔐 **No hardcoded secrets** | The TMDB API key is read from `st.secrets` or an environment variable |

---

## 📸 Demo

<!-- Add a screenshot or GIF of the app here, e.g. assets/demo.gif -->
<div align="center">
  <img src="assets/demo.png" alt="Movie Recommender demo" width="850"/>
</div>

**Example:** selecting **Avatar** returns:

> Aliens vs Predator: Requiem · Aliens · Falcon Rising · Independence Day · Titan A.E.

and **The Dark Knight Rises** returns:

> The Dark Knight · Batman Returns · Batman · Batman Forever · Batman Begins

---

## 🧠 How It Works

The recommender uses **content-based filtering**. Each movie becomes a "tag soup" of its most descriptive attributes, the tags are vectorised, and movies with the closest vectors count as most similar.

```mermaid
flowchart LR
    A[tmdb_5000_movies.csv] --> C[Merge on title]
    B[tmdb_5000_credits.csv] --> C
    C --> D[Extract features<br/>overview · genres · keywords · top-3 cast · director]
    D --> E[Clean and combine<br/>remove spaces · lowercase → tags]
    E --> S[Porter stemming]
    S --> F[CountVectorizer<br/>5,000 features, English stop-words removed]
    F --> G[Cosine similarity<br/>4806 × 4806 matrix]
    G --> H[(movies.pkl<br/>similarity.npz)]
    H --> I[Streamlit app]
    J[TMDB API] -->|posters| I
```

### 1. Data collection
Two Kaggle CSVs, `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv`, are merged on `title`. Only the useful columns are kept: `movie_id`, `title`, `overview`, `genres`, `keywords`, `cast` and `crew`. Rows with missing values are dropped and the index is reset, so each movie's row number matches its row in the similarity matrix.

### 2. Feature engineering
The JSON-like columns are parsed with `ast.literal_eval`:

| Column | What is kept |
|---|---|
| `overview` | The plot summary, split into words |
| `genres` | All genre names |
| `keywords` | All keyword names |
| `cast` | The **top 3** billed actors |
| `crew` | The **director** only |

Spaces inside multi-word names are removed (`Sam Worthington` → `SamWorthington`) so each person or concept becomes a **single token**. Without this, "Sam Worthington" and "Sam Mendes" would share the token "Sam".

### 3. Building tags
All features are joined into one lowercase `tags` string per movie. For *Avatar*:

```text
in the 22nd century, a paraplegic marine is dispatched to the moon pandora on a
unique mission ... cultureclash future spacewar spacecolony society spacetravel
... action adventure fantasy sciencefiction samworthington zoesaldana
sigourneyweaver jamescameron
```

### 4. Stemming
NLTK's `PorterStemmer` reduces words to their root (`loving`, `loved`, `loves` → `love`), so different forms of a word count as the same feature.

### 5. Vectorisation
`CountVectorizer(max_features=5000, stop_words='english')` turns each stemmed tag string into a 5,000-dimensional vector of word counts.

### 6. Similarity
`cosine_similarity` compares every movie with every other movie, producing a **4806 × 4806** matrix:

$$\text{similarity}(A, B) = \frac{A \cdot B}{\lVert A \rVert \, \lVert B \rVert}$$

### 7. Recommendation
When you pick a movie, the app looks up its row in the matrix, sorts the scores in descending order, skips the first match (the movie itself) and returns the **next 5**. Posters for each one are then fetched from the TMDB API.

---

## 🛠️ Tech Stack

| Layer | Tools |
|---|---|
| **Language** | Python |
| **Data processing** | pandas, NumPy, `ast` |
| **NLP / ML** | scikit-learn (`CountVectorizer`, `cosine_similarity`), NLTK (`PorterStemmer`) |
| **Web app** | Streamlit |
| **External API** | TMDB API (poster images) |
| **HTTP** | requests + urllib3 `Retry` |
| **Prototyping** | Jupyter Notebook |

---

## 📁 Project Structure

```text
movie-recommender-system/
├── app.py                           # Streamlit web application
├── movie-recommender-system.ipynb   # Data exploration, feature engineering and model building
├── movies.pkl                       # Processed DataFrame (movie_id, title, tags)
├── similarity.npz                   # Pre-computed 4806×4806 cosine-similarity matrix (float16)
├── .streamlit/secrets.toml          # Your TMDB API key (local only, gitignored)
├── requirements.txt                 # Python dependencies
└── .gitignore
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or newer
- A free [TMDB API key](https://www.themoviedb.org/settings/api) (for posters)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Divyanshu10045/movie-recommender-system-.git
   cd movie-recommender-system-
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv

   # Windows
   .venv\Scripts\activate

   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install the dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your TMDB API key** by creating `.streamlit/secrets.toml`:
   ```toml
   TMDB_API_KEY = "your_api_key_here"
   ```
   You can set a `TMDB_API_KEY` environment variable instead. This file is gitignored, so never commit it. Without a key the app still works, but it shows placeholder posters.

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

6. Open **http://localhost:8501** in your browser 🎉

---

## 🔁 Rebuilding the Model

The repository ships with the pre-built `movies.pkl` and `similarity.npz`, so you don't need to retrain to run the app. To regenerate them:

1. Download the [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata) from Kaggle and place `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv` in the project root.
2. Install the notebook-only dependencies:
   ```bash
   pip install scikit-learn nltk jupyter
   ```
3. Run every cell in `movie-recommender-system.ipynb`. This writes `movies.pkl` and `similarity.npz`, ready for the app.

> 💡 **Why `.npz`?** A full `float64` similarity matrix for about 4.8k movies is roughly 185 MB, which is over GitHub's 100 MB file limit. Storing it as compressed `float16` brings it down to about 31 MB with no noticeable effect on the rankings.

---

## ☁️ Deployment

The app is ready for **[Streamlit Community Cloud](https://streamlit.io/cloud)**:

1. Push the repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and click **New app**.
3. Select this repository, the `main` branch and `app.py` as the entry point.
4. Under **Advanced settings → Secrets**, add:
   ```toml
   TMDB_API_KEY = "your_api_key_here"
   ```
5. Click **Deploy**.

---

## 🗺️ Roadmap

- [x] Move the TMDB API key into `st.secrets` / environment variables
- [x] Add the plot `overview` to the tags for richer similarity
- [ ] Try TF-IDF or sentence embeddings instead of raw counts
- [ ] Show extra movie details (rating, release year, genres, overview) under each poster
- [ ] Add a hybrid mode that combines content-based and collaborative filtering
- [ ] Let users choose how many recommendations to show

---

## 🙏 Acknowledgements

- [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata) on Kaggle
- [The Movie Database (TMDB)](https://www.themoviedb.org/) for the poster API

  <img src="https://www.themoviedb.org/assets/2/v4/logos/v2/blue_short-8e7b30f73a4020692ccca9c88bafe5dcb6f8a62a4c6bc55cd9ba82bb2cd95f6c.svg" alt="TMDB logo" width="120"/>

  *This product uses the TMDB API but is not endorsed or certified by TMDB.*
- [Streamlit](https://streamlit.io/) for making ML web apps easy to build

---

<div align="center">

**If you found this project useful, consider giving it a ⭐!**

Made with ❤️ by [Divyanshu](https://github.com/Divyanshu10045)

</div>
