import streamlit as st                                                                                       # type: ignore
import pandas as pd                                                                                          # type: ignore
import yfinance as yf                                                                                        # type: ignore
import plotly.graph_objects as go                                                                            # type: ignore
from datetime import datetime
import os
import numpy as np                                                                                           # type: ignore
from sklearn.preprocessing import MinMaxScaler                                                               # type: ignore
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score                                # type: ignore
from tensorflow.keras.models import Sequential                                                               # type: ignore
from tensorflow.keras.layers import LSTM, Dense, Dropout                                                     # type: ignore
from tensorflow.keras.callbacks import EarlyStopping                                                         # type: ignore

st.set_page_config(page_title="Global Stock Dashboard", layout="wide")
st.title("📈 Global Stock Market Dashboard")

USER_FILE = "users.csv"


def load_users():
    if os.path.exists(USER_FILE):
        df = pd.read_csv(USER_FILE)
        df["username"] = df["username"].astype(str).str.strip().str.lower()
        df["password"] = df["password"].astype(str).str.strip()
        return df
    return pd.DataFrame(columns=["username", "password"])


def save_user(username, password):
    df = load_users()
    df = pd.concat([df, pd.DataFrame([[username, password]], columns=["username", "password"])])
    df.to_csv(USER_FILE, index=False)


def login_user(username, password):
    df = load_users()
    user = df[(df["username"] == username) & (df["password"] == password)]
    return not user.empty


def create_sequences(data, seq_length=10):
    X, y = [], []
    for i in range(len(data) - seq_length):
        X.append(data[i : i + seq_length])
        y.append(data[i + seq_length])
    return np.array(X), np.array(y)


def build_lstm_model(seq_length):
    model = Sequential([
        LSTM(64, return_sequences=True, input_shape=(seq_length, 1)),
        Dropout(0.2),
        LSTM(32, return_sequences=False),
        Dropout(0.2),
        Dense(1)
    ])
    model.compile(optimizer="adam", loss="mean_squared_error")
    return model


