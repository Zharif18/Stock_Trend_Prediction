# 📈 Global Stock Market Dashboard with AI Prediction

A modern web-based stock market dashboard built using **Python**, **Streamlit**, and **TensorFlow LSTM**. The application provides real-time stock market visualization, technical analysis, and AI-powered stock price prediction through an interactive and user-friendly interface.

---

## 📖 Overview

The Global Stock Market Dashboard enables users to monitor stock market performance from multiple exchanges, analyze technical indicators, and predict future stock prices using a Long Short-Term Memory (LSTM) deep learning model. The dashboard supports secure user authentication, interactive charts, and downloadable historical stock data.

---

## ✨ Features

- 🔐 User Login & Registration System
- 🌍 Supports US, NSE, and BSE Stock Markets
- 📈 Live Stock Price Monitoring using Yahoo Finance
- 📊 Interactive Charts with Plotly
- 📉 Technical Indicators
  - Moving Average (MA5 & MA10)
  - RSI (Relative Strength Index)
  - MACD (Moving Average Convergence Divergence)
- 🤖 LSTM-based AI Stock Price Prediction
- 📋 Historical Stock Data Table
- 📥 Download Stock Data as CSV
- 🔄 Auto Refresh Support
- 📱 Responsive Streamlit Dashboard

---

## 🛠 Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Yahoo Finance (yFinance)
- Plotly
- TensorFlow / Keras
- Scikit-learn

---

## 🧠 Machine Learning Model

The project uses an **LSTM (Long Short-Term Memory)** neural network to predict future stock prices.

### Model Architecture

- LSTM Layer (64 Units)
- Dropout Layer (0.2)
- LSTM Layer (32 Units)
- Dropout Layer (0.2)
- Dense Output Layer

### Training

- Optimizer: Adam
- Loss Function: Mean Squared Error (MSE)
- Early Stopping
- Train-Test Split: 80% / 20%

### Performance Metrics

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- R² Score

---

## 📊 Technical Indicators

### Moving Average (MA5 & MA10)

Used for identifying short-term market trends and generating Buy/Sell signals.

### RSI

Measures whether a stock is overbought or oversold.

### MACD

Helps identify momentum changes and possible trend reversals.

---

## 📁 Project Structure

```
Global-Stock-Dashboard/
│
├── app.py
├── users.csv
├── requirements.txt
├── README.md
└── assets/
```

---

## 🚀 Installation

Clone the repository

```bash
git clone https://github.com/yourusername/global-stock-dashboard.git
```

Navigate to the project

```bash
cd global-stock-dashboard
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
streamlit run app.py
```

---

## 📌 How to Use

1. Register a new account.
2. Login to the dashboard.
3. Select the desired stock exchange.
4. Choose a company.
5. Select the interval and time period.
6. View market overview and technical indicators.
7. Explore different chart types.
8. Train the LSTM model.
9. View predicted next stock price.
10. Download historical stock data.

---

## 📈 Supported Markets

### US Market

- Apple
- Microsoft
- Tesla
- Amazon
- Google

### NSE

- Reliance Industries
- TCS
- Infosys
- HDFC Bank
- ITC

### BSE

- Reliance
- TCS
- Infosys

---

## 🎯 Future Enhancements

- Portfolio Management
- Real-Time Notifications
- News Sentiment Analysis
- AI Recommendation Engine
- Multi-stock Comparison
- Transformer-based Prediction Models
- Cloud Deployment
- Database Integration
- User Profile Management

---

## 📷 Dashboard Modules

- Login & Registration
- Dashboard
- Technical Analysis
- Interactive Charts
- AI Prediction
- Data Export

---

## 📚 Algorithms Used

- Moving Average
- RSI
- MACD
- LSTM Neural Network
- Min-Max Normalization
- Time Series Forecasting

---

## 📌 Results

The dashboard successfully provides:

- Real-time stock visualization
- Interactive technical analysis
- AI-based next-day stock prediction
- Performance evaluation using MAE, RMSE, and R² Score
- User-friendly interface for beginners and investors

---

## 👨‍💻 Developed By

**Mohamed Zharif**

Department of Computer Science Engineering

---

## 📄 License

This project is developed for educational and academic purposes.
