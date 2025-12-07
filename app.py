from flask import Flask, render_template, redirect, url_for, request, flash, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps
import os
import json
from config import Config
from storage_helper import upload_file_to_supabase, get_public_url, save_file_local_fallback


# ======================================================
# App Setup
# ======================================================
app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'


# ======================================================
# Helper for allowed file extensions
# ======================================================
def allowed_file(filename, allowed_set):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_set

def save_file(file, folder, filename, bucket_name):
    """Save file to Supabase Storage (production) or local (development)"""
    if Config.USE_SUPABASE_STORAGE:
        # Production: Save to Supabase only
        success = upload_file_to_supabase(file, bucket_name, filename)
        if not success:
            raise Exception(f"Failed to upload {filename} to Supabase")
    else:
        # Development: Save locally
        save_file_local_fallback(file, folder, filename)
    
    return filename

def get_file_url(filename, bucket_name):
    """Get file URL from Supabase or local path"""
    if Config.USE_SUPABASE_STORAGE:
        return get_public_url(bucket_name, filename)
    else:
        # Local development path
        return f"/static/uploads/{bucket_name}/{filename}"


# ======================================================
# Models
# ======================================================
class User(UserMixin, db.Model):
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    contact_number = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    home_address = db.Column(db.String(200), nullable=False)
    profile_photo = db.Column(db.String(200), nullable=True)
    password_hash = db.Column(db.String(500), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')

    # Status
    is_deleted = db.Column(db.Boolean, default=False)
    is_blacklisted = db.Column(db.Boolean, default=False)
    blacklisted_from_report = db.Column(db.Boolean, default=False)

    # Cleaner application
    cleaner_status = db.Column(db.String(20), default='none')
    legal_id_type = db.Column(db.String(50))
    legal_id_file = db.Column(db.String(200))
    resume_file = db.Column(db.String(200))
    resume_json = db.Column(db.Text)
    rejection_reason = db.Column(db.Text)

    # Jobs posted
    jobs = db.relationship('CleaningRequest', foreign_keys='CleaningRequest.user_id', backref='user', lazy=True)

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_cleaner(self):
        return self.role == 'cleaner'
    
    @property
    def average_rating(self):
        if not self.is_cleaner:
            return None
        ratings = [app.rating for app in self.job_applications if app.rating is not None]
        return round(sum(ratings) / len(ratings), 1) if ratings else None


class CleaningRequest(db.Model):
    __tablename__ = 'cleaning_request'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    region = db.Column(db.String(100), nullable=False)
    province = db.Column(db.String(100), nullable=False)
    municipality = db.Column(db.String(100), nullable=False)
    barangay = db.Column(db.String(100), nullable=False)
    house_number = db.Column(db.String(50))
    street = db.Column(db.String(100))
    subdivision = db.Column(db.String(100))
    salary_per_hour = db.Column(db.Float)
    payment_method = db.Column(db.String(50))
    contact_person = db.Column(db.String(100))
    duration_days = db.Column(db.Integer)
    duration_hours = db.Column(db.Integer)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_deleted = db.Column(db.Boolean, default=False)
    is_private = db.Column(db.Boolean, default=False)
    target_cleaner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    location_photo = db.Column(db.String(200), nullable=True)
    google_maps_link = db.Column(db.String(500), nullable=True)
    
    target_cleaner = db.relationship('User', foreign_keys=[target_cleaner_id])


class JobApplication(db.Model):
    __tablename__ = 'job_application'

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('cleaning_request.id'), nullable=False)
    cleaner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    date_applied = db.Column(db.DateTime, default=datetime.utcnow)
    postponed_until = db.Column(db.DateTime)
    rating = db.Column(db.Integer)
    is_new_chat = db.Column(db.Boolean, default=True)
    is_viewed = db.Column(db.Boolean, default=False)
    
    job = db.relationship('CleaningRequest', backref='applications')
    cleaner = db.relationship('User', backref='job_applications')


