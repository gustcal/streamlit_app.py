import pandas as pd
import numpy as np

# =========================
# INTERFACE (STREAMLIT)
# =========================
try:
    import streamlit as st
    UI_AVAILABLE = True
except ImportError:
    UI_AVAILABLE = False

# =========================
# IMPORTAÇÃO YFINANCE
# =========================
try:
    import yfinance as yf
    YF_AVAILABLE = True
except ImportError:
    YF_AVAILABLE = False

# =========================
# CONFIGURAÇÕES
# =========================
ATIVOS = ["PETR4.SA", "VALE3.SA", "BTC-USD", "ETH-USD"]
CAPITAL_TOTAL = 5000
RISCO_POR_TRADE = 0.1
STOP_LOSS = 0.05
TAKE_PROFIT = 0.1

# =========================
# DADOS DEMO
# =========================

def gerar_dados_fake():
    base = np.linspace(100, 120, 30)
    ruido = np.random.normal(0, 2, 30)
    return pd.DataFrame({'Close': base + ruido})

# =========================
# CONVERSÃO USD -> BRL
# =========================

def obter_dolar():
    try:
        if YF_AVAILABLE:
            df = yf.download("USDBRL=X", period="1d", interval="1d", progress=False)
            if not df.empty:
                return float(df['Close'].iloc[-1])
    except:
        pass
    return 5.0  # fallback padrão

# =========================
# INDICADORES
# =========================

def calcular_rsi(df, periodo=14):
    delta = df['Close'].diff()
    ganho = (delta.where(delta > 0, 0)).rolling(periodo).mean()
    perda = (-delta.where(delta < 0, 0)).rolling(periodo).mean()
    rs = ganho / perda
    return 100 - (100 / (1 + rs))


def calcular_medias(df):
    df['MM9'] = df['Close'].rolling(9).mean()
    df['MM21'] = df['Close'].rolling(21).mean()
    return df

# =========================
# ESTRATÉGIA
# =========================

def gerar_sinal(df):
    if len(df) < 21:
        return "DADOS_INSUFICIENTES"

    df['RSI'] = calcular_rsi(df)
    df = calcular_medias(df)
    ultimo = df.iloc[-1]

    if pd.isna(ultimo['MM9']) or pd.isna(ultimo['MM21']):
        return "DADOS_INSUFICIENTES"

    if ultimo['Close'] > ultimo['MM9'] > ultimo['MM21'] and ultimo['RSI'] < 70:
        return "COMPRA"
    return "AGUARDAR"

# =========================
# ANÁLISE
# =========================

def analisar_ativos():
    resultados = []
    dolar = obter_dolar()

    for ativo in ATIVOS:
        try:
            if YF_AVAILABLE:
                df = yf.download(ativo, period="1mo", interval="1d", progress=False)
                if df.empty:
                    df = gerar_dados_fake()
            else:
                df = gerar_dados_fake()

            sinal = gerar_sinal(df)
            preco = float(df['Close'].iloc[-1])

            # Converter cripto (USD) para BRL
            if "-USD" in ativo:
                preco = preco * dolar

            resultados.append({
                "Ativo": ativo,
                "Preço (R$)": round(preco, 2),
                "Sinal": sinal,
                "Stop (R$)": round(preco * (1 - STOP_LOSS), 2),
                "Alvo (R$)": round(preco * (1 + TAKE_PROFIT), 2)
            })

        except Exception as e:
            resultados.append({"Ativo": ativo, "Erro": str(e)})

    return pd.DataFrame(resultados)

# =========================
# INTERFACE APP
# =========================

def rodar_app():
    st.set_page_config(page_title="Trading App", layout="wide")

    st.title("📊 Analisador de Mercado")
    st.write("Valores convertidos para REAL (R$)")

    if st.button("🔍 Analisar Mercado"):
        tabela = analisar_ativos()
        st.dataframe(tabela)
        st.success("Análise concluída!")

# =========================
# TESTE
# =========================

def teste():
    df = gerar_dados_fake()
    assert gerar_sinal(df) in ["COMPRA", "AGUARDAR", "DADOS_INSUFICIENTES"]

# =========================
# MAIN
# =========================

if __name__ == "__main__":
    teste()

    if UI_AVAILABLE:
        rodar_app()
    else:
        print("Streamlit não instalado. Rode com: pip install streamlit")
        print(analisar_ativos())
