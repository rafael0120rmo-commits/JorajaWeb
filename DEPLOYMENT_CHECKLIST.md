# Deployment Checklist

Use this checklist to ensure everything is set up correctly before deploying.

## Pre-Deployment

### Supabase Setup
- [ ] Supabase account created
- [ ] Project created in Supabase
- [ ] Storage buckets created:
  - [ ] `ids`
  - [ ] `resumes`
  - [ ] `photos`
  - [ ] `chat`
  - [ ] `locations`
- [ ] Storage policies applied (see SUPABASE_SETUP.sql)
- [ ] Supabase URL copied
- [ ] Supabase anon key copied

### Render Setup
- [ ] Render account created
- [ ] PostgreSQL database created
- [ ] Database URL copied (Internal Database URL)
- [ ] Web Service created
- [ ] Git repository connected

### Code Preparation
- [ ] All changes committed to Git
- [ ] `.env` file NOT committed (check .gitignore)
- [ ] Sensitive data removed from code
- [ ] requirements.txt up to date

## Deployment

### Environment Variables on Render
Set these in Render Dashboard → Web Service → Environment:

- [ ] `SECRET_KEY` = (generate with: `python -c "import secrets; print(secrets.token_hex(32))"`)
- [ ] `SUPABASE_URL` = Your Supabase project URL
- [ ] `SUPABASE_KEY` = Your Supabase anon public key
- [ ] `DATABASE_URL` = Your Render PostgreSQL URL (auto-provided if linked)
- [ ] `USE_SUPABASE_STORAGE` = True

### Deploy
- [ ] Push code to Git repository
- [ ] Render automatically builds and deploys
- [ ] Check Render logs for errors
- [ ] Wait for "Live" status

## Post-Deployment Testing

### Basic Tests
- [ ] Website loads successfully
- [ ] Can register new account
- [ ] Can login with test account
- [ ] Can logout
- [ ] Admin login works (rafael0120rmo@gmail.com / jorajaadmin1)

### File Upload Tests
- [ ] Profile photo upload works
- [ ] Cleaner application (ID upload) works
- [ ] Resume upload works
- [ ] Job posting (location photo) works
- [ ] Chat image upload works
- [ ] Files are accessible via Supabase URLs

### Database Tests
- [ ] New users are saved
- [ ] Jobs can be posted
- [ ] Applications can be submitted
- [ ] Chat messages are saved
- [ ] Notifications work

### Admin Tests
- [ ] Admin dashboard accessible
- [ ] Can approve/reject cleaner applications
- [ ] Can view reports
- [ ] Can manage users

## Troubleshooting

### If deployment fails:
1. Check Render logs for error messages
2. Verify all environment variables are set
3. Ensure DATABASE_URL is correct
4. Check if Supabase buckets exist

### If file uploads fail:
1. Verify Supabase buckets exist
2. Check bucket policies in Supabase
3. Confirm SUPABASE_KEY is correct
4. Check Render logs for upload errors

### If database errors occur:
1. Verify DATABASE_URL format (should start with postgresql://)
2. Check if PostgreSQL database is running
3. Ensure database is linked to web service
4. Check for migration issues

## Rollback Plan

If something goes wrong:
1. Check Render logs for specific errors
2. Revert to previous Git commit if needed
3. Redeploy from Render dashboard
4. Contact support if issues persist

## Success Criteria

✅ Deployment is successful when:
- Website is accessible via Render URL
- Users can register and login
- Files upload to Supabase successfully
- Database operations work correctly
- No errors in Render logs
- Admin panel is functional

---

## Notes

- First deployment may take 5-10 minutes
- Free tier databases may sleep after inactivity
- Monitor Render logs during first 24 hours
- Test all features after deployment

---

**Last Updated**: January 2025
