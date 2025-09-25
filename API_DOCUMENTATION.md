# SevaSetu Backend API Documentation

## Overview
The SevaSetu backend provides a comprehensive REST API for managing volunteers, NGOs, projects, and tasks. Built with Flask, it includes user authentication, file uploads, email notifications, and real-time data persistence with MySQL.

## Base URL
```
http://localhost:5000/api
```

## Authentication
Most endpoints require authentication using JWT tokens. Include the token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

## Response Format
All API responses follow this format:
```json
{
  "message": "Success/Error message",
  "data": { ... },  // Optional: response data
  "error": "Error details"  // Only present on errors
}
```

## Endpoints

### Authentication

#### Register User
```http
POST /api/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "user_type": "volunteer", // or "ngo"
  "full_name": "John Doe", // for volunteers
  "organization_name": "NGO Name", // for NGOs
  "phone": "+1234567890",
  "skills": ["teaching", "healthcare"], // for volunteers
  "interests": ["education", "environment"], // for volunteers
  "description": "NGO description", // for NGOs
  "focus_areas": ["education", "healthcare"] // for NGOs
}
```

**Response:**
```json
{
  "message": "Registration successful",
  "user_id": 123
}
```

#### Login
```http
POST /api/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "message": "Login successful",
  "token": "jwt_token_here",
  "user": {
    "id": 123,
    "email": "user@example.com",
    "user_type": "volunteer",
    "profile": {
      "full_name": "John Doe",
      "points": 150,
      "badge_level": "silver"
    }
  }
}
```

### Profile Management

#### Get Profile
```http
GET /api/profile
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": 123,
  "email": "user@example.com",
  "user_type": "volunteer",
  "full_name": "John Doe",
  "phone": "+1234567890",
  "total_hours": 45,
  "points": 135,
  "badge_level": "silver",
  "created_at": "2024-01-01T00:00:00"
}
```

### File Upload

