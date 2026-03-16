import streamlit as st
import requests
import pandas as pd
from scipy.stats import poisson

# Configurações da API (Obtenha sua chave em api-football.com)
API_KEY = "SUA_CHAVE_AQUI"
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {
    'x-rapidapi-key': API_KEY,
    'x-rapidapi-host': 'v3.football.api-sports.io'
}

def get_fixtures_today():
    """Busca os jogos de hoje"""
    url = f"{BASE_URL}/fixtures?date=2026-03-16" # Data atual (2026)
    response = requests.get(url, headers=HEADERS)
    return response.json()['response']

def get_team_strength(team_id, league_id):
    """Busca a média de gols (ataque/defesa) do time na liga"""
    url = f"{BASE_URL}/teams/statistics?league={league_id}&season=2025&team={team_id}"
    res = requests.get(url, headers=HEADERS).json()['response']
    # Média de gols marcados e sofridos
    goals_for = float(res['goals']['for']['average']['total'])
    goals_against = float(res['goals']['against']['average']['total'])
    return goals_for, goals_against

def prever_poisson(home_atk, away_def, away_atk, home_def):
    # Expectativa de gols baseada no cruzamento Ataque vs Defesa
    exp_home = (home_atk + away_def) / 2
    exp_away = (away_atk + home_def) / 2
    
    prob_h, prob_d, prob_a = 0, 0, 0
    for i in range(8):
        for j in range(8):
            p = poisson.pmf(i, exp_home) * poisson.pmf(j, exp_away)
            if i > j: prob_h += p
            elif i < j: prob_a += p
            else: prob_d += p
    return prob_h, prob_d, prob_a

# --- Interface Streamlit ---
st.title("⚽ Predictor Pro - Jogos de Hoje")

if API_KEY == "8ba5e4a9b12fc6e0ecb8894bff67d5c5":
    st.warning("Insira sua API Key no código para carregar os jogos.")
else:
    fixtures = get_fixtures_today()
    
    if not fixtures:
        st.write("Nenhum jogo importante encontrado para hoje.")
    else:
        for f in fixtures[:10]: # Limite de 10 jogos para demonstração
            home = f['teams']['home']
            away = f['teams']['away']
            league_id = f['league']['id']
            
            with st.expander(f"{home['name']} vs {away['name']}"):
                if st.button(f"Analisar Probabilidades", key=f['fixture']['id']):
                    # Busca estatísticas em tempo real
                    h_atk, h_def = get_team_strength(home['id'], league_id)
                    a_atk, a_def = get_team_strength(away['id'], league_id)
                    
                    p_h, p_d, p_a = prever_poisson(h_atk, a_def, a_atk, h_def)
                    
                    st.write(f"*Vitória {home['name']}:* {p_h*100:.1f}%")
                    st.write(f"*Empate:* {p_d*100:.1f}%")
                    st.write(f"*Vitória {away['name']}:* {p_a*100:.1f}%")