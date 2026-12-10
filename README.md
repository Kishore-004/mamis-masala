
# 🌶️ Mami's Masala – Full-Stack E-Commerce Website

A full-stack e-commerce web application developed for a small business selling homemade masala products. Customers can browse products, add items to their shopping cart, and place orders through WhatsApp. The business owner can manage customer orders through a secure admin dashboard.

## 🌐 Live Demo

- **Customer Website:** https://mamis-masala.netlify.app
- **Backend API:** https://mamis-masala.onrender.com
- **Admin Dashboard:** https://mamis-masala.onrender.com/admin

## 📌 Project Overview

The main objective of this project is to help a small business establish an online presence and simplify its order management process.

The application provides a user-friendly shopping experience for customers and a dedicated admin dashboard for managing orders.

## ✨ Key Features

### Customer Website
- Responsive product listing.
- Multiple product package sizes (100g and 500g).
- Add products to shopping cart.
- Increase or decrease product quantities.
- Remove products from cart.
- Automatic price calculation.
- Customer details and delivery address form.
- Input validation.
- WhatsApp order checkout.

### Backend Functionality
- Flask REST API integration.
- Customer order validation.
- Server-side product price calculation.
- Order storage using SQLite.
- Order and order-item management.

### Admin Dashboard
- Secure admin login.
- Session-based authentication.
- View all customer orders.
- Search orders by customer name, phone number, order ID or product.
- View total orders and new orders.
- Monitor total sales.
- Update order status:
  - New
  - Confirmed
  - Packed
  - Delivered
  - Cancelled
- Automatic dashboard refresh.
- Admin logout functionality.

## 🛠️ Technologies & Frameworks

### Frontend
- HTML5
- CSS3
- JavaScript
- Bootstrap 5.3.3

### Backend
- Python
- Flask
- REST APIs

### Database
- SQLite

### Deployment & Version Control
- Git
- GitHub
- Netlify – Frontend hosting
- Render – Backend hosting

## 🏗️ System Architecture

```text
                 CUSTOMER
                     |
                     v
             FRONTEND WEBSITE
          HTML / CSS / JavaScript
                     |
                     v
               FLASK BACKEND
              REST API SERVICES
                     |
          +----------+----------+
          |                     |
          v                     v
    ORDER VALIDATION       ADMIN LOGIN
          |                     |
          v                     v
       SQLITE             ADMIN DASHBOARD
       DATABASE           ORDER MANAGEMENT
          |
          v
     ORDER DETAILS
```

## 🔄 Order Processing Workflow

1. Customer visits the website.
2. Customer browses available masala products.
3. Customer selects package sizes and quantities.
4. Products are added to the shopping cart.
5. Customer enters name, mobile number and delivery address.
6. Frontend sends order details to the Flask backend.
7. Backend validates customer information and order items.
8. Backend calculates product prices.
9. Order information is saved in the SQLite database.
10. Customer is redirected to WhatsApp checkout.
11. Admin logs in and manages customer orders.

## 📂 Project Structure

```text
mammis-masala/
│
├── index.html
├── style.css
├── script.js
│
├── app.py
├── database.py
├── admin.html
│
├── requirements.txt
├── .gitignore
│
└── README.md
```

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.x
- Visual Studio Code
- Git
- Web browser

### 1. Clone the Repository

```bash
git clone https://github.com/Kishore-004/mamis-masala.git
```

### 2. Navigate to Project Directory

```bash
cd mamis-masala
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Before running the application, configure:

```text
SECRET_KEY=your_generated_secret_key
ADMIN_USERNAME=your_admin_username
ADMIN_PASSWORD=your_admin_password
```

Keep these values private. Never commit real credentials to GitHub.

### 7. Run Flask Backend

```bash
python app.py
```

The backend runs locally at:

```text
http://127.0.0.1:5000
```

### 8. Run Frontend

Open `index.html` using the VS Code Live Server extension.

For local frontend testing, configure the frontend API URL to point to the local Flask backend.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome page |
| GET | `/test` | Check backend status |
| POST | `/api/orders` | Create customer order |
| GET | `/api/orders` | Retrieve orders (admin login required) |
| POST | `/api/admin/login` | Admin login |
| GET | `/api/admin/session` | Check admin session |
| POST | `/api/admin/logout` | Admin logout |
| PUT | `/api/orders/<id>/status` | Update order status (admin login required) |

## 🚀 Deployment

### Frontend Deployment
The frontend is deployed using Netlify.

### Backend Deployment
The Python Flask backend is deployed using Render with Gunicorn.

### Version Control
GitHub is used to manage source code and project updates.

## 🔐 Security Features

- Admin credentials configured through environment variables.
- Flask session-based authentication.
- Protected order retrieval endpoint.
- Protected order status update endpoint.
- Server-side order validation.
- Server-side product price calculation.
- HTTP-only session cookies and secure cookie settings on production HTTPS.

## 📚 Learning Outcomes

Through this project, I gained practical experience in:

- Full-stack web development.
- Python Flask application development.
- REST API integration.
- Frontend and backend communication.
- SQLite database operations.
- Admin authentication and session management.
- Git and GitHub version control.
- Netlify and Render deployment.
- Debugging CORS and deployment issues.

## 🔮 Future Enhancements

- Migrate SQLite to PostgreSQL with persistent hosting.
- Integrate an online payment gateway.
- Add customer order tracking.
- Add product management for administrators.
- Add inventory management.
- Implement stronger security protections, including CSRF protection and login rate limiting.
- Generate downloadable order invoices.

## 👨‍💻 Developer

**Kishor B**

B.Tech – Artificial Intelligence and Data Science

GitHub: https://github.com/Kishore-004

---

⭐ If you find this project interesting, feel free to explore the repository!

