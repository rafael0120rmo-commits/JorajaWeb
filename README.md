# Joraja Web - Cleaning Service Platform

A Flask-based web application connecting cleaners with clients.

## Features
- User registration and authentication
- Cleaner application system
- Job posting and application
- Real-time chat messaging
- Admin moderation panel
- Rating and review system
- File uploads (IDs, resumes, photos)

## Tech Stack
- **Backend**: Flask, SQLAlchemy
- **Database**: SQLite (local) / PostgreSQL (production)
- **Storage**: Local filesystem (dev) / Supabase Storage (production)
- **Deployment**: Render

---

## Quick Start (Local Development)

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd Joraja
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Setup environment
```bash
python setup_local.py
```

### 4. Run the application
```bash
python app.py
```

### 5. Open browser
```
http://localhost:5000
```

### Default Admin Account
- Email: `rafael0120rmo@gmail.com`
- Password: `jorajaadmin1`

---

## Production Deployment

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions on deploying to Render with Supabase.

### Quick Checklist:
- [ ] Create Supabase buckets (ids, resumes, photos, chat, locations)
- [ ] Set up Supabase storage policies
- [ ] Create Render PostgreSQL database
- [ ] Create Render Web Service
- [ ] Set environment variables on Render
- [ ] Deploy!

---

## Environment Variables

### Required for Production:
```
SECRET_KEY=<random-secret-key>
SUPABASE_URL=<your-supabase-url>
SUPABASE_KEY=<your-supabase-anon-key>
DATABASE_URL=<render-postgres-url>
USE_SUPABASE_STORAGE=True
```

### Local Development:
```
SECRET_KEY=<any-string>
USE_SUPABASE_STORAGE=False
```

---

## Project Structure
```
Joraja/
├── app.py                  # Main application
├── config.py               # Configuration
├── storage_helper.py       # Supabase storage functions
├── utils.py                # Utility functions
├── requirements.txt        # Python dependencies
├── Procfile               # Render deployment config
├── runtime.txt            # Python version
├── templates/             # HTML templates
├── static/                # CSS, JS, uploads
└── instance/              # SQLite database (local)
```

---

## File Upload System

### Development Mode
- Files saved to `static/uploads/` locally
- Set `USE_SUPABASE_STORAGE=False`

### Production Mode
- Files uploaded to Supabase Storage
- Set `USE_SUPABASE_STORAGE=True`
- Requires Supabase buckets to be created

---

## Database Models

- **User** - User accounts (clients, cleaners, admin)
- **CleaningRequest** - Job postings
- **JobApplication** - Cleaner applications to jobs
- **ChatMessage** - Chat messages between users
- **CleanerReport** - Reports against cleaners
- **Notification** - User notifications

---

## Security Notes

⚠️ **Important**:
- Never commit `.env` file
- Keep Supabase keys private
- Use strong SECRET_KEY in production
- Regenerate keys if exposed

---

## Support

For issues or questions:
- Email: jorajaweb@gmail.com

---

## License

Proprietary - All rights reserved
