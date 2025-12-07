# Deployment Guide for Joraja Web

## Prerequisites
1. Supabase account with a project
2. Render account
3. Git repository

---

## Step 1: Setup Supabase Storage

### Create Storage Buckets
Go to your Supabase dashboard → Storage → Create the following buckets:

1. **ids** - For legal ID files
2. **resumes** - For resume files
3. **photos** - For profile photos
4. **chat** - For chat images
5. **locations** - For location photos

### Make Buckets Public
For each bucket:
1. Click on the bucket
2. Go to "Policies"
3. Click "New Policy" → "For full customization"
4. Add this policy for public read access:

```sql
CREATE POLICY "Public Access"
ON storage.objects FOR SELECT
USING (bucket_id = 'bucket-name-here');
```

Replace `bucket-name-here` with: ids, resumes, photos, chat, locations

---

## Step 2: Setup Render

### Create PostgreSQL Database
1. Go to Render Dashboard → New → PostgreSQL
2. Name: `joraja-db`
3. Plan: Free or Starter
4. Click "Create Database"
5. Copy the **Internal Database URL** (starts with `postgres://`)

### Create Web Service
1. Go to Render Dashboard → New → Web Service
2. Connect your Git repository
3. Configure:
   - **Name**: `joraja-web`
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`

### Add Environment Variables
In Render Web Service → Environment:

```
SECRET_KEY=<generate-random-string>
SUPABASE_URL=https://fgfidtzywhghgvkmkugb.supabase.co
SUPABASE_KEY=<your-supabase-anon-key>
DATABASE_URL=<your-render-postgres-url>
USE_SUPABASE_STORAGE=True
```

**Important**: 
- Generate a strong SECRET_KEY (use: `python -c "import secrets; print(secrets.token_hex(32))"`)
- Get SUPABASE_KEY from Supabase Dashboard → Settings → API → anon public key
- DATABASE_URL is auto-provided by Render if you link the database

---

## Step 3: Deploy

1. Push your code to Git
2. Render will automatically deploy
3. Check logs for any errors
4. Visit your app URL

---

## Local Development

1. Copy `.env.example` to `.env`
2. Set `USE_SUPABASE_STORAGE=False` for local file storage
3. Run: `python app.py`

---

## Troubleshooting

### Database Connection Error
- Ensure DATABASE_URL is set correctly
- Check if PostgreSQL database is running on Render

### File Upload Fails
- Verify Supabase buckets exist
- Check bucket policies allow public access
- Confirm SUPABASE_KEY is correct

### App Won't Start
- Check Render logs
- Verify all environment variables are set
- Ensure requirements.txt has all dependencies

---

## Security Notes

⚠️ **IMPORTANT**: 
- Never commit `.env` file to Git
- Regenerate Supabase keys if exposed publicly
- Use strong SECRET_KEY in production
- Keep DATABASE_URL private

---

## Support

For issues, contact: jorajaweb@gmail.com