class ChatMessage(db.Model):
    __tablename__ = 'chat_message'

    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('job_application.id'), nullable=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    message = db.Column(db.Text, nullable=False)
    image_file = db.Column(db.String(200), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
    is_admin_chat = db.Column(db.Boolean, default=False)
    is_pinned = db.Column(db.Boolean, default=False)
    
    application = db.relationship('JobApplication', backref='chat_messages')
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    receiver = db.relationship('User', foreign_keys=[receiver_id])


class CleanerReport(db.Model):
    __tablename__ = 'cleaner_report'

    id = db.Column(db.Integer, primary_key=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    reported_cleaner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    application_id = db.Column(db.Integer, db.ForeignKey('job_application.id'), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending')
    date_reported = db.Column(db.DateTime, default=datetime.utcnow)
    
    reporter = db.relationship('User', foreign_keys=[reporter_id])
    reported_cleaner = db.relationship('User', foreign_keys=[reported_cleaner_id])
    application = db.relationship('JobApplication')


class Notification(db.Model):
    __tablename__ = 'notification'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    application_id = db.Column(db.Integer, db.ForeignKey('job_application.id'), nullable=True)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='notifications')
    application = db.relationship('JobApplication')


# ======================================================
# Login Loader
# ======================================================
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ======================================================
# Admin Decorator
# ======================================================
def admin_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            flash("Access denied.", "danger")
            return redirect(url_for('dashboard'))
        return view_func(*args, **kwargs)
    return wrapper




# ======================================================
# PUBLIC ROUTES
# ======================================================
@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form['full_name']
        age = int(request.form['age'])
        dob = datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d')
        gender = request.form['gender']
        contact_number = request.form['contact_number']
        email = request.form['email']
        home_address = request.form['home_address']
        password = request.form['password']

        # Validate password length
        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return redirect(url_for('register'))

        # Use calculated age instead of user input
        today = datetime.today()
        calc_age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        age = calc_age  # Override with calculated age

        # Unique email
        if User.query.filter_by(email=email).first():
            flash("Email already registered.", "danger")
            return redirect(url_for('register'))

        # Create user
        user = User(
            full_name=full_name,
            age=age,
            date_of_birth=dob,
            gender=gender,
            contact_number=contact_number,
            email=email,
            home_address=home_address,
            profile_photo=None,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password_hash, password):
            flash("Incorrect Email or Password", "danger")
            return redirect(url_for('login'))

        if user.is_blacklisted:
            if user.blacklisted_from_report:
                flash("Your account has been blacklisted due to a discrepancy in your service. Our moderators will contact you shortly. Contact us at jorajaweb@gmail.com for inquiries.", "danger")
            else:
                flash("Your account has been blacklisted due to maintenance. Please standby. Contact us at jorajaweb@gmail.com for inquiries.", "danger")
            return redirect(url_for('login'))

        login_user(user)
        return redirect(url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


@app.route('/terms')
def terms():
    agreed = request.args.get('agreed', 'false')
    return render_template('terms.html', current_date=datetime.now(), agreed=agreed)


@app.route('/agree_terms', methods=['POST'])
@login_required
def agree_terms():
    return {'success': True}


@app.route('/delete_my_account', methods=['POST'])
@login_required
def delete_my_account():
    user = User.query.get(current_user.id)
    user.is_deleted = True
    db.session.commit()
    logout_user()
    return {'success': True}


@app.route('/dashboard')
@login_required
def dashboard():
    search = request.args.get('search', '')
    municipality = request.args.get('municipality', '')
    
    query = CleaningRequest.query.join(User, CleaningRequest.user_id == User.id).filter(
        CleaningRequest.is_deleted == False,
        CleaningRequest.is_private == False,
        User.is_deleted == False,
        User.is_blacklisted == False
    )
    
    if search:
        query = query.filter(
            CleaningRequest.title.contains(search) |
            CleaningRequest.description.contains(search) |
            CleaningRequest.municipality.contains(search) |
            CleaningRequest.barangay.contains(search)
        )
    
    if municipality:
        query = query.filter(CleaningRequest.municipality == municipality)
    
    jobs = query.order_by(CleaningRequest.date_posted.desc()).all()
    job_count = len(jobs)
    
    # Check if current cleaner has applied to each job
    if current_user.is_cleaner:
        for job in jobs:
            job.has_applied = any(app.cleaner_id == current_user.id for app in job.applications)
    
    return render_template('dashboard.html', jobs=jobs, search=search, municipality=municipality, job_count=job_count)


@app.route('/hire_cleaner')
@login_required
def hire_cleaner():
    sort_by = request.args.get('sort', 'newest')
    search = request.args.get('search', '')
    
    if search:
        cleaners = User.query.filter(
            User.role == 'cleaner',
            User.is_deleted == False,
            User.is_blacklisted == False,
            User.id != current_user.id,
            User.full_name.contains(search) |
            User.home_address.contains(search)
        ).all()
    else:
        cleaners = User.query.filter(
            User.role == 'cleaner',
            User.is_deleted == False,
            User.is_blacklisted == False,
            User.id != current_user.id
        ).all()
    
    # Add average rating and hire status to each cleaner
    for cleaner in cleaners:
        ratings = [app.rating for app in cleaner.job_applications if app.rating is not None]
        cleaner.avg_rating = round(sum(ratings) / len(ratings), 1) if ratings else 0
        
        # Check if user has active job with this cleaner
        active_job = JobApplication.query.join(CleaningRequest).filter(
            CleaningRequest.user_id == current_user.id,
            CleaningRequest.target_cleaner_id == cleaner.id,
            CleaningRequest.is_private == True,
            JobApplication.status.in_(['pending', 'accepted', 'postponed', 'postpone_requested'])
        ).first()
        cleaner.is_hired = active_job is not None
    
    # Sort cleaners
    if sort_by == 'name':
        cleaners.sort(key=lambda x: x.full_name)
    elif sort_by == 'oldest':
        cleaners.sort(key=lambda x: x.id)
    elif sort_by == 'rating':
        cleaners.sort(key=lambda x: x.avg_rating, reverse=True)
    else:  # newest (default)
        cleaners.sort(key=lambda x: x.id, reverse=True)
    
    return render_template('hire_cleaner.html', cleaners=cleaners, sort_by=sort_by, search=search)


@app.route('/my_jobs')
@login_required
def my_jobs():
    search = request.args.get('search', '')
    status_filter = request.args.get('status', 'all')
    
    # Get all jobs posted by user (including deleted ones)
    jobs_query = CleaningRequest.query.filter_by(user_id=current_user.id)
    
    if search:
        jobs_query = jobs_query.filter(
            CleaningRequest.title.contains(search) |
            CleaningRequest.description.contains(search)
        )
    
    jobs = jobs_query.all()
    
    # Add application status to each job
    for job in jobs:
        if job.is_deleted:
            job.app_status = 'deleted'
            job.cleaner_name = job.applications[0].cleaner.full_name if job.applications else None
        elif job.applications:
            job.app_status = job.applications[0].status
            job.cleaner_name = job.applications[0].cleaner.full_name if job.applications else None
            # Check if cleaner has been reported
            job.is_reported = CleanerReport.query.filter_by(
                reporter_id=current_user.id,
                application_id=job.applications[0].id
            ).first() is not None
        else:
            job.app_status = 'no_applications'
            job.cleaner_name = None
            job.is_reported = False
    
    # Filter by status
    if status_filter != 'all':
        if status_filter == 'active':
            jobs = [job for job in jobs if job.app_status == 'accepted']
        else:
            jobs = [job for job in jobs if job.app_status == status_filter]
    
    return render_template('my_jobs.html', jobs=jobs, search=search, status_filter=status_filter)


@app.route('/hire_specific_cleaner/<int:cleaner_id>', methods=['GET', 'POST'])
@login_required
def hire_specific_cleaner(cleaner_id):
    cleaner = User.query.get_or_404(cleaner_id)
    if cleaner.role != 'cleaner' or cleaner.is_deleted or cleaner.is_blacklisted:
        flash("Cleaner not available.", "danger")
        return redirect(url_for('hire_cleaner'))
    
    if request.method == 'POST':
        # Validate salary
        salary_per_hour = float(request.form.get('salary_per_hour', 0))
        if salary_per_hour < 50:
            flash("Minimum salary per hour must be ₱50.", "danger")
            flash("This ensures fair compensation for our cleaning professionals.", "danger")
            return redirect(url_for('hire_specific_cleaner', cleaner_id=cleaner_id))
        
        location_photo = request.files.get('location_photo')
        if not location_photo or not location_photo.filename:
            flash("Location photo is required.", "danger")
            return redirect(url_for('hire_specific_cleaner', cleaner_id=cleaner_id))
        
        if not allowed_file(location_photo.filename, {'png', 'jpg', 'jpeg'}):
            flash("Invalid photo format. Please use PNG, JPG, or JPEG.", "danger")
            return redirect(url_for('hire_specific_cleaner', cleaner_id=cleaner_id))
        
        photo_filename = f"{datetime.utcnow().timestamp()}_{current_user.id}_{location_photo.filename}"
        save_file(location_photo, Config.LOCATION_FOLDER, photo_filename, 'locations')
        
        job = CleaningRequest(
            title=request.form['title'],
            description=request.form['description'],
            region='CALABARZON',
            province=request.form['province'],
            municipality=request.form['municipality'],
            barangay=request.form['barangay'],
            house_number=request.form['house_number'],
            street=request.form['street'],
            subdivision=request.form.get('subdivision', ''),
            salary_per_hour=request.form.get('salary_per_hour', 0),
            payment_method=request.form['payment_method'],
            contact_person=request.form.get('contact_person', ''),
            duration_days=request.form.get('duration_days', 0),
            duration_hours=request.form.get('duration_hours', 0),
            user_id=current_user.id,
            is_private=True,
            target_cleaner_id=cleaner_id,
            location_photo=photo_filename
        )
        db.session.add(job)
        db.session.flush()
        
        # Create job application automatically
        application = JobApplication(job_id=job.id, cleaner_id=cleaner_id)
        db.session.add(application)
        db.session.flush()
        
        # Create notification for the person who hired
        notification = Notification(
            user_id=current_user.id,
            application_id=application.id,
            message=f"You have hired {cleaner.full_name}, please wait for their response."
        )
        db.session.add(notification)
        
        # Create notification for the cleaner being hired
        cleaner_notification = Notification(
            user_id=cleaner_id,
            application_id=application.id,
            message="Someone wants to hire you. View your Cleaner Tasks"
        )
        db.session.add(cleaner_notification)
        db.session.commit()
        
        flash(f"Job offer sent to {cleaner.full_name}!", "success")
        return redirect(url_for('hire_cleaner'))
    
    return render_template('hire_specific_cleaner.html', cleaner=cleaner)


# ======================================================
# CLEANER APPLICATION
# ======================================================
@app.route('/become_cleaner', methods=['GET', 'POST'])
@login_required
def become_cleaner():
    if current_user.cleaner_status == 'pending':
        return render_template('cleaner_registration.html')

    if request.method == 'POST':
        current_user.cleaner_status = 'pending'
        db.session.commit()
        flash("Submission Complete. Please wait for verification (Under 24 hours).", "success")
        return redirect(url_for('become_cleaner'))

    # Parse existing resume data for template
    resume_data = {}
    if current_user.resume_json:
        try:
            resume_data = json.loads(current_user.resume_json)
        except:
            resume_data = {}
    
    return render_template('cleaner_registration.html', resume_data=resume_data)


@app.route('/submit_cleaner_application', methods=['POST'])
@login_required
def submit_cleaner_application():
    user = current_user
    
    # Process the application
    legal_id_type = request.form.get('legal_id_type')
    if legal_id_type:
        user.legal_id_type = legal_id_type

    # VALID ID
    valid_id = request.files.get('legal_id_file')
    if valid_id and valid_id.filename:
        if allowed_file(valid_id.filename, Config.ALLOWED_ID_EXTENSIONS):
            filename = f"{user.id}_VALIDID_{valid_id.filename}"
            save_file(valid_id, Config.ID_FOLDER, filename, 'ids')
            user.legal_id_file = filename
        else:
            flash("Not a supported file type. Accepted file types: PNG, JPG, JPEG, PDF, DOC, DOCX", "danger")
            return redirect(url_for("become_cleaner"))

    # RESUME FILE UPLOAD ONLY
    resume_file = request.files.get('resume_file')
    if resume_file and resume_file.filename:
        if allowed_file(resume_file.filename, Config.ALLOWED_RESUME_EXTENSIONS):
            filename = f"{user.id}_RESUME_{resume_file.filename}"
            save_file(resume_file, Config.RESUME_FOLDER, filename, 'resumes')
            user.resume_file = filename
        else:
            flash("Not a supported file type. Accepted file types: PDF, DOC, DOCX, PNG, JPG, JPEG", "danger")
            return redirect(url_for("become_cleaner"))

    user.cleaner_status = "pending"
    db.session.commit()
    flash("Application Submitted! Wait for admin approval.", "success")
    return redirect(url_for("become_cleaner"))


# ======================================================
# JOBS
# ======================================================
@app.route('/post_job', methods=['GET', 'POST'])
@login_required
def post_job():
    if request.method == 'POST':
        # Validate salary
        salary_per_hour = float(request.form.get('salary_per_hour', 0))
        if salary_per_hour < 50:
            flash("Minimum salary per hour must be ₱50.", "danger")
            flash("This ensures fair compensation for our cleaning professionals.", "danger")
            return redirect(url_for('post_job'))
        
        location_photo = request.files.get('location_photo')
        if not location_photo or not location_photo.filename:
            flash("Location photo is required.", "danger")
            return redirect(url_for('post_job'))
        
        if not allowed_file(location_photo.filename, {'png', 'jpg', 'jpeg'}):
            flash("Invalid photo format. Please use PNG, JPG, or JPEG.", "danger")
            return redirect(url_for('post_job'))
        
        photo_filename = f"{datetime.utcnow().timestamp()}_{current_user.id}_{location_photo.filename}"
        save_file(location_photo, Config.LOCATION_FOLDER, photo_filename, 'locations')
        
        job = CleaningRequest(
            title=request.form['title'],
            description=request.form['description'],
            region='CALABARZON',
            province=request.form['province'],
            municipality=request.form['municipality'],
            barangay=request.form['barangay'],
            house_number=request.form['house_number'],
            street=request.form['street'],
            subdivision=request.form.get('subdivision', ''),
            salary_per_hour=request.form.get('salary_per_hour', 0),
            payment_method=request.form['payment_method'],
            contact_person=request.form.get('contact_person', ''),
            duration_days=request.form.get('duration_days', 0),
            duration_hours=request.form.get('duration_hours', 0),
            user_id=current_user.id,
            location_photo=photo_filename,
            google_maps_link=request.form.get('google_maps_link', '')
        )
        db.session.add(job)
        db.session.commit()
        flash("Job posted successfully!", "success")
        return redirect(url_for('dashboard'))

    return render_template('post_job.html')


@app.route('/edit_job/<int:job_id>', methods=['GET', 'POST'])
@login_required
def edit_job(job_id):
    job = CleaningRequest.query.get_or_404(job_id)
    if job.user_id != current_user.id:
        flash("You can only edit your own jobs.", "danger")
        return redirect(url_for('dashboard'))
    
    if job.is_deleted:
        flash("Cannot edit deleted jobs.", "danger")
        return redirect(url_for('my_jobs'))

    if request.method == 'POST':
        job.title = request.form['title']
        job.description = request.form['description']
        job.region = 'CALABARZON'
        job.province = request.form['province']
        job.municipality = request.form['municipality']
        job.barangay = request.form['barangay']
        job.house_number = request.form['house_number']
        job.street = request.form['street']
        job.subdivision = request.form.get('subdivision', '')
        job.salary_per_hour = request.form.get('salary_per_hour', 0)
        job.payment_method = request.form['payment_method']
        job.contact_person = request.form.get('contact_person', '')
        job.duration_days = request.form.get('duration_days', 0)
        job.duration_hours = request.form.get('duration_hours', 0)
        db.session.commit()
        flash("Job updated successfully!", "success")
        return redirect(url_for('dashboard'))

    return render_template('edit_job.html', job=job)


@app.route('/delete_job/<int:job_id>', methods=['POST'])
@login_required
def delete_job(job_id):
    job = CleaningRequest.query.get_or_404(job_id)
    if job.user_id != current_user.id:
        flash("You can only delete your own jobs.", "danger")
        return redirect(url_for('dashboard'))

    # Soft delete - just hide from dashboard
    job.is_deleted = True
    db.session.commit()
    flash("Job removed from dashboard!", "success")
    return redirect(url_for('dashboard'))


# ======================================================
# PROFILE
# ======================================================
@app.route('/view_profile')
@login_required
def view_profile():
    return render_template('profile.html', user=current_user)


@app.route('/user_profile/<int:user_id>')
@login_required
def user_profile(user_id):
    user = User.query.get_or_404(user_id)
    return render_template('profile.html', user=user)


@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    user = current_user
    if request.method == 'POST':
        user.full_name = request.form['full_name']
        user.age = int(request.form['age'])
        user.date_of_birth = datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d')
        user.gender = request.form['gender']
        user.contact_number = request.form['contact_number']
        user.home_address = request.form['home_address']

        profile_photo = request.files.get('profile_photo')
        if profile_photo and allowed_file(profile_photo.filename, Config.ALLOWED_ID_EXTENSIONS | {'gif'}):
            filename = f"{datetime.utcnow().timestamp()}_{profile_photo.filename}"
            save_file(profile_photo, Config.PHOTO_FOLDER, filename, 'photos')
            user.profile_photo = filename

        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for('view_profile'))

    return render_template('edit_profile.html', user=user)


# ======================================================
# ADMIN ROUTES
# ======================================================
@app.route('/registered_accounts')
@login_required
@admin_required
def registered_accounts():
    users = User.query.filter(User.role != 'admin', User.is_deleted == False).all()
    return render_template('admin_registered.html', users=users)


@app.route('/deleted_accounts')
@login_required
@admin_required
def deleted_accounts():
    return render_template('admin_deleted.html', users=User.query.filter_by(is_deleted=True).all())


@app.route('/blacklisted_accounts')
@login_required
@admin_required
def blacklisted_accounts():
    return render_template('admin_blacklisted.html', users=User.query.filter_by(is_blacklisted=True, is_deleted=False).all())


@app.route('/admin_delete_user/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_deleted = True
    db.session.commit()
    flash("User deleted successfully.", "success")
    return redirect(request.referrer or url_for('registered_accounts'))


@app.route('/admin_blacklist_user/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def admin_blacklist_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_blacklisted = True
    db.session.commit()
    flash("User has been blacklisted.", "warning")
    return redirect(request.referrer or url_for('registered_accounts'))


@app.route('/admin_unblacklist_user/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def admin_unblacklist_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_blacklisted = False
    db.session.commit()
    flash("User removed from blacklist.", "success")
    return redirect(request.referrer or url_for('blacklisted_accounts'))


@app.route('/edit_user_admin/<int:user_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user_admin(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.full_name = request.form['full_name']
        user.age = int(request.form['age'])
        user.date_of_birth = datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d')
        user.gender = request.form['gender']
        user.contact_number = request.form['contact_number']
        user.email = request.form['email']
        user.home_address = request.form['home_address']
        db.session.commit()
        flash("User updated successfully.", "success")
        return redirect(request.referrer or url_for('registered_accounts'))
    return render_template('edit_user_admin.html', user=user)


@app.route('/admin/restore/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def admin_restore_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_deleted = False
    db.session.commit()
    flash("User account restored successfully.", "success")
    return redirect(url_for('deleted_accounts'))


@app.route('/admin/cleaner_applications')
@login_required
@admin_required
def admin_cleaner_applications():
    # Parse JSON resume data for all users
    pending_users = User.query.filter_by(cleaner_status='pending').all()
    approved_users = User.query.filter_by(cleaner_status='approved').all()
    rejected_users = User.query.filter_by(cleaner_status='rejected').all()
    
    # Add parsed resume data to each user
    for user_list in [pending_users, approved_users, rejected_users]:
        for user in user_list:
            if user.resume_json:
                try:
                    user.parsed_resume = json.loads(user.resume_json)
                except:
                    user.parsed_resume = {}
            else:
                user.parsed_resume = {}
    
    return render_template(
        'admin_cleaner_applications.html',
        pending=pending_users,
        approved=approved_users,
        rejected=rejected_users
    )


@app.route('/admin/approve_cleaner/<int:user_id>')
@login_required
@admin_required
def approve_cleaner(user_id):
    user = User.query.get_or_404(user_id)
    user.role = 'cleaner'
    user.cleaner_status = 'approved'
    db.session.commit()
    flash("Cleaner Approved!", "success")
    return redirect(url_for('admin_cleaner_applications'))


@app.route('/admin/reject_cleaner/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def reject_cleaner(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    reason = data.get('reason', '').strip()
    
    if not reason:
        reason = "Invalid documentation. Please retry."
    
    user.cleaner_status = 'rejected'
    user.rejection_reason = reason
    
    # Create notification for applicant
    notification = Notification(
        user_id=user_id,
        message=f"Your cleaner application has been rejected. {reason}"
    )
    db.session.add(notification)
    db.session.commit()
    
    return {'success': True, 'message': 'Cleaner rejected'}


@app.route('/admin/view_cleaner_docs/<int:user_id>')
@login_required
@admin_required
def view_cleaner_docs(user_id):
    user = User.query.get_or_404(user_id)
    return render_template('view_cleaner_docs.html', user=user)


@app.route('/admin/reports')
@login_required
@admin_required
def admin_reports():
    reports = CleanerReport.query.filter_by(status='pending').all()
    return render_template('admin_reports.html', reports=reports)


@app.route('/admin/blacklist_reported/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def admin_blacklist_reported(user_id):
    user = User.query.get_or_404(user_id)
    user.is_blacklisted = True
    user.blacklisted_from_report = True
    
    # Mark related reports as resolved
    CleanerReport.query.filter_by(reported_cleaner_id=user_id, status='pending').update({'status': 'resolved'})
    db.session.commit()
    
    return {'success': True, 'message': 'User blacklisted due to report'}





@app.route('/admin/complete_concern/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def admin_complete_concern(user_id):
    ChatMessage.query.filter(
        ChatMessage.receiver_id == user_id,
        ChatMessage.is_admin_chat == True
    ).update({'is_pinned': False})
    db.session.commit()
    
    return {'success': True, 'message': 'Discrepancy cleared'}


@app.route('/admin_chat/<int:user_id>')
@login_required
def admin_chat(user_id):
    if not current_user.is_admin and current_user.id != user_id:
        flash("Access denied.", "danger")
        return redirect(url_for('chats'))
    
    messages = ChatMessage.query.filter(
        ((ChatMessage.sender_id == current_user.id) & (ChatMessage.receiver_id == user_id)) |
        ((ChatMessage.sender_id == user_id) & (ChatMessage.receiver_id == current_user.id)),
        ChatMessage.is_admin_chat == True
    ).order_by(ChatMessage.timestamp).all()
    
    # Mark messages as read
    ChatMessage.query.filter(
        ChatMessage.sender_id == user_id,
        ChatMessage.receiver_id == current_user.id,
        ChatMessage.is_admin_chat == True,
        ChatMessage.is_read == False
    ).update({'is_read': True})
    db.session.commit()
    
    other_user = User.query.get_or_404(user_id) if current_user.is_admin else current_user
    return render_template('admin_chat.html', messages=messages, other_user=other_user)


@app.route('/manual_resume/<int:user_id>')
@login_required
@admin_required
def manual_resume(user_id):
    user = User.query.get_or_404(user_id)
    manual_resume = {}
    if user.resume_json:
        try:
            manual_resume = json.loads(user.resume_json)
        except:
            manual_resume = {}
    return render_template('manual_resume.html', user=user, manual_resume=manual_resume)


@app.route('/cleaner_tasks')
@login_required
def cleaner_tasks():
    if current_user.role != 'cleaner':
        flash("Access denied. Only approved cleaners can access this page.", "danger")
        return redirect(url_for('dashboard'))
    
    # Get IDs of pending applications to mark as viewed
    pending_app_ids = [app.id for app in JobApplication.query.join(CleaningRequest).filter(
        JobApplication.cleaner_id == current_user.id,
        JobApplication.status == 'pending',
        JobApplication.is_viewed == False,
        CleaningRequest.is_deleted == False
    ).all()]
    
    # Mark them as viewed
    if pending_app_ids:
        JobApplication.query.filter(JobApplication.id.in_(pending_app_ids)).update(
            {'is_viewed': True}, synchronize_session=False
        )
        db.session.commit()
    
    # Filter out applications for deleted jobs from active lists
    pending_applications = JobApplication.query.join(CleaningRequest).filter(
        JobApplication.cleaner_id == current_user.id,
        JobApplication.status == 'pending',
        CleaningRequest.is_deleted == False
    ).all()
    
    active_applications = JobApplication.query.join(CleaningRequest).filter(
        JobApplication.cleaner_id == current_user.id,
        JobApplication.status == 'accepted',
        CleaningRequest.is_deleted == False
    ).all()
    
    declined_applications = JobApplication.query.join(CleaningRequest).filter(
        JobApplication.cleaner_id == current_user.id,
        JobApplication.status == 'declined',
        CleaningRequest.is_deleted == False
    ).all()
    
    completed_applications = JobApplication.query.join(CleaningRequest).filter(
        JobApplication.cleaner_id == current_user.id,
        JobApplication.status == 'completed',
        CleaningRequest.is_deleted == False
    ).all()
    
    postponed_applications = JobApplication.query.join(CleaningRequest).filter(
        JobApplication.cleaner_id == current_user.id,
        JobApplication.status == 'postponed',
        CleaningRequest.is_deleted == False
    ).all()
    
    # Get applications for deleted jobs
    deleted_applications = JobApplication.query.join(CleaningRequest).filter(
        JobApplication.cleaner_id == current_user.id,
        CleaningRequest.is_deleted == True
    ).all()
    
    return render_template('cleaner_tasks.html', 
                         pending_applications=pending_applications,
                         active_applications=active_applications,
                         declined_applications=declined_applications,
                         completed_applications=completed_applications,
                         postponed_applications=postponed_applications,
                         deleted_applications=deleted_applications)


@app.route('/get_job_details/<int:job_id>')
@login_required
def get_job_details(job_id):
    job = CleaningRequest.query.get_or_404(job_id)
    if job.is_deleted:
        return {'error': 'Job has been deleted'}, 404
    return {
        'id': job.id,
        'title': job.title,
        'description': job.description,
        'house_number': job.house_number or '',
        'street': job.street or '',
        'subdivision': job.subdivision or '',
        'barangay': job.barangay,
        'municipality': job.municipality,
        'salary_per_hour': job.salary_per_hour,
        'payment_method': job.payment_method,
        'contact_person': job.contact_person or '',
        'duration_days': job.duration_days or 0,
        'duration_hours': job.duration_hours or 0,
        'date_posted': job.date_posted.isoformat()
    }


@app.route('/apply_job/<int:job_id>', methods=['POST'])
@login_required
def apply_job(job_id):
    if current_user.role != 'cleaner':
        return {'success': False, 'message': 'Only cleaners can apply for jobs'}
    
    existing_application = JobApplication.query.filter_by(job_id=job_id, cleaner_id=current_user.id).first()
    if existing_application:
        return {'success': False, 'message': 'You have already applied for this job'}
    
    application = JobApplication(job_id=job_id, cleaner_id=current_user.id)
    db.session.add(application)
    db.session.commit()
    
    return {'success': True, 'message': 'Application submitted successfully'}


@app.route('/inbox')
@login_required
def inbox():
    # Get notifications for current user
    notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.timestamp.desc()).all()
    
    # Mark all notifications as read
    Notification.query.filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False
    ).update({'is_read': True}, synchronize_session=False)
    
    if current_user.is_admin:
        # For admins, show cleaner reports
        reports = CleanerReport.query.filter_by(status='pending').all()
        db.session.commit()
        return render_template('inbox.html', applications=[], reports=reports, notifications=notifications)
    else:
        # Get applications for user's job posts
        user_jobs = CleaningRequest.query.filter_by(user_id=current_user.id).all()
        job_ids = [job.id for job in user_jobs]
        applications = JobApplication.query.filter(JobApplication.job_id.in_(job_ids)).all()
        
        # Mark all pending applications as viewed
        JobApplication.query.filter(
            JobApplication.job_id.in_(job_ids),
            JobApplication.status == 'pending',
            JobApplication.is_viewed == False
        ).update({'is_viewed': True}, synchronize_session=False)
        
        db.session.commit()
        return render_template('inbox.html', applications=applications, reports=[], notifications=notifications)


@app.route('/get_notification_count')
@login_required
def get_notification_count():
    # Count unread notifications for all users
    notif_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    
    if current_user.role == 'cleaner':
        # For cleaners, count unread notifications only
        count = notif_count
    else:
        # For job posters, count unviewed pending applications + postpone requests + unread notifications
        user_jobs = CleaningRequest.query.filter_by(user_id=current_user.id).all()
        job_ids = [job.id for job in user_jobs]
        pending_count = JobApplication.query.filter(
            JobApplication.job_id.in_(job_ids),
            JobApplication.status == 'pending',
            JobApplication.is_viewed == False
        ).count()
        postpone_count = JobApplication.query.filter(
            JobApplication.job_id.in_(job_ids),
            JobApplication.status == 'postpone_requested'
        ).count()
        count = pending_count + postpone_count + notif_count
    return {'count': count}


@app.route('/get_chat_notification_count')
@login_required
def get_chat_notification_count():
    # Check for active moderation chat
    has_moderation_chat = ChatMessage.query.filter(
        ChatMessage.receiver_id == current_user.id,
        ChatMessage.is_admin_chat == True,
        ChatMessage.is_pinned == True
    ).first() is not None
    
    if has_moderation_chat:
        return {'count': '⚠️', 'is_warning': True}
    
    # Get applications where user can chat
    if current_user.is_cleaner:
        applications = JobApplication.query.filter(
            JobApplication.cleaner_id == current_user.id,
            JobApplication.status.in_(['accepted', 'completed', 'postponed', 'postpone_requested'])
        ).all()
    else:
        applications = JobApplication.query.join(CleaningRequest).filter(
            CleaningRequest.user_id == current_user.id,
            JobApplication.status.in_(['accepted', 'completed', 'postponed', 'postpone_requested'])
        ).all()
    
    # Count unread messages from other users
    unread_count = 0
    for app in applications:
        unread = ChatMessage.query.filter(
            ChatMessage.application_id == app.id,
            ChatMessage.sender_id != current_user.id,
            ChatMessage.is_read == False
        ).count()
        unread_count += unread
    
    return {'count': unread_count, 'is_warning': False}


@app.route('/accept_application/<int:application_id>', methods=['POST'])
@login_required
def accept_application(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.job.user_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    application.status = 'accepted'
    db.session.commit()
    return {'success': True, 'message': 'Application accepted'}


@app.route('/reject_application/<int:application_id>', methods=['POST'])
@login_required
def reject_application(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.job.user_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    application.status = 'rejected'
    db.session.commit()
    return {'success': True, 'message': 'Application rejected'}


@app.route('/accept_task/<int:application_id>', methods=['POST'])
@login_required
def accept_task(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.cleaner_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    application.status = 'accepted'
    
    # Create notification for job poster
    notification = Notification(
        user_id=application.job.user_id,
        application_id=application.id,
        message=f"{current_user.full_name} has accepted your job offer for '{application.job.title}'."
    )
    db.session.add(notification)
    db.session.commit()
    return {'success': True, 'message': 'Task accepted'}


@app.route('/decline_task/<int:application_id>', methods=['POST'])
@login_required
def decline_task(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.cleaner_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    application.status = 'declined'
    
    # Create notification for job poster
    notification = Notification(
        user_id=application.job.user_id,
        application_id=application.id,
        message=f"{current_user.full_name} has declined your job offer for '{application.job.title}'."
    )
    db.session.add(notification)
    db.session.commit()
    return {'success': True, 'message': 'Task declined'}


@app.route('/postpone_task/<int:application_id>', methods=['POST'])
@login_required
def postpone_task(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.cleaner_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    data = request.get_json()
    postponed_until = datetime.strptime(data['postponed_until'], '%Y-%m-%dT%H:%M')
    
    application.status = 'postpone_requested'
    application.postponed_until = postponed_until
    
    # Create notification for employer
    notification = Notification(
        user_id=application.job.user_id,
        application_id=application.id,
        message=f"{current_user.full_name} has requested to postpone '{application.job.title}' to {postponed_until.strftime('%B %d, %Y at %I:%M %p')}."
    )
    db.session.add(notification)
    db.session.commit()
    return {'success': True, 'message': 'Postpone request sent'}


@app.route('/complete_task/<int:application_id>', methods=['POST'])
@login_required
def complete_task(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.cleaner_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    application.status = 'completed'
    db.session.commit()
    return {'success': True, 'message': 'Task completed'}


@app.route('/delete_post/<int:application_id>', methods=['POST'])
@login_required
def delete_post(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.job.user_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    application.job.is_deleted = True
    db.session.commit()
    return {'success': True, 'message': 'Post deleted'}


@app.route('/report_cleaner/<int:application_id>', methods=['POST'])
@login_required
def report_cleaner(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.job.user_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    data = request.get_json()
    reason = data.get('reason', '').strip()
    
    if not reason:
        return {'success': False, 'message': 'Reason is required'}
    
    report = CleanerReport(
        reporter_id=current_user.id,
        reported_cleaner_id=application.cleaner_id,
        application_id=application_id,
        reason=reason
    )
    db.session.add(report)
    db.session.commit()
    
    return {'success': True, 'message': 'Report submitted'}


@app.route('/respond_postpone/<int:application_id>/<action>', methods=['POST'])
@login_required
def respond_postpone(application_id, action):
    application = JobApplication.query.get_or_404(application_id)
    if application.job.user_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    # Find and update the employer's notification
    employer_notification = Notification.query.filter_by(
        user_id=current_user.id,
        application_id=application.id
    ).order_by(Notification.timestamp.desc()).first()
    
    if action == 'agree':
        application.status = 'postponed'
        # Update employer notification
        if employer_notification:
            employer_notification.message = f"You agree to postpone the task until {application.postponed_until.strftime('%B %d, %Y at %I:%M %p')}"
            employer_notification.is_read = False
        # Notify cleaner that postpone was approved
        notification = Notification(
            user_id=application.cleaner_id,
            application_id=application.id,
            message=f"Your postpone request for '{application.job.title}' has been approved. New date: {application.postponed_until.strftime('%B %d, %Y at %I:%M %p')}"
        )
        db.session.add(notification)
    else:
        application.status = 'declined'
        # Update employer notification
        if employer_notification:
            employer_notification.message = f"You have rejected the postpone request by {application.cleaner.full_name}. Time and date of task will not be changed."
            employer_notification.is_read = False
        application.postponed_until = None
        # Notify cleaner that postpone was rejected
        notification = Notification(
            user_id=application.cleaner_id,
            application_id=application.id,
            message=f"Your postpone request for '{application.job.title}' has been rejected."
        )
        db.session.add(notification)
    
    db.session.commit()
    return {'success': True, 'message': f'Postpone request {action}d'}


@app.route('/rate_cleaner/<int:application_id>', methods=['POST'])
@login_required
def rate_cleaner(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.job.user_id != current_user.id:
        return {'success': False, 'message': 'Access denied'}
    
    data = request.get_json()
    rating = int(data['rating'])
    
    if 1 <= rating <= 5:
        application.rating = rating
        db.session.commit()
        return {'success': True, 'message': 'Rating submitted'}
    
    return {'success': False, 'message': 'Invalid rating'}


@app.route('/chat/<int:application_id>')
@login_required
def chat(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if application.status not in ['accepted', 'completed', 'postponed', 'postpone_requested']:
        flash("Chat is only available for accepted, completed, or postponed applications.", "danger")
        return redirect(url_for('chats'))
    
    if not current_user.is_admin and current_user.id != application.job.user_id and current_user.id != application.cleaner_id:
        flash("Access denied.", "danger")
        return redirect(url_for('chats'))
    
    # Mark all messages from other user as read and mark chat as not new
    ChatMessage.query.filter(
        ChatMessage.application_id == application_id,
        ChatMessage.sender_id != current_user.id,
        ChatMessage.is_read == False
    ).update({'is_read': True})
    
    # Mark chat as not new when opened
    application.is_new_chat = False
    db.session.commit()
    
    messages = ChatMessage.query.filter_by(application_id=application_id).order_by(ChatMessage.timestamp).all()
    return render_template('chat.html', application=application, messages=messages)


@app.route('/send_message/<int:application_id>', methods=['POST'])
@login_required
def send_message(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if not current_user.is_admin and current_user.id != application.job.user_id and current_user.id != application.cleaner_id:
        return {'success': False, 'message': 'Access denied'}
    
    message_text = request.form.get('message', '').strip()
    image_file = request.files.get('image')
    
    if not message_text and not image_file:
        return {'success': False, 'message': 'Message or image required'}
    
    image_filename = None
    if image_file and image_file.filename and allowed_file(image_file.filename, {'png', 'jpg', 'jpeg'}):
        image_filename = f"{datetime.utcnow().timestamp()}_{application_id}_{image_file.filename}"
        save_file(image_file, Config.CHAT_FOLDER, image_filename, 'chat')
    
    message = ChatMessage(
        application_id=application_id,
        sender_id=current_user.id,
        message=message_text or '',
        image_file=image_filename
    )
    db.session.add(message)
    db.session.commit()
    
    return {'success': True, 'message': 'Message sent'}


@app.route('/send_admin_message/<int:user_id>', methods=['POST'])
@login_required
def send_admin_message(user_id):
    if not current_user.is_admin and current_user.id != user_id:
        return {'success': False, 'message': 'Access denied'}
    
    data = request.get_json()
    message_text = data.get('message', '').strip()
    
    if not message_text:
        return {'success': False, 'message': 'Message is required'}
    
    if current_user.is_admin:
        receiver_id = user_id
    else:
        admin_user = User.query.filter_by(role='admin').first()
        if not admin_user:
            return {'success': False, 'message': 'No admin available'}
        receiver_id = admin_user.id
    
    message = ChatMessage(
        sender_id=current_user.id,
        receiver_id=receiver_id,
        message=message_text,
        is_admin_chat=True,
        is_pinned=True
    )
    db.session.add(message)
    db.session.commit()
    
    return {'success': True, 'message': 'Moderation chat created', 'redirect': f'/admin_chat/{receiver_id if current_user.is_admin else current_user.id}'}


@app.route('/get_messages/<int:application_id>')
@login_required
def get_messages(application_id):
    application = JobApplication.query.get_or_404(application_id)
    if not current_user.is_admin and current_user.id != application.job.user_id and current_user.id != application.cleaner_id:
        return {'success': False, 'message': 'Access denied'}
    
    messages = ChatMessage.query.filter_by(application_id=application_id).order_by(ChatMessage.timestamp).all()
    return {
        'success': True,
        'messages': [{
            'id': msg.id,
            'sender_name': msg.sender.full_name,
            'sender_id': msg.sender_id,
            'message': msg.message,
            'image_file': msg.image_file,
            'timestamp': msg.timestamp.isoformat()
        } for msg in messages]
    }


@app.route('/chats')
@login_required
def chats():
    if current_user.is_admin:
        applications = JobApplication.query.filter(
            JobApplication.status.in_(['accepted', 'completed', 'postponed', 'postpone_requested'])
        ).all()
    elif current_user.is_cleaner:
        applications = JobApplication.query.filter(
            JobApplication.cleaner_id == current_user.id,
            JobApplication.status.in_(['accepted', 'completed', 'postponed', 'postpone_requested'])
        ).all()
    else:
        applications = JobApplication.query.join(CleaningRequest).filter(
            CleaningRequest.user_id == current_user.id,
            JobApplication.status.in_(['accepted', 'completed', 'postponed', 'postpone_requested'])
        ).all()
    
    # Check for unread messages and get latest message timestamp for each application
    for app in applications:
        unread_count = ChatMessage.query.filter(
            ChatMessage.application_id == app.id,
            ChatMessage.sender_id != current_user.id,
            ChatMessage.is_read == False
        ).count()
        app.has_unread = unread_count > 0
        app.is_new = app.is_new_chat
        
        # Get latest message timestamp for sorting
        latest_message = ChatMessage.query.filter_by(application_id=app.id).order_by(ChatMessage.timestamp.desc()).first()
        app.latest_message_time = latest_message.timestamp if latest_message else app.date_applied
    
    # Sort applications by latest message time (newest first)
    applications.sort(key=lambda x: x.latest_message_time, reverse=True)
    
    # Check for pinned admin chats
    admin_chat = ChatMessage.query.filter(
        ChatMessage.receiver_id == current_user.id,
        ChatMessage.is_admin_chat == True,
        ChatMessage.is_pinned == True
    ).first()
    
    # Mark admin chat messages as read when chats page is viewed
    if admin_chat:
        unread_admin_msg_ids = [msg.id for msg in ChatMessage.query.filter(
            ChatMessage.receiver_id == current_user.id,
            ChatMessage.is_admin_chat == True,
            ChatMessage.is_read == False
        ).all()]
        
        if unread_admin_msg_ids:
            ChatMessage.query.filter(ChatMessage.id.in_(unread_admin_msg_ids)).update(
                {'is_read': True}, synchronize_session=False
            )
            db.session.commit()
    
    return render_template('chats.html', applications=applications, admin_chat=admin_chat)


# ======================================================
# DB INIT + ADMIN SEED
# ======================================================
with app.app_context():
    db.create_all()
    
    # Create admin user if doesn't exist
    if not User.query.filter_by(email="rafael0120rmo@gmail.com").first():
        admin_user = User(
            full_name="Rafael",
            age=23,
            date_of_birth=datetime(2002, 1, 20),
            gender="Male",
            contact_number="1234567890",
            email="rafael0120rmo@gmail.com",
            home_address="Admin Address",
            password_hash=generate_password_hash("jorajaadmin1"),
            role="admin"
        )
        db.session.add(admin_user)
        db.session.commit()


# ======================================================
# RUN APP
# ======================================================
if __name__ == '__main__':
    app.run(debug=True)