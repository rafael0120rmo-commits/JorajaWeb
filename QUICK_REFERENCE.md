# Quick Reference Card

## 🚀 Local Development

```bash
# First time setup
python setup_local.py
pip install -r requirements.txt

# Run app
python app.py

# Verify setup
python verify_setup.py
```

**Access:** http://localhost:5000  
**Admin:** rafael0120rmo@gmail.com / jorajaadmin1

---

## 🌐 Production Deployment

### Supabase Buckets (Create First!)
- ids
- resumes  
- photos
- chat
- locations

### Render Environment Variables
```
SECRET_KEY=<generate-random>
SUPABASE_URL=https://fgfidtzywhghgvkmkugb.supabase.co
SUPABASE_KEY=<your-anon-key>
DATABASE_URL=<auto-provided>
USE_SUPABASE_STORAGE=True
```

### Generate Secret Key
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 📁 File Structure

```
Joraja/
├── app.py                      # Main app
├── config.py                   # Config
├── storage_helper.py           # Supabase storage
├── requirements.txt            # Dependencies
├── Procfile                    # Render config
├── .env                        # Local secrets (DO NOT COMMIT)
├── templates/                  # HTML files
└── static/                     # CSS, JS, uploads
```

---

## 🔧 Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
python app.py

# Setup local environment
python setup_local.py

# Verify configuration
python verify_setup.py

# Generate secret key
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Database error | Check DATABASE_URL format |
| Upload fails | Verify Supabase buckets exist |
| Module not found | Run `pip install -r requirements.txt` |
| Env vars not loaded | Check .env file exists |

---

## 📚 Documentation

- **README.md** - Project overview
- **DEPLOYMENT_GUIDE.md** - Full deployment steps
- **DEPLOYMENT_CHECKLIST.md** - Pre-deployment checklist
- **CHANGES_SUMMARY.md** - What was changed
- **SUPABASE_SETUP.sql** - Storage policies

---

## 🔐 Security

❌ Never commit:
- .env file
- Supabase keys
- Database passwords

✅ Always use:
- Environment variables
- Strong SECRET_KEY
- .gitignore

---

## 📞 Support

**Email:** jorajaweb@gmail.com

---

## ✅ Deployment Checklist

- [ ] Supabase buckets created
- [ ] Storage policies applied
- [ ] Render database created
- [ ] Render web service created
- [ ] Environment variables set
- [ ] Code pushed to Git
- [ ] Deployment successful
- [ ] All features tested

---

**Quick Links:**
- Supabase: https://supabase.com/dashboard
- Render: https://dashboard.render.com
