# SevaSetu - Complete Web Application

SevaSetu is a comprehensive platform that bridges the gap between NGOs, volunteers, and citizens to create meaningful social impact. This repository contains both the frontend and backend components of the application.

## 🌟 Features

### Frontend Features
- **Welcome Page** with smooth animations
- **Responsive Design** that works on all devices
- **Hero Section** with call-to-action buttons
- **Statistics Dashboard** showing platform metrics
- **About Section** explaining the platform's mission
- **Awareness Campaigns** for various social causes
- **How It Works** step-by-step guide
- **Leaderboard** with volunteer rankings and badges
- **Contact Forms** for user engagement
- **Volunteer Dashboard** for task management
- **Admin Panel** for platform management

### Backend Features
- **RESTful API** built with Flask
- **MySQL Database** integration
- **JWT Authentication** system
- **User Management** (Volunteers, NGOs, Admins)
- **Project & Task Management**
- **File Upload** capabilities
- **Email Notifications** system
- **Real-time Data** persistence
- **Admin Controls** for approvals and management

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- MySQL Server 5.7 or higher
- Modern web browser

### Option 1: Automated Setup (Recommended)

1. **Clone or download** this repository
2. **Navigate** to the project directory
3. **Run the setup script**:
   ```bash
   python run_backend.py
   ```
4. **Follow the prompts** to configure your database and email settings
5. **Open your browser** and go to `http://localhost:5000` for the API or open `index.html` for the frontend

### Option 2: Manual Setup

#### Backend Setup

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up MySQL database**:
   ```bash
   python database_setup.py
   ```

3. **Configure environment variables**:
   - Copy `.env.example` to `.env`
   - Edit `.env` with your database and email credentials:
   ```
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=sevasetu_db
   MAIL_USERNAME=your_email@gmail.com
   MAIL_PASSWORD=your_app_password
   ```

4. **Start the backend server**:
   ```bash
   python app.py
   ```

#### Frontend Setup

1. **Open the frontend**:
   - Simply open `index.html` in your web browser
   - Or serve it using a local server:
   ```bash
   python -m http.server 8000
   ```
   Then visit `http://localhost:8000`

## 📁 Project Structure

```
sevasetu/
├── Frontend/
│   ├── index.html          # Main HTML file
│   ├── styles.css          # CSS styles
│   └── script.js           # JavaScript functionality
├── Backend/
│   ├── app.py              # Main Flask application
│   ├── api_routes.py       # Additional API routes
│   ├── database_setup.py   # Database setup script
│   ├── run_backend.py      # Automated setup script
│   ├── test_api.py         # API testing script
│   └── requirements.txt    # Python dependencies
├── uploads/                # File upload directory
├── .env.example           # Environment variables template
├── API_DOCUMENTATION.md   # Complete API documentation
└── README.md              # This file
```

## 🔧 Configuration

### Database Configuration
Edit your `.env` file:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=sevasetu_db
```

### Email Configuration (Optional)
For email notifications, configure SMTP settings:
```
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password
```

**Note**: For Gmail, you'll need to use an "App Password" instead of your regular password.

## 🧪 Testing

### Test the Backend API
```bash
python test_api.py
```

This will run comprehensive tests on all API endpoints and show you if everything is working correctly.

### Manual Testing
1. **Frontend**: Open `index.html` and navigate through all sections
2. **Backend**: Use the API documentation to test endpoints with tools like Postman or curl

## 👥 User Accounts

### Default Admin Account
- **Email**: `admin@sevasetu.com`
- **Password**: `admin123`

### Creating User Accounts
- **Volunteers**: Register through the frontend or API
- **NGOs**: Register and wait for admin approval
- **Admins**: Created manually in the database

## 📊 Database Schema

The application uses the following main tables:
- `users` - User authentication and basic info
- `volunteers` - Volunteer profiles and statistics
- `ngos` - NGO information and approval status
- `projects` - NGO projects and campaigns
- `tasks` - Individual tasks within projects
- `task_assignments` - Volunteer task assignments
- `contact_messages` - Contact form submissions

## 🔌 API Endpoints

### Authentication
- `POST /api/register` - User registration
- `POST /api/login` - User login
- `GET /api/profile` - Get user profile

### Volunteers
- `GET /api/volunteer/dashboard` - Volunteer dashboard
- `POST /api/volunteer/tasks/{id}/start` - Start a task
- `POST /api/volunteer/tasks/{id}/complete` - Complete a task

### NGOs
- `GET /api/ngo/dashboard` - NGO dashboard
- `POST /api/ngo/projects` - Create project
- `POST /api/ngo/projects/{id}/tasks` - Create task

### Admin
- `GET /api/admin/dashboard` - Admin dashboard
- `GET /api/admin/ngos/pending` - Pending NGO approvals
- `POST /api/admin/ngos/{id}/approve` - Approve NGO

### Public
- `GET /api/projects` - List projects
- `GET /api/stats` - Platform statistics
- `GET /api/leaderboard` - Volunteer leaderboard
- `POST /api/contact` - Contact form

For complete API documentation, see [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

## 🎨 Frontend Features

### Responsive Design
- Mobile-first approach
- Works on all screen sizes
- Touch-friendly interface

### Interactive Elements
- Smooth scrolling navigation
- Animated statistics counters
- Modal forms for registration
- Real-time form validation

### Accessibility
- Semantic HTML structure
- Keyboard navigation support
- Screen reader friendly

## 🔒 Security Features

- **Password Hashing** using bcrypt
- **JWT Token** authentication
- **Input Validation** on all endpoints
- **File Upload** restrictions
- **SQL Injection** protection via SQLAlchemy
- **CORS** configuration for cross-origin requests

## 📧 Email Notifications

The system sends automated emails for:
- Welcome messages for new users
- NGO approval/rejection notifications
- Task completion confirmations
- Contact form acknowledgments

## 📱 Mobile Support

The frontend is fully responsive and provides an excellent experience on:
- Desktop computers
- Tablets
- Mobile phones
- All modern browsers

## 🚀 Deployment

### Local Development
- Frontend: Open `index.html` or use `python -m http.server`
- Backend: Run `python app.py`

### Production Deployment
- Use a production WSGI server like Gunicorn
- Configure a reverse proxy (Nginx)
- Use environment variables for sensitive data
- Set up SSL certificates
- Configure database backups

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

If you encounter any issues:

1. **Check the logs** in your terminal
2. **Verify database connection** using the test script
3. **Ensure all dependencies** are installed
4. **Check the API documentation** for correct usage
5. **Run the test script** to identify specific issues

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Flask framework for the robust backend
- Font Awesome for beautiful icons
- MySQL for reliable data storage
- All the volunteers and NGOs who inspire this platform

---

**Made with ❤️ for social good**

For technical support or questions, please refer to the API documentation or create an issue in the repository.