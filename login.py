import streamlit as st                                              # type: ignore
import pandas as pd                                                 # type: ignore
import yfinance as yf                                               # type: ignore
import plotly.graph_objects as go                                   # type: ignore
from datetime import datetime
import os

st.set_page_config(page_title="Global Stock Dashboard", layout="wide")

st.title("📈 Global Stock Market Dashboard")

USER_FILE = "users.csv"

def load_users():
    if os.path.exists(USER_FILE):
        df = pd.read_csv(USER_FILE)
        df["username"] = df["username"].astype(str).str.strip().str.lower()
        df["password"] = df["password"].astype(str).str.strip()
        return df
    return pd.DataFrame(columns=["username","password"])

def save_user(username, password):
    username = username.strip().lower()
    password = password.strip()
    df = load_users()
    df = pd.concat([df, pd.DataFrame([[username,password]],columns=["username","password"])])
    df.to_csv(USER_FILE,index=False)

def login_user(username,password):
    username=username.strip().lower()
    password=password.strip()
    df=load_users()
    user=df[(df["username"]==username) & (df["password"]==password)]
    return not user.empty

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if not st.session_state.logged_in:

    menu = st.sidebar.selectbox("Menu",["Login","Register"])

    if menu=="Login":

        st.subheader("Login")

        username = st.text_input("Username")
        password = st.text_input("Password",type="password")

        if st.button("Login"):

            if login_user(username,password):

                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("Login successful")
                st.rerun()

            else:
                st.error("Invalid credentials")

    else:

        st.subheader("Create Account")

        new_user = st.text_input("Username")
        new_pass = st.text_input("Password",type="password")

        if st.button("Register"):

            df = load_users()

            if new_user.strip().lower() in df["username"].values:
                st.warning("User already exists")

            else:
                save_user(new_user,new_pass)
                st.success("Account created")

else:

    st.sidebar.title("📊 Controls")
    st.sidebar.write(f"👤 {st.session_state.username}")

    if st.sidebar.button("Logout"):
        st.session_state.logged_in=False
        st.rerun()

    exchange = st.sidebar.selectbox(
        "Select Exchange",
        ["US Market (NASDAQ/NYSE)", "India NSE", "India BSE"]
    )

    if exchange=="US Market (NASDAQ/NYSE)":

        stocks={
            "Microsoft":"MSFT",
            "Apple":"AAPL",
            "Tesla":"TSLA",
            "Amazon":"AMZN",
            "Google":"GOOGL"
        }

    elif exchange=="India NSE":

        stocks={
            "Reliance":"RELIANCE.NS",
            "TCS":"TCS.NS",
            "Infosys":"INFY.NS",
            "HDFC Bank":"HDFCBANK.NS",
            "ITC":"ITC.NS"
        }

    else:

        stocks={
            "Reliance":"RELIANCE.BO",
            "TCS":"TCS.BO",
            "Infosys":"INFY.BO"
        }

    company = st.sidebar.selectbox("Select Stock",list(stocks.keys()))
    stock = stocks[company]

    interval = st.sidebar.selectbox("Interval",["5m","15m","30m"])
    period = st.sidebar.selectbox("Period",["5d","1mo","3mo"])

    data = yf.download(stock,period=period,interval=interval)

    if data.empty:
        st.error("Stock data not available")
        st.stop()

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data["MA5"]=data["Close"].rolling(5).mean()
    data["MA10"]=data["Close"].rolling(10).mean()

    data = data.fillna(method="bfill")

    latest=data.iloc[-1]

    tab1,tab2,tab3 = st.tabs(["Dashboard","Chart","Data"])

    with tab1:

        st.subheader("Market Overview")

        col1,col2,col3,col4 = st.columns(4)

        col1.metric("Open",round(float(latest["Open"]),2))
        col2.metric("High",round(float(latest["High"]),2))
        col3.metric("Low",round(float(latest["Low"]),2))
        col4.metric("Close",round(float(latest["Close"]),2))

        if float(latest["MA5"]) > float(latest["MA10"]):
            st.success("📈 BUY SIGNAL")
        else:
            st.error("📉 SELL SIGNAL")

    with tab2:

        chart_type = st.selectbox(
            "Select Chart Type",
            ["Line Graph", "Bar Chart", "Candlestick Chart", "Moving Average Graph"]
        )

        if chart_type == "Line Graph":

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=data.index,
                y=data["Close"],
                mode="lines+markers",
                name="Close Price"
            ))

            fig.update_layout(
                template="plotly_dark",
                title=f"{company} Closing Price Trend",
                xaxis_title="Time",
                yaxis_title="Price",
                title_x=0.5
            )

            st.plotly_chart(fig, use_container_width=True)

        elif chart_type == "Bar Chart":

            bar_data = {
                "Price Type": ["Open", "High", "Low", "Close"],
                "Value": [
                    float(latest["Open"]),
                    float(latest["High"]),
                    float(latest["Low"]),
                    float(latest["Close"])
                ]
            }

            df_bar = pd.DataFrame(bar_data)

            fig = go.Figure()

            fig.add_trace(go.Bar(
                x=df_bar["Price Type"],
                y=df_bar["Value"],
                text=df_bar["Value"],
                textposition="auto"
            ))

            fig.update_layout(
                template="plotly_dark",
                title=f"{company} Price Comparison",
                title_x=0.5
            )

            st.plotly_chart(fig, use_container_width=True)

        elif chart_type == "Candlestick Chart":

            fig = go.Figure(data=[go.Candlestick(
                x=data.index,
                open=data["Open"],
                high=data["High"],
                low=data["Low"],
                close=data["Close"]
            )])

            fig.update_layout(
                template="plotly_dark",
                title=f"{company} Candlestick Chart",
                title_x=0.5
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=data.index,
                y=data["Close"],
                mode="lines",
                name="Close"
            ))

            fig.add_trace(go.Scatter(
                x=data.index,
                y=data["MA5"],
                mode="lines",
                name="MA5"
            ))

            fig.add_trace(go.Scatter(
                x=data.index,
                y=data["MA10"],
                mode="lines",
                name="MA10"
            ))

            fig.update_layout(
                template="plotly_dark",
                title=f"{company} Moving Average Analysis",
                title_x=0.5
            )

            st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.dataframe(data.tail(20))

    st.caption(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")