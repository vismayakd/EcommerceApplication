# E-Commerce Web Application

A full-featured e-commerce web application built with Django, featuring product management, shopping cart functionality, wishlist, and order tracking.

## Features

### Customer Features
- **Product Browsing**: Browse products by category with detailed product pages
- **Shopping Cart**: Add, update, and remove items from cart
- **Wishlist**: Save favorite products for later
- **Order Management**: Place orders and track order history
- **User Authentication**: Secure registration and login system

### Admin Features
- **Product Management**: Add, edit, and delete products
- **Category Management**: Organize products into categories
- **Order Management**: View and update order statuses
- **Inventory Control**: Track and manage product stock levels

## Technology Stack

- **Backend**: Django 4.2+
- **Database**: SQLite (development) / PostgreSQL (production ready)
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Image Processing**: Pillow

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <your-repository-url>
   cd ecommerce_project
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (admin account)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## Project Structure

```
ecommerce_project/
├── ecommerce_project/     # Project configuration
│   ├── settings.py        # Django settings
│   ├── urls.py           # Main URL configuration
│   └── wsgi.py           # WSGI configuration
├── shop/                  # Main application
│   ├── models.py         # Database models
│   ├── views.py          # View functions
│   ├── urls.py           # App URL patterns
│   ├── templates/        # HTML templates
│   └── static/           # CSS, JS, images
├── media/                 # User-uploaded files
├── manage.py             # Django management script
└── requirements.txt      # Python dependencies
```

## Database Models

- **Category**: Product categories with images and descriptions
- **Product**: Product details including price, stock, and images
- **Cart**: Shopping cart for authenticated users
- **CartItem**: Individual items in the cart
- **OrderHistory**: Completed orders with status tracking
- **Wishlist**: User's saved favorite products

## Usage

### For Customers
1. Register for an account or login
2. Browse products by category
3. Add products to cart or wishlist
4. Proceed to checkout and place orders
5. View order history and track order status

### For Administrators
1. Login to admin panel at `/admin/`
2. Add categories and products
3. Manage inventory and stock levels
4. Update order statuses
5. View customer orders and details

## Configuration

### Environment Variables (Production)
Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=your-domain.com
DATABASE_URL=your-database-url
```

### Media Files
Ensure the `MEDIA_ROOT` and `MEDIA_URL` are properly configured in `settings.py` for handling product images.

## Deployment

This application is production-ready and can be deployed on platforms like:
- Heroku
- PythonAnywhere
- DigitalOcean
- AWS
- Render

Remember to:
- Set `DEBUG=False` in production
- Configure proper database (PostgreSQL recommended)
- Set up static file serving
- Configure allowed hosts
- Use environment variables for sensitive data

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the [MIT License](LICENSE).

## Contact

For questions or support, please open an issue in the repository.
