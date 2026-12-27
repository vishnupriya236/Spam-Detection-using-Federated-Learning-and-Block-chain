# Smart Spam Guard – Privacy-Preserving Spam Detection Using Federated Learning and Blockchain

 🌐 Live Demo
[**Click here to view the deployed website**](https://spam-detection-using-federated-learning.onrender.com)

##  Project Overview
Smart Spam Guard is a privacy-preserving spam detection system that combines Machine Learning, Federated Learning, and Blockchain technology to detect spam messages while protecting user data.

The project demonstrates how multiple clients can collaboratively improve a spam detection model without sharing their raw data.

## Key Features
- **Spam Detection:** Classifies messages as Spam or Ham.
- **Federated Learning:** Uses Federated Averaging (FedAvg) to combine model updates from multiple clients.
- **Blockchain:** Maintains a tamper-evident record of client updates using hashing.
- **Privacy Preservation:** Raw client messages are not shared during federated learning.
- **Admin Dashboard:** Provides visualizations of model and blockchain activity.

## 🛠️ Technologies Used

- Python
- Machine Learning – Scikit-learn
- FastAPI
- Federated Learning – FedAvg
- Blockchain – SHA-256 Hashing
- MongoDB
- HTML, CSS, JavaScript
- Tailwind CSS and Chart.js

## 📂 Project Structure

```text
Smart-Spam-Guard-Reconstructed-Backend/
│
├── backend/
│   ├── main.py
│   ├── model.py
│   ├── blockchain.py
│   └── database.py
│
├── index.html
├── requirements.txt
└── README.md
```

##  Deployment

The frontend website is deployed using Render Static Site.

**Live URL:** https://spam-detection-using-federated-learning.onrender.com

**Note:** The currently deployed frontend uses simulated interactions. The Python backend source code is included in this repository but is not yet connected to the live website.

##  Project Goal

To demonstrate a privacy-preserving spam detection approach by combining collaborative machine learning with blockchain-based integrity verification.