def run_lstm(close_prices, seq_length=10):
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled = scaler.fit_transform(close_prices.reshape(-1, 1)).flatten()

    X, y = create_sequences(scaled, seq_length)
    X = X.reshape((X.shape[0], X.shape[1], 1))

    split = int(len(X) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    model = build_lstm_model(seq_length)
    early_stop = EarlyStopping(monitor="loss", patience=5, restore_best_weights=True)

    model.fit(X_train, y_train, epochs=50, batch_size=8, verbose=0, callbacks=[early_stop])

    y_pred_scaled = model.predict(X_test, verbose=0).flatten()
    y_test_actual = scaler.inverse_transform(y_test.reshape(-1, 1)).flatten()
    y_pred_actual = scaler.inverse_transform(y_pred_scaled.reshape(-1, 1)).flatten()

    mae  = mean_absolute_error(y_test_actual, y_pred_actual)
    rmse = np.sqrt(mean_squared_error(y_test_actual, y_pred_actual))
    r2   = r2_score(y_test_actual, y_pred_actual)

    last_sequence = scaled[-seq_length:].reshape(1, seq_length, 1)
    next_scaled   = model.predict(last_sequence, verbose=0)[0][0]
    next_price    = scaler.inverse_transform([[next_scaled]])[0][0]

    metrics = {"mae": mae, "rmse": rmse, "r2": r2}
    return y_test_actual, y_pred_actual, next_price, metrics


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""


if not st.session_state.logged_in:

    menu = st.sidebar.selectbox("Menu", ["Login", "Register"])

    if menu == "Login":
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if login_user(username.strip().lower(), password.strip()):
                st.session_state.logged_in = True
                st.session_state.username  = username
                st.success("Login successful")
                st.rerun()
            else:
                st.error("Invalid credentials")

    else:
        st.subheader("Create Account")
        new_user = st.text_input("Username")
        new_pass = st.text_input("Password", type="password")

        if st.button("Register"):
            df = load_users()
            if new_user.strip().lower() in df["username"].values:
                st.warning("User already exists")
            else:
                save_user(new_user.strip().lower(), new_pass.strip())
                st.success("Account created")


else:

    st.sidebar.title("📊 Controls")
    st.sidebar.write(f"👤 {st.session_state.username}")

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    auto_refresh = st.sidebar.checkbox("Auto Refresh (30 sec)")

    exchange = st.sidebar.selectbox("Exchange", ["US Market", "India NSE", "India BSE"])

    st.sidebar.subheader("📊 Market Index")

    if exchange == "US Market":
        try:
            nasdaq = yf.Ticker("^IXIC").history(period="1d")
            if not nasdaq.empty:
                st.sidebar.metric("NASDAQ", round(float(nasdaq["Close"].iloc[-1]), 2))
        except Exception:
            st.sidebar.warning("NASDAQ data unavailable")

        try:
            nyse = yf.Ticker("^NYA").history(period="1d")
            if not nyse.empty:
                st.sidebar.metric("NYSE", round(float(nyse["Close"].iloc[-1]), 2))
        except Exception:
            st.sidebar.warning("NYSE data unavailable")

    else:
        try:
            nifty = yf.Ticker("^NSEI").history(period="1d")
            if not nifty.empty:
                st.sidebar.metric("NIFTY 50", round(float(nifty["Close"].iloc[-1]), 2))
        except Exception:
            st.sidebar.warning("NIFTY data unavailable")

        try:
            sensex = yf.Ticker("^BSESN").history(period="1d")
            if not sensex.empty:
                st.sidebar.metric("SENSEX", round(float(sensex["Close"].iloc[-1]), 2))
        except Exception:
            st.sidebar.warning("SENSEX data unavailable")

    if exchange == "US Market":
        stocks = {
            "Apple": "AAPL", "Microsoft": "MSFT", "Tesla": "TSLA",
            "Amazon": "AMZN", "Google": "GOOGL"
        }
    elif exchange == "India NSE":
        stocks = {
            "Reliance": "RELIANCE.NS", "TCS": "TCS.NS", "Infosys": "INFY.NS",
            "HDFC Bank": "HDFCBANK.NS", "ITC": "ITC.NS"
        }
    else:
        stocks = {
            "Reliance": "RELIANCE.BO", "TCS": "TCS.BO", "Infosys": "INFY.BO"
        }

    company  = st.sidebar.selectbox("Stock", list(stocks.keys()))
    stock    = stocks[company]
    interval = st.sidebar.selectbox("Interval", ["5m", "15m", "30m"])
    period   = st.sidebar.selectbox("Period", ["1d", "5d", "1mo"])

    seq_length = st.sidebar.slider(
        "LSTM Sequence Length",
        min_value=5, max_value=30, value=10,
        help="How many past candles the LSTM looks at to predict the next price."
    )

    data = yf.download(stock, period=period, interval=interval, auto_adjust=True)

    if data is None or data.empty:
        st.warning("⚠ No live data available. Market might be closed.")
        st.stop()

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data.reset_index()

    data["MA5"]  = data["Close"].rolling(5).mean()
    data["MA10"] = data["Close"].rolling(10).mean()

    delta = data["Close"].diff()
    gain  = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss  = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs    = gain / loss
    data["RSI"] = 100 - (100 / (1 + rs))

    ema12 = data["Close"].ewm(span=12, adjust=False).mean()
    ema26 = data["Close"].ewm(span=26, adjust=False).mean()
    data["MACD"]      = ema12 - ema26
    data["Signal"]    = data["MACD"].ewm(span=9, adjust=False).mean()
    data["Histogram"] = data["MACD"] - data["Signal"]

    data = data.dropna()

    if data.empty:
        st.warning("⚠ Not enough data to compute indicators. Please select a longer period (e.g. '5d' or '1mo').")
        st.stop()

    min_rows = seq_length + 20
    if len(data) < min_rows:
        st.warning(
            f"⚠ LSTM needs at least {min_rows} data rows. "
            f"Currently only {len(data)} rows available. "
            "Please select a longer period or smaller interval."
        )
        st.stop()

    latest = data.iloc[-1]

    tab1, tab2, tab3, tab4 = st.tabs(["Dashboard", "Charts", "LSTM Prediction", "Data"])

    with tab1:
        st.subheader("Market Overview")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Open",  round(float(latest["Open"]),  2))
        col2.metric("High",  round(float(latest["High"]),  2))
        col3.metric("Low",   round(float(latest["Low"]),   2))
        col4.metric("Close", round(float(latest["Close"]), 2))

        if float(latest["MA5"]) > float(latest["MA10"]):
            st.success("📈 BUY SIGNAL (MA5 > MA10)")
        else:
            st.error("📉 SELL SIGNAL (MA5 < MA10)")

    with tab2:
        chart_type = st.selectbox(
            "Chart Type",
            ["Price Line", "Candlestick", "Volume", "Volume + Price", "RSI", "MACD", "Moving Average"]
        )

        fig = go.Figure()

        if chart_type == "Price Line":
            fig.add_trace(go.Scatter(x=data.index, y=data["Close"], mode="lines", name="Close"))

        elif chart_type == "Candlestick":
            fig = go.Figure(data=[go.Candlestick(
                x=data.index,
                open=data["Open"], high=data["High"],
                low=data["Low"],   close=data["Close"]
            )])

        elif chart_type == "Volume":
            fig.add_trace(go.Bar(x=data.index, y=data["Volume"], name="Volume"))

        elif chart_type == "Volume + Price":
            fig.add_trace(go.Bar(x=data.index, y=data["Volume"], name="Volume"))
            fig.add_trace(go.Scatter(x=data.index, y=data["Close"], mode="lines", name="Close"))

        elif chart_type == "RSI":
            fig.add_trace(go.Scatter(x=data.index, y=data["RSI"], mode="lines", name="RSI"))
            fig.add_hline(y=70, line_dash="dash")
            fig.add_hline(y=30, line_dash="dash")

        elif chart_type == "MACD":
            fig.add_trace(go.Scatter(x=data.index, y=data["MACD"],      name="MACD"))
            fig.add_trace(go.Scatter(x=data.index, y=data["Signal"],    name="Signal"))
            fig.add_trace(go.Bar(x=data.index,     y=data["Histogram"], name="Histogram"))

        else:
            fig.add_trace(go.Scatter(x=data.index, y=data["Close"], name="Close"))
            fig.add_trace(go.Scatter(x=data.index, y=data["MA5"],   name="MA5"))
            fig.add_trace(go.Scatter(x=data.index, y=data["MA10"],  name="MA10"))

        fig.update_layout(template="plotly_dark", title=company, title_x=0.5)
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.subheader("🤖 LSTM AI Price Prediction")
        st.info(
            f"Training LSTM on {len(data)} candles with sequence length {seq_length}. "
            "This may take 10–30 seconds..."
        )

        with st.spinner("Training LSTM model... please wait ⏳"):
            close_prices = data["Close"].values.astype(float)

            try:
                y_test_actual, y_pred_actual, next_price, metrics = run_lstm(
                    close_prices, seq_length=seq_length
                )

                st.subheader("📊 Model Accuracy")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("✅ R² Accuracy",    f"{round(metrics['r2'] * 100, 2)}%")
                c2.metric("📉 MAE",            f"₹{round(metrics['mae'], 2)}")
                c3.metric("📉 RMSE",           f"₹{round(metrics['rmse'], 2)}")
                c4.metric("🔮 Next Predicted", f"₹{round(float(next_price), 2)}")

                fig2 = go.Figure()

                fig2.add_trace(go.Scatter(
                    y=y_test_actual,
                    mode="lines",
                    name="Actual Price",
                    line=dict(color="cyan")
                ))

                fig2.add_trace(go.Scatter(
                    y=y_pred_actual,
                    mode="lines",
                    name="LSTM Predicted",
                    line=dict(color="orange", dash="dash")
                ))

                fig2.update_layout(
                    template="plotly_dark",
                    title="Actual vs LSTM Predicted Price (Test Set)",
                    title_x=0.5,
                    xaxis_title="Time Steps",
                    yaxis_title="Price"
                )

                st.plotly_chart(fig2, use_container_width=True)

                if float(next_price) > float(latest["Close"]):
                    st.success(
                        f"📈 Market Expected to RISE — "
                        f"Predicted: ₹{round(float(next_price), 2)} vs "
                        f"Current: ₹{round(float(latest['Close']), 2)}"
                    )
                else:
                    st.error(
                        f"📉 Market Expected to FALL — "
                        f"Predicted: ₹{round(float(next_price), 2)} vs "
                        f"Current: ₹{round(float(latest['Close']), 2)}"
                    )

                with st.expander("ℹ️ How does LSTM work here?"):
                    st.markdown(f"""
**LSTM (Long Short-Term Memory)** is a type of Recurrent Neural Network (RNN) designed for sequential data like stock prices.

**Pipeline used in this app:**
1. **Scale** — Prices normalized to [0, 1] using MinMaxScaler
2. **Sequences** — Every `{seq_length}` consecutive prices → predict the next price
3. **Train/Test Split** — 80% training, 20% testing (time-ordered, no shuffle)
4. **Model** — 2 LSTM layers (64 & 32 units) + Dropout(0.2) + Dense(1) output
5. **Training** — Adam optimizer, MSE loss, EarlyStopping (patience=5)
6. **Prediction** — Last `{seq_length}` prices fed into model → next price predicted
7. **Inverse Scale** — Output converted back to real price values

**Why LSTM is better than Linear Regression for stocks:**
- Remembers past price patterns (has memory)
- Handles non-linear movements
- Learns from sequences, not just single values
                    """)

            except Exception as e:
                st.error(f"❌ LSTM training failed: {e}")
                st.warning("Try selecting a longer period (5d or 1mo) with a smaller interval.")

    with tab4:
        st.dataframe(data.tail(30))
        st.download_button("Download Data", data.to_csv(), "stock_data.csv")

    st.caption(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")