#### Upload File
```http
POST /api/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**Form Data:**
- `file`: File to upload
- `type`: File type ("profile", "project", "document")

**Response:**
```json
{
  "message": "File uploaded successfully",
  "filename": "unique_filename.jpg",
  "path": "profiles/unique_filename.jpg"
}
```

### Volunteer Dashboard

#### Get Volunteer Dashboard
```http
GET /api/volunteer/dashboard
Authorization: Bearer <token>
```

**Response:**
```json
{
  "volunteer_info": {
    "name": "John Doe",
    "total_hours": 45,
    "points": 135,
    "badge_level": "silver"
  },
  "stats": {
    "pending_tasks": 3,
    "completed_tasks": 12,
    "total_hours": 45,
    "points": 135
  },
  "pending_tasks": [
    {
      "id": 1,
      "title": "Tree Plantation",
      "description": "Plant trees in local park",
      "project_title": "Green City Initiative",
      "ngo_name": "Green Earth NGO",
      "deadline": "2024-12-15T10:00:00",
      "estimated_hours": 4,
      "status": "assigned"
    }
  ],
  "completed_tasks": [...]
}
```

#### Start Task
```http
POST /api/volunteer/tasks/{task_id}/start
Authorization: Bearer <token>
```

#### Complete Task
```http
POST /api/volunteer/tasks/{task_id}/complete
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "hours_logged": 4,
  "feedback": "Great experience working on this project"
}
```

### NGO Dashboard

#### Get NGO Dashboard
```http
GET /api/ngo/dashboard
Authorization: Bearer <token>
```

**Response:**
```json
{
  "ngo_info": {
    "name": "Green Earth NGO",
    "is_approved": true
  },
  "stats": {
    "total_projects": 5,
    "active_projects": 2,
    "completed_projects": 3,
    "total_volunteers": 25,
    "pending_approval": 0
  },
  "recent_projects": [...]
}
```

#### Create Project
```http
POST /api/ngo/projects
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "title": "Clean Water Initiative",
  "description": "Provide clean water access to rural communities",
  "category": "healthcare",
  "location": "Rural District",
  "start_date": "2024-01-15T09:00:00",
  "end_date": "2024-03-15T17:00:00",
  "volunteers_needed": 10,
  "requirements": "Basic health training preferred"
}
```

#### Create Task for Project
```http
POST /api/ngo/projects/{project_id}/tasks
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "title": "Water Quality Testing",
  "description": "Test water quality in 5 villages",
  "estimated_hours": 6,
  "deadline": "2024-02-01T17:00:00",
  "priority": "high"
}
```

### Admin Panel

#### Get Admin Dashboard
```http
GET /api/admin/dashboard
Authorization: Bearer <token>
```

**Response:**
```json
{
  "stats": {
    "total_users": 1250,
    "total_volunteers": 1000,
    "total_ngos": 150,
    "total_projects": 500,
    "pending_ngo_approvals": 5,
    "pending_project_approvals": 12
  },
  "recent_volunteers": [...],
  "recent_ngos": [...]
}
```

#### Get Pending NGO Approvals
```http
GET /api/admin/ngos/pending
Authorization: Bearer <token>
```

#### Approve NGO
```http
POST /api/admin/ngos/{ngo_id}/approve
Authorization: Bearer <token>
```

#### Reject NGO
```http
POST /api/admin/ngos/{ngo_id}/reject
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "reason": "Incomplete documentation"
}
```

### Projects

#### Get Projects
```http
GET /api/projects?page=1&per_page=10&category=education&status=active
```

**Query Parameters:**
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 10)
- `category`: Filter by category
- `status`: Filter by status

**Response:**
```json
{
  "projects": [
    {
      "id": 1,
      "title": "Digital Literacy Program",
      "description": "Teach computer skills to rural students",
      "category": "education",
      "location": "Rural Schools",
      "volunteers_needed": 15,
      "volunteers_registered": 8,
      "status": "active",
      "ngo_name": "Education First NGO",
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 50,
  "pages": 5,
  "current_page": 1
}
```

### Contact

#### Send Contact Message
```http
POST /api/contact
```

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "message": "I'm interested in volunteering for education projects."
}
```

### Statistics

#### Get Platform Statistics
```http
GET /api/stats
```

**Response:**
```json
{
  "total_volunteers": 1000,
  "total_ngos": 150,
  "total_projects": 500,
  "completed_tasks": 2500,
  "total_hours": 15000
}
```

#### Get Leaderboard
```http
GET /api/leaderboard
```

**Response:**
```json
{
  "leaderboard": [
    {
      "rank": 1,
      "name": "Priya Sharma",
      "points": 2250,
      "total_hours": 750,
      "badge_level": "gold"
    }
  ]
}
```

## Error Codes

- `400` - Bad Request (Invalid input data)
- `401` - Unauthorized (Invalid or missing token)
- `403` - Forbidden (Insufficient permissions)
- `404` - Not Found (Resource doesn't exist)
- `500` - Internal Server Error

## Email Notifications

The system automatically sends emails for:
- User registration confirmation
- NGO approval/rejection
- Task completion
- Contact form submissions

## File Upload Support

Supported file types:
- Images: PNG, JPG, JPEG, GIF
- Documents: PDF, DOC, DOCX, TXT
- Maximum file size: 16MB

## Database Schema

### Users Table
- `id` (Primary Key)
- `email` (Unique)
- `password_hash`
- `user_type` (volunteer/ngo/admin)
- `is_active`
- `created_at`

### Volunteers Table
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `full_name`
- `phone`
- `skills` (JSON)
- `interests` (JSON)
- `total_hours`
- `points`
- `badge_level`

### NGOs Table
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `organization_name`
- `description`
- `focus_areas` (JSON)
- `is_approved`

### Projects Table
- `id` (Primary Key)
- `ngo_id` (Foreign Key)
- `title`
- `description`
- `category`
- `status`
- `volunteers_needed`
- `is_approved`

### Tasks Table
- `id` (Primary Key)
- `project_id` (Foreign Key)
- `title`
- `description`
- `estimated_hours`
- `priority`
- `status`

### Task Assignments Table
- `id` (Primary Key)
- `task_id` (Foreign Key)
- `volunteer_id` (Foreign Key)
- `status`
- `hours_logged`
- `completed_at`

## Setup Instructions

1. Install Python 3.7+
2. Install MySQL Server
3. Clone the repository
4. Install requirements: `pip install -r requirements.txt`
5. Configure `.env` file with database and email settings
6. Run setup: `python run_backend.py`

## Environment Variables

Create a `.env` file with:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=sevasetu_db
SECRET_KEY=your_secret_key
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password
```

## Default Admin Account
- Email: `admin@sevasetu.com`
- Password: `admin123`

## Support
For technical support or questions about the API, please contact the development team